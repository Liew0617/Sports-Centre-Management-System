"""FinanceManager data manager."""
from tkinter import messagebox
from core import RecordManager, valid_date

# MODULE 4 - BILLING, PAYMENTS & FINANCE
# Handles payment records and daily revenue summaries.
# ============================================================
class FinanceManager(RecordManager):
    def __init__(self):
        super().__init__("transactions.txt",
                         ["Transaction ID", "Date", "Category",
                          "Description", "Amount", "Payment Method", "Payment Status"])

    def load_records(self):
        # Keep compatibility with older transaction files that had six fields.
        try:
            with open(self.file_name, "r", encoding="utf-8") as file:
                for line in file:
                    record = line.strip().split("|")
                    if len(record) == 6:
                        record.append("Paid" if record[5].lower() != "pending" else "Unpaid")
                    if len(record) == len(self.fields):
                        self._RecordManager__records.append(record)
        except FileNotFoundError:
            pass
        except Exception as error:
            messagebox.showerror("File Error", str(error))

    def validate_record(self, record):
        categories = ("court rental", "coaching", "retail", "membership")
        methods = ("cash", "card", "online", "e-wallet", "pending")
        if not record[0].isalnum():
            return "Transaction ID must contain letters or numbers only."
        if not valid_date(record[1]):
            return "Date must use YYYY-MM-DD format."
        if record[2].lower() not in categories:
            return "Category must be Court Rental, Coaching, Retail or Membership."
        if record[3] == "":
            return "Description cannot be empty."
        try:
            if float(record[4]) <= 0:
                return "Amount must be greater than zero."
        except ValueError:
            return "Amount must be a number."
        if record[5].lower() not in methods:
            return "Payment Method must be Cash, Card, Online, E-Wallet or Pending."
        if record[6].lower() not in ("paid", "unpaid"):
            return "Payment Status must be Paid or Unpaid."
        return ""

    def create_membership_payment(self, member_record):
        # Coursework sample membership fees; change these values if your group
        # has an official fee schedule from the lecturer.
        fees = {
            "annual": 300.00,
            "monthly": 35.00,
            "pay-as-you-go": 10.00,
            "vip": 500.00,
            "youth": 20.00,
            "senior": 20.00,
            "family": 450.00
        }
        member_id = member_record[0]
        member_type = member_record[2].lower()
        transaction_id = "MEM" + member_id
        if self.search_record(transaction_id) is not None:
            return False

        payment_record = [
            transaction_id,
            member_record[4],
            "Membership",
            "Membership fee - " + member_id + " - " + member_record[1]
            + " - " + member_record[2],
            str(fees[member_type]),
            "Pending",
            "Unpaid"
        ]
        return self.add_record(payment_record)

    def create_booking_payment(self, booking_record):
        booking_id = booking_record[0]
        transaction_id = "BILL" + booking_id
        if self.search_record(transaction_id) is not None:
            return False

        payment_record = [
            transaction_id,
            booking_record[4],
            "Court Rental",
            "Court rental - Booking " + booking_id + " - " + booking_record[1],
            booking_record[6],
            "Pending",
            "Unpaid"
        ]
        return self.add_record(payment_record)


    def sync_booking_payment(self, booking_record):
        """Update the generated invoice when its booking details change."""
        transaction_id = "BILL" + booking_record[0]
        transaction = self.search_record(transaction_id)
        if transaction is None:
            return False
        updated = [transaction_id, booking_record[4], "Court Rental",
                   "Court rental - Booking " + booking_record[0] + " - " + booking_record[1],
                   booking_record[6], transaction[5], transaction[6]]
        return self.update_record(transaction_id, updated)

    def sync_membership_payment(self, member_record):
        """Update generated membership invoice details while preserving payment status."""
        transaction_id = "MEM" + member_record[0]
        transaction = self.search_record(transaction_id)
        if transaction is None or transaction[6].lower() == "paid":
            # Never rewrite a completed payment: preserve the financial audit trail.
            return False
        fees = {"annual": 300.00, "monthly": 35.00, "pay-as-you-go": 10.00,
                "vip": 500.00, "youth": 20.00, "senior": 20.00, "family": 450.00}
        member_type = member_record[2].lower()
        updated = [transaction_id, member_record[4], "Membership",
                   "Membership fee - " + member_record[0] + " - " + member_record[1]
                   + " - " + member_record[2], str(fees[member_type]),
                   transaction[5], transaction[6]]
        return self.update_record(transaction_id, updated)

    def membership_has_paid_invoice(self, member_id):
        transaction = self.search_record("MEM" + member_id)
        return transaction is not None and transaction[6].lower() == "paid"

    # Calculate received revenue for each category on the selected date.
    def daily_revenue_by_category(self, selected_date):
        totals = {"Court Rental": 0.0, "Coaching": 0.0,
                  "Retail": 0.0, "Membership": 0.0}
        for record in self.view_records():
            # Pending invoices are not counted as received revenue.
            if record[1] == selected_date and (record[6].lower() == "paid" if len(record) > 6 else record[5].lower() != "pending"):
                for category in totals:
                    if record[2].lower() == category.lower():
                        try:
                            totals[category] = totals[category] + float(record[4])
                        except ValueError:
                            pass
        return totals
