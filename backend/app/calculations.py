
def calculate_electricity_bill(units: float) -> float:
    """
    Calculate electricity charges based on the assessment tariff.

    First 100 units: ₹2 per unit
    Next 100 units: ₹3.50 per unit
    Above 200 units: ₹5.50 per unit
    Fixed charge: ₹60
    """

    if units < 0:
        raise ValueError("Units cannot be negative")

    if units <= 100:
        energy_charge = units * 2

    elif units <= 200:
        energy_charge = (100 * 2) + ((units - 100) * 3.50)

    else:
        energy_charge = (
            (100 * 2)
            + (100 * 3.50)
            + ((units - 200) * 5.50)
        )

    total_amount = energy_charge + 60

    return round(total_amount, 2)

def split_electricity_bill(total_amount: float, members: list) -> dict:
    """
    Split the bill into whole rupees using the
    largest-remainder method.

    Any leftover rupees go to members with the
    largest fractional shares.
    """

    if total_amount < 0:
        raise ValueError("Total amount cannot be negative")

    if not float(total_amount).is_integer():
        raise ValueError("Total amount must be a whole number of rupees")

    if not members:
        raise ValueError("At least one member is required")

    if any(member["days_stayed"] <= 0 for member in members):
        raise ValueError("Days stayed must be greater than zero")

    total_rupees = int(total_amount)
    total_days = sum(member["days_stayed"] for member in members)

    shares = []
    for index, member in enumerate(members):
        exact_share = (
            total_rupees * member["days_stayed"] / total_days
        )
        base_share = int(exact_share)

        shares.append({
            "member_id": member["member_id"],
            "amount": base_share,
            "remainder": exact_share - base_share,
            "index": index
        })

    remaining_rupees = total_rupees - sum(
        share["amount"] for share in shares
    )

    ranked_shares = sorted(
        shares,
        key=lambda share: (-share["remainder"], share["index"])
    )

    for i in range(remaining_rupees):
        ranked_shares[i]["amount"] += 1

    return {
        share["member_id"]: share["amount"]
        for share in shares
    }
