"""BookingManager data manager."""
from tkinter import messagebox
from core import RecordManager, valid_date, valid_name

# MODULE 1 - FACILITY & COURT BOOKING
# Handles court reservations, automatic sport pricing and member discounts.
# ============================================================
class BookingManager(RecordManager):
    SPORT_PRICES = {"badminton": 30.00, "futsal": 80.00,
                    "swimming": 15.00, "gym": 20.00}
    MEMBER_DISCOUNTS = {"annual": 0.15, "monthly": 0.10,
                        "pay-as-you-go": 0.00, "vip": 0.25,
                        "youth": 0.10, "senior": 0.15, "family": 0.20}
    SPORT_COURTS = {
        "badminton": ["Badminton Court 1", "Badminton Court 2",
                      "Badminton Court 3", "Badminton Court 4"],
        "futsal": ["Futsal Court 1", "Futsal Court 2"],
        "swimming": ["Swimming Pool Lane 1", "Swimming Pool Lane 2",
                     "Swimming Pool Lane 3", "Swimming Pool Lane 4"],
        "gym": ["Gym Zone 1", "Gym Zone 2", "Gym Zone 3"]
    }

    def available_courts(self, sport, selected_date, start_time, duration,
                         exclude_booking_id=""):
        """Return courts for a sport, marking overlapping reservations unavailable."""
        courts = self.SPORT_COURTS.get(sport.lower().strip(), [])
        available = []
        start_hour = int(start_time.split(":")[0]) if start_time else -1
        end_hour = start_hour + int(duration or 1)
        for court in courts:
            is_available = True
            for saved in self.view_records():
                if saved[0] == exclude_booking_id:
                    continue
                if (saved[3].lower() == court.lower()
                        and saved[4] == selected_date):
                    saved_start = int(saved[5].split(":")[0])
                    saved_duration = int(saved[8]) if len(saved) > 8 and saved[8].isdigit() else 1
                    saved_end = saved_start + saved_duration
                    if start_hour < saved_end and saved_start < end_hour:
                        is_available = False
                        break
            if is_available:
                available.append(court)
        return available


    def available_start_times(self, sport, selected_date, duration,
                              selected_court="", exclude_booking_id=""):
        """Return start times that do not conflict with bookings for this sport.

        The reserved end hour is also hidden as a start option, matching the
        requested availability display (e.g. 08:00 for 2 hours hides 08:00,
        09:00 and 10:00 for the same court).
        """
        courts = self.SPORT_COURTS.get(sport.lower().strip(), [])
        if selected_court:
            courts = [court for court in courts
                      if court.lower() == selected_court.lower()]
        available_times = []
        for start_hour in range(8, 22 - int(duration) + 1):
            end_hour = start_hour + int(duration)
            conflict_found = False
            for saved in self.view_records():
                if saved[0] == exclude_booking_id or saved[4] != selected_date:
                    continue
                if saved[3].lower() not in [court.lower() for court in courts]:
                    continue
                try:
                    saved_start = int(saved[5].split(":")[0])
                    saved_duration = (int(saved[8]) if len(saved) > 8
                                       and saved[8].isdigit() else 1)
                    saved_end = saved_start + saved_duration
                except (ValueError, IndexError):
                    continue
                # Inclusive end boundary: hide the end-hour start as requested.
                if start_hour <= saved_end and saved_start < end_hour:
                    conflict_found = True
                    break
            if not conflict_found:
                available_times.append("{:02d}:00".format(start_hour))
        return available_times

    def has_time_conflict(self, record, exclude_booking_id=""):
        """Check whether the chosen court and time overlap another booking."""
        if not record[3] or not record[4] or not record[5]:
            return False
        try:
            start_hour = int(record[5].split(":")[0])
            duration = int(record[8])
        except (ValueError, IndexError):
            return False
        end_hour = start_hour + duration
        for saved in self.view_records():
            if saved[0] == exclude_booking_id:
                continue
            if saved[3].lower() == record[3].lower() and saved[4] == record[4]:
                saved_start = int(saved[5].split(":")[0])
                saved_duration = int(saved[8]) if len(saved) > 8 and saved[8].isdigit() else 1
                if start_hour < saved_start + saved_duration and saved_start < end_hour:
                    return True
        return False

    def __init__(self):
        super().__init__("bookings.txt",
                         ["Booking ID", "Customer Name", "Sport",
                          "Court/Zone", "Date", "Time", "Fee", "Member ID",
                          "Duration (Hours)"])

    def load_records(self):
        try:
            file = open(self.file_name, "r", encoding="utf-8")
            for line in file:
                record = line.strip().split("|")
                if len(record) == 7:
                    record.append("")
                if len(record) == 8:
                    record.append("1")
                if len(record) == len(self.fields):
                    self._RecordManager__records.append(record)
            file.close()
        except FileNotFoundError:
            pass
        except Exception as error:
            messagebox.showerror("File Error", str(error))

    # Calculate the booking fee from the selected sport and membership type.
    def calculate_fee(self, sport, member_id="", duration=1):
        sport_key = sport.lower().strip()
        if sport_key not in self.SPORT_PRICES:
            return None, "Please select a valid sport."
        public_fee = self.SPORT_PRICES[sport_key] * int(duration)
        if member_id.strip().upper() in ("", "NON-MEMBER"):
            return round(public_fee, 2), ""
        member = self.membership_manager.search_record(member_id.strip())
        if member is None:
            return None, "Member ID was not found."
        if member[5].lower() != "active":
            return None, "This member is not Active and cannot receive a discount."
        discount = self.MEMBER_DISCOUNTS[member[2].lower()]
        return round(public_fee * (1 - discount), 2), ""

    def validate_record(self, record):
        if not record[0].isalnum():
            return "Booking ID must contain letters or numbers only."
        if not valid_name(record[1]):
            return "Customer name must contain letters only."
        if record[2].lower() not in self.SPORT_PRICES:
            return "Choose Badminton, Futsal, Swimming or Gym."
        if record[3] not in self.SPORT_COURTS.get(record[2].lower(), []):
            return "Please choose a valid court for the selected sport."
        if not record[4] or not valid_date(record[4]):
            return "Date must use a real date in YYYY-MM-DD format."
        time_parts = record[5].split(":")
        if (len(time_parts) != 2 or not time_parts[0].isdigit()
                or not time_parts[1].isdigit()):
            return "Time must use HH:MM, for example 09:30."
        hour, minute = int(time_parts[0]), int(time_parts[1])
        if hour < 0 or hour > 23 or minute < 0 or minute > 59:
            return "Please enter a valid time from 00:00 to 23:59."
        if record[8] not in ("1", "2", "3"):
            return "Duration must be 1, 2 or 3 hours."
        if int(record[5].split(":")[0]) + int(record[8]) > 22:
            return "The booking must finish by 22:00."
        expected_fee, fee_error = self.calculate_fee(record[2], record[7], record[8])
        if fee_error:
            return fee_error
        try:
            if round(float(record[6]), 2) != expected_fee:
                return "Fee is calculated automatically. Select Sport and enter a valid Member ID."
        except ValueError:
            return "Fee is calculated automatically. Please select a Sport."
        if self.has_time_conflict(record, record[0]):
            return "This court is already booked during the selected time. Please choose another court or time."
        if record[7].strip() and record[7].strip().upper() != "NON-MEMBER":
            member = self.membership_manager.search_record(record[7].strip())
            if member is None or member[5].lower() != "active":
                return "Member ID is invalid or membership is not Active."
            if member[1].lower() != record[1].lower():
                return "Customer Name does not match the Member ID."
        return ""


# ============================================================
