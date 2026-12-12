"""
Sports Centre Management System
Simple four-module coursework application.
Run: python main.py
Python 3.10+ and Tkinter are required.
"""

from tkinter import messagebox
from datetime import date, timedelta


# -------------------- VALIDATION FUNCTIONS --------------------

def valid_date(value):
    parts = value.split("-")
    if len(parts) != 3:
        return False
    if len(parts[0]) != 4 or len(parts[1]) != 2 or len(parts[2]) != 2:
        return False
    if not parts[0].isdigit() or not parts[1].isdigit() or not parts[2].isdigit():
        return False

    year = int(parts[0])
    month = int(parts[1])
    day = int(parts[2])

    if year < 2000 or month < 1 or month > 12:
        return False

    days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if year % 4 == 0 and (year % 100 != 0 or year % 400 == 0):
        days_in_month[1] = 29

    return day >= 1 and day <= days_in_month[month - 1]


def valid_name(value):
    # Accept normal international letters, spaces, apostrophes and hyphens.
    # Examples: Anne-Marie, O\'Connor and Lee Wei.
    if not value or not value.strip():
        return False
    allowed_punctuation = {"'", "-", "’"}
    for character in value.strip():
        if not (character.isalpha() or character.isspace() or character in allowed_punctuation):
            return False
    return any(character.isalpha() for character in value)



def date_options():
    """Create selectable dates from today through the next 30 days."""
    start = date.today()
    end = start + timedelta(days=30)
    values = []
    current = start
    while current <= end:
        values.append(current.strftime("%Y-%m-%d"))
        current += timedelta(days=1)
    return values


def time_options():
    """Return hourly booking start times; duration can be 1 to 3 hours."""
    values = []
    for hour in range(8, 22):
        values.append("{:02d}:00".format(hour))
    return values


# -------------------- PARENT CLASS: RECORD MANAGEMENT --------------------

# SHARED RECORD MANAGEMENT
# All four modules use these common functions to save and manage records.
class RecordManager:
    """Parent class shared by all four modules."""

    def __init__(self, file_name, fields):
        self.__records = []
        self.file_name = file_name
        self.fields = fields
        self.load_records()

    # Read previously saved records from the module's text file.
    def load_records(self):
        try:
            file = open(self.file_name, "r", encoding="utf-8")
            # Use a while loop to process every saved record one by one.
            lines = file.readlines()
            number = 0
            while number < len(lines):
                record = lines[number].strip().split("|")
                if len(record) == len(self.fields):
                    self.__records.append(record)
                number += 1
            file.close()
        except FileNotFoundError:
            pass
        except Exception as error:
            messagebox.showerror("File Error", str(error))

    # Save all current records back to the text file.
    def save_records(self):
        try:
            file = open(self.file_name, "w", encoding="utf-8")
            for record in self.__records:
                line = ""
                for number in range(len(record)):
                    line = line + record[number]
                    if number < len(record) - 1:
                        line = line + "|"
                file.write(line + "\n")
            file.close()
        except Exception as error:
            messagebox.showerror("File Error", str(error))

    def validate_record(self, record):
        return ""

    # Add a new record after checking that its ID is not duplicated.
    def add_record(self, record):
        if self.search_record(record[0]) is not None:
            return False
        self.__records.append(record)
        self.save_records()
        return True

    def view_records(self):
        return self.__records.copy()

    # Find one record by its unique ID.
    def search_record(self, record_id):
        for record in self.__records:
            if record[0].lower() == record_id.lower():
                return record
        return None

    # Replace an existing record with the updated information.
    def update_record(self, record_id, new_record):
        for number in range(len(self.__records)):
            if self.__records[number][0].lower() == record_id.lower():
                self.__records[number] = new_record
                self.save_records()
                return True
        return False

    # Remove a record by its unique ID.
    def delete_record(self, record_id):
        for record in self.__records:
            if record[0].lower() == record_id.lower():
                self.__records.remove(record)
                self.save_records()
                return True
        return False



