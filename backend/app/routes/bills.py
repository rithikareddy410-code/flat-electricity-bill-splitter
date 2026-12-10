

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from datetime import date
from bson import ObjectId
from bson.errors import InvalidId

from ..database import database
from ..dependencies import get_current_user
from ..activity_service import log_activity
from ..models import BillDetails, BillSplitRequest, PaymentUpdate
from ..calculations import (
    calculate_electricity_bill,
    split_electricity_bill
)
from ..pdf_extractor import (
    read_pdf_text_from_bytes,
    extract_bill_details
)

router = APIRouter(
    prefix="/bills",
    tags=["Electricity Bills"]
)


# Create a new electricity bill
@router.post("/")
def create_bill(
    bill: BillDetails,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "flat_admin":
        raise HTTPException(
            status_code=403,
            detail="Only the flat admin can create bills"
        )

    calculated_amount = calculate_electricity_bill(
        bill.units_consumed
    )

    bill_data = {
        "billing_period_start": bill.billing_period_start.isoformat(),
        "billing_period_end": bill.billing_period_end.isoformat(),
        "units_consumed": bill.units_consumed,
        "total_amount": bill.total_amount,
        "due_date": bill.due_date.isoformat(),
        "calculated_amount": calculated_amount,
        "status": "UPLOADED",
        "created_by": current_user["id"],
        "created_at": date.today().isoformat()
    }

    result = database.bills.insert_one(bill_data)

    try:
        log_activity(
            user_id=current_user["id"],
            action="BILL_CREATED",
            details={
                "bill_id": str(result.inserted_id),
                "total_amount": bill.total_amount,
                "due_date": bill.due_date.isoformat()
            }
        )
    except Exception as error:
        print(f"Activity logging failed: {error}")

    difference = abs(calculated_amount - bill.total_amount)

    return {
        "message": "Bill created successfully",
        "bill_id": str(result.inserted_id),
        "calculated_amount": calculated_amount,
        "bill_amount": bill.total_amount,
        "tariff_warning": difference > 5
    }


# Split an electricity bill among flat members
@router.post("/{bill_id}/split")
def split_bill(
    bill_id: str,
    request: BillSplitRequest,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "flat_admin":
        raise HTTPException(
            status_code=403,
            detail="Only the flat admin can split bills"
        )

    try:
        bill_object_id = ObjectId(bill_id)
    except InvalidId:
        raise HTTPException(
            status_code=400,
            detail="Invalid bill ID"
        )

    bill = database.bills.find_one({"_id": bill_object_id})

    if not bill:
        raise HTTPException(
            status_code=404,
            detail="Bill not found"
        )

    if bill["status"] != "CONFIRMED":
        raise HTTPException(
            status_code=400,
            detail="Bill must be confirmed before it can be split"
        )

    members = [
        member.model_dump()
        for member in request.members
    ]

    if not members:
        raise HTTPException(
            status_code=400,
            detail="At least one member is required"
        )

    member_ids = [member["member_id"] for member in members]

    if len(member_ids) != len(set(member_ids)):
        raise HTTPException(
            status_code=400,
            detail="Duplicate members are not allowed"
        )

    for member in members:
        try:
            member_object_id = ObjectId(member["member_id"])
        except (InvalidId, TypeError):
            raise HTTPException(
                status_code=400,
                detail="Invalid member ID"
            )

        if not database.users.find_one({"_id": member_object_id}):
            raise HTTPException(
                status_code=404,
                detail="Member not found"
            )

    shares = split_electricity_bill(
        bill["total_amount"],
        members
    )

    saved_shares = []

    for member in members:
        saved_shares.append({
            "member_id": member["member_id"],
            "days_stayed": member["days_stayed"],
            "amount": shares[member["member_id"]],
            "is_paid": False
        })

    database.bills.update_one(
        {"_id": bill_object_id},
        {
            "$set": {
                "shares": saved_shares,
                "status": "SPLIT"
            }
        }
    )

    try:
        log_activity(
            user_id=current_user["id"],
            action="BILL_SPLIT",
            details={
                "bill_id": bill_id,
                "total_amount": bill["total_amount"],
                "member_count": len(saved_shares)
            }
        )
    except Exception as error:
        print(f"Activity logging failed: {error}")

    return {
        "message": "Bill split successfully",
        "bill_id": bill_id,
        "total_amount": bill["total_amount"],
        "shares": saved_shares
    }


# Confirm an uploaded electricity bill
@router.post("/{bill_id}/confirm")
def confirm_bill(
    bill_id: str,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "flat_admin":
        raise HTTPException(
            status_code=403,
            detail="Only the flat admin can confirm bills"
        )

    try:
        bill_object_id = ObjectId(bill_id)
    except InvalidId:
        raise HTTPException(
            status_code=400,
            detail="Invalid bill ID"
        )

    bill = database.bills.find_one({"_id": bill_object_id})

    if not bill:
        raise HTTPException(
            status_code=404,
            detail="Bill not found"
        )

    if bill["status"] != "UPLOADED":
        raise HTTPException(
            status_code=400,
            detail="Only uploaded bills can be confirmed"
        )

    database.bills.update_one(
        {"_id": bill_object_id},
        {
            "$set": {
                "status": "CONFIRMED",
                "confirmed_by": current_user["id"],
                "confirmed_at": date.today().isoformat()
            }
        }
    )

    try:
        log_activity(
            user_id=current_user["id"],
            action="BILL_CONFIRMED",
            details={
                "bill_id": bill_id,
                "status": "CONFIRMED"
            }
        )
    except Exception as error:
        print(f"Activity logging failed: {error}")

    return {
        "message": "Bill confirmed successfully",
        "bill_id": bill_id,
        "status": "CONFIRMED"
    }


# Update a member's electricity payment status
@router.post("/{bill_id}/payment")
def update_payment(
    bill_id: str,
    payment: PaymentUpdate,
    current_user: dict = Depends(get_current_user)
):
    try:
        bill_object_id = ObjectId(bill_id)
    except InvalidId:
        raise HTTPException(
            status_code=400,
            detail="Invalid bill ID"
        )

    bill = database.bills.find_one({"_id": bill_object_id})

    if not bill:
        raise HTTPException(
            status_code=404,
            detail="Bill not found"
        )

    if bill.get("status") not in ["SPLIT", "SETTLED"]:
        raise HTTPException(
            status_code=400,
            detail="Payment can only be updated for split bills"
        )

    result = database.bills.update_one(
        {
            "_id": bill_object_id,
            "shares.member_id": current_user["id"]
        },
        {
            "$set": {
                "shares.$.is_paid": payment.is_paid
            }
        }
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Your payment share was not found"
        )

    updated_bill = database.bills.find_one({
        "_id": bill_object_id
    })

    all_paid = all(
        share.get("is_paid", False)
        for share in updated_bill.get("shares", [])
    )

    bill_status = "SETTLED" if all_paid else "SPLIT"

    database.bills.update_one(
        {"_id": bill_object_id},
        {
            "$set": {
                "status": bill_status
            }
        }
    )

    try:
        log_activity(
            user_id=current_user["id"],
            action="PAYMENT_STATUS_UPDATED",
            details={
                "bill_id": bill_id,
                "is_paid": payment.is_paid,
                "bill_status": bill_status
            }
        )
    except Exception as error:
        print(f"Activity logging failed: {error}")

    return {
        "message": "Payment status updated successfully",
        "is_paid": payment.is_paid,
        "bill_status": bill_status
    }


# Get all electricity bills belonging to the logged-in member
@router.get("/my-bills")
def get_my_bills(
    current_user: dict = Depends(get_current_user)
):
    bills = list(
        database.bills.find({
            "shares.member_id": current_user["id"]
        }).sort("billing_period_start", -1)
    )

    my_bills = []

    for bill in bills:
        my_share = next(
            (
                share
                for share in bill.get("shares", [])
                if share.get("member_id") == current_user["id"]
            ),
            None
        )

        if not my_share:
            continue

        my_bills.append({
            "bill_id": str(bill["_id"]),
            "billing_period_start": bill.get("billing_period_start"),
            "billing_period_end": bill.get("billing_period_end"),
            "due_date": bill.get("due_date"),
            "units_consumed": bill.get("units_consumed"),
            "total_amount": bill.get("total_amount", 0),
            "my_share": {
                "member_id": my_share.get("member_id"),
                "days_stayed": my_share.get("days_stayed", 0),
                "amount": my_share.get("amount", 0),
                "is_paid": my_share.get("is_paid", False)
            },
            "bill_status": bill.get("status", "UNKNOWN")
        })

    return {
        "total_bills": len(my_bills),
        "bills": my_bills
    }


# Allow a member to view only their own bill share
@router.get("/{bill_id}/my-share")
def get_my_share(
    bill_id: str,
    current_user: dict = Depends(get_current_user)
):
    try:
        bill_object_id = ObjectId(bill_id)
    except InvalidId:
        raise HTTPException(
            status_code=400,
            detail="Invalid bill ID"
        )

    bill = database.bills.find_one({"_id": bill_object_id})

    if not bill:
        raise HTTPException(
            status_code=404,
            detail="Bill not found"
        )

    my_share = next(
        (
            share
            for share in bill.get("shares", [])
            if share.get("member_id") == current_user["id"]
        ),
        None
    )

    if not my_share:
        raise HTTPException(
            status_code=403,
            detail="You are not authorized to view this bill share"
        )

    return {
        "bill_id": bill_id,
        "billing_period_start": bill.get("billing_period_start"),
        "billing_period_end": bill.get("billing_period_end"),
        "total_amount": bill.get("total_amount", 0),
        "my_share": my_share,
        "bill_status": bill.get("status", "UNKNOWN")
    }


# Upload an electricity bill PDF and extract its details
@router.post("/upload")
async def upload_bill_pdf(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "flat_admin":
        raise HTTPException(
            status_code=403,
            detail="Only the flat admin can upload bills"
        )

    pdf_bytes = await file.read()

    if not pdf_bytes.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a valid PDF file"
        )

    try:
        text = read_pdf_text_from_bytes(pdf_bytes)
        details = extract_bill_details(text)
    except Exception as error:
        print("PDF EXTRACTION ERROR:", repr(error))
        raise HTTPException(
            status_code=400,
            detail="Could not read the uploaded PDF"
        )

    def convert_date(value):
        if not value:
            return None

        try:
            day, month, year = value.split("-")
            return date.fromisoformat(
                f"{year}-{month}-{day}"
            ).isoformat()
        except ValueError:
            return None

    start_date = convert_date(details["billing_period_start"])
    end_date = convert_date(details["billing_period_end"])
    due_date = convert_date(details["due_date"])

    units = details["units_consumed"]
    total = details["total_amount"]

    calculated_amount = (
        calculate_electricity_bill(units)
        if units is not None else None
    )

    tariff_warning = (
        abs(calculated_amount - total) > 5
        if calculated_amount is not None and total is not None
        else None
    )

    bill_data = {
        "billing_period_start": start_date,
        "billing_period_end": end_date,
        "units_consumed": units,
        "total_amount": total,
        "due_date": due_date,
        "calculated_amount": calculated_amount,
        "tariff_warning": tariff_warning,
        "status": "UPLOADED",
        "created_by": current_user["id"],
        "created_at": date.today().isoformat()
    }

    try:
        result = database.bills.insert_one(bill_data)
    except Exception as error:
        print("PDF UPLOAD DATABASE ERROR:", repr(error))
        raise

    return {
    "message": "PDF uploaded and details extracted",
    "bill_id": str(result.inserted_id),
    "extracted_details": {
        "billing_period_start": start_date,
        "billing_period_end": end_date,
        "units_consumed": units,
        "total_amount": total,
        "due_date": due_date,
        "calculated_amount": calculated_amount,
        "status": "UPLOADED",
        "created_by": str(current_user["id"]),
        "created_at": date.today().isoformat()
    },
    "tariff_warning": tariff_warning
}


# Allow the flat admin to view all bill payment records
@router.get("/admin/all-payments")
def get_all_payments(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "flat_admin":
        raise HTTPException(
            status_code=403,
            detail="Only the flat admin can view all payments"
        )

    bills = list(database.bills.find())
    payment_records = []

    for bill in bills:
        for share in bill.get("shares", []):
            member_id = share.get("member_id", "")
            member = None

            if member_id:
                try:
                    member = database.users.find_one({
                        "_id": ObjectId(str(member_id))
                    })
                except (InvalidId, TypeError, ValueError):
                    member = database.users.find_one({
                        "_id": member_id
                    })

            payment_records.append({
                "bill_id": str(bill["_id"]),
                "billing_period_start": bill.get(
                    "billing_period_start", ""
                ),
                "billing_period_end": bill.get(
                    "billing_period_end", ""
                ),
                "total_amount": bill.get("total_amount") or 0,
                "member_id": str(member_id),
                "member_name": (
                    member.get("name") or "Unknown"
                    if member else "Unknown"
                ),
                "member_email": (
                    member.get("email") or ""
                    if member else ""
                ),
                "days_stayed": share.get("days_stayed") or 0,
                "amount": share.get("amount") or 0,
                "is_paid": bool(share.get("is_paid", False)),
                "bill_status": bill.get("status", "UNKNOWN")
            })

    return {
        "total_records": len(payment_records),
        "payments": payment_records
    }
