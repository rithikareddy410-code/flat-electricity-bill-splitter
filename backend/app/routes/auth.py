

from fastapi import APIRouter, HTTPException, status, Depends
from pymongo.errors import PyMongoError

from ..database import database
from ..activity_service import log_activity
from ..models import UserCreate, UserLogin
from ..auth import (
    hash_password,
    verify_password,
    create_access_token
)
from ..dependencies import get_current_user


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# Register a new member
@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(user: UserCreate):

    email = user.email.strip().lower()

    try:
        existing_user = database.users.find_one(
            {"email": email}
        )

        if existing_user:
            raise HTTPException(
                status_code=409,
                detail="Email is already registered"
            )

        user_data = {
            "name": user.name.strip(),
            "email": email,
            "phone_number": user.phone_number.strip(),
            "password_hash": hash_password(user.password),
            "role": "member"
        }

        result = database.users.insert_one(user_data)

        # Record successful registration
        try:
            log_activity(
                user_id=str(result.inserted_id),
                action="USER_REGISTERED",
                details={
                    "role": "member"
                }
            )
        except Exception as error:
            print(f"Activity logging failed: {error}")

        return {
            "message": "Registration successful",
            "user_id": str(result.inserted_id)
        }

    except HTTPException:
        raise

    except PyMongoError:
        raise HTTPException(
            status_code=503,
            detail="Database is unavailable"
        )


# Log in an existing member
@router.post("/login")
def login(user: UserLogin):

    email = user.email.strip().lower()

    try:
        existing_user = database.users.find_one(
            {"email": email}
        )

    except PyMongoError:
        raise HTTPException(
            status_code=503,
            detail="Database is unavailable"
        )

    if (
        not existing_user
        or not verify_password(
            user.password,
            existing_user["password_hash"]
        )
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    token = create_access_token(
        str(existing_user["_id"])
    )

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": str(existing_user["_id"]),
            "name": existing_user["name"],
            "email": existing_user["email"],
            "role": existing_user["role"]
        }
    }


# Get the currently logged-in member's profile
@router.get("/me")
def get_my_profile(
    current_user: dict = Depends(get_current_user)
):
    return {
        "message": "You are successfully authenticated",
        "user": current_user
    }

# Get all registered members (admin only)
@router.get("/members")
def get_all_members(
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "flat_admin":
        raise HTTPException(
            status_code=403,
            detail="Only the flat admin can view members"
        )

    try:
        users = database.users.find(
            {"role": "member"},
            {
                "password_hash": 0
            }
        ).sort("name", 1)

        members = []

        for user in users:
            members.append({
                "id": str(user["_id"]),
                "name": user.get("name", ""),
                "email": user.get("email", ""),
                "phone_number": user.get("phone_number", ""),
                "role": user.get("role", "member")
            })

        return {
            "total_members": len(members),
            "members": members
        }

    except PyMongoError:
        raise HTTPException(
            status_code=503,
            detail="Database is unavailable"
        )
# Set password for an existing member (admin only)
@router.put("/members/set-password")
def set_member_password(
    data: dict,
    current_user: dict = Depends(get_current_user)
):
    if current_user["role"] != "flat_admin":
        raise HTTPException(
            status_code=403,
            detail="Only the flat admin can set member passwords"
        )

    email = data.get("email", "").strip().lower()
    new_password = data.get("new_password", "")

    if not email or len(new_password) < 8:
        raise HTTPException(
            status_code=400,
            detail="Provide a valid email and a password of at least 8 characters"
        )

    try:
        result = database.users.update_one(
            {
                "email": email,
                "role": "member"
            },
            {
                "$set": {
                    "password_hash": hash_password(new_password)
                }
            }
        )

        if result.matched_count == 0:
            raise HTTPException(
                status_code=404,
                detail="Member not found"
            )

        return {
            "message": "Member password updated successfully"
        }

    except HTTPException:
        raise

    except PyMongoError:
        raise HTTPException(
            status_code=503,
            detail="Database is unavailable"
        )