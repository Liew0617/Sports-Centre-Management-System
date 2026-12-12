"""MembershipManager data manager."""
from tkinter import messagebox
from core import RecordManager, valid_date, valid_name

# MODULE 2 - MEMBERSHIP REGISTRATION
# Handles member registration, membership types and age validation.
# ============================================================
class MembershipManager(RecordManager):
    def __init__(self):
        super().__init__("members.txt",
                         ["Member ID", "Member Name", "Membership Type",
                          "Phone", "Start Date", "Status", "Age"])

    def load_records(self):
        # Support older member files that were saved before the Age field existed.
        try:
            file = open(self.file_name, "r", encoding="utf-8")
            for line in file:
                record = line.strip().split("|")
                if len(record) == 6:
                    record.append("")
                if len(record) == len(self.fields):
                    self._RecordManager__records.append(record)
            file.close()
        except FileNotFoundError:
            pass
        except Exception as error:
            messagebox.showerror("File Error", str(error))

    # Check member details, phone number, date, age and membership eligibility.
    def validate_record(self, record):
        membership_types = ("annual", "monthly", "pay-as-you-go",
                            "vip", "youth", "senior", "family")
        if not record[0].isalnum():
            return "Member ID must contain letters or numbers only."
        if not valid_name(record[1]):
            return "Member name must contain letters only."
        if record[2].lower() not in membership_types:
            return "Choose Annual, Monthly, Pay-As-You-Go, VIP, Youth, Senior or Family."
        if not record[3].isdigit() or len(record[3]) < 8 or len(record[3]) > 12:
            return "Phone number must contain 8 to 12 digits."
        if not valid_date(record[4]):
            return "Start date must use YYYY-MM-DD format."
        if record[5].lower() not in ("active", "suspended"):
            return "Status must be Active or Suspended."
        if not record[6].isdigit():
            return "Age must be a whole number."
        age = int(record[6])
        if age < 1 or age > 120:
            return "Age must be between 1 and 120."
        if record[2].lower() == "youth" and age >= 18:
            return "Youth membership is only available to members under 18."
        if record[2].lower() == "senior" and age < 60:
            return "Senior membership is only available to members aged 60 or above."
        return ""


# ============================================================
