
import pymupdf

# Create a fictional electricity bill for testing
document = pymupdf.open()
page = document.new_page()

bill_text = """
             ELECTRICITY BILL
             ----------------

Billing Period: 01-12-2026 to 09-12-2026
Due Date: 15-12-2026

Units Consumed: 260
Total Amount: 940

Fixed Charge: 60
Energy Charge: 880

             END OF BILL
"""

page.insert_text(
    (72, 100),
    bill_text,
    fontsize=12
)

document.save("sample_electricity_bill.pdf")
document.close()

print("Sample electricity bill PDF created successfully!")
