"""Reusable GUI pages and login screen for the Sports Centre application."""
import os
import csv
import hashlib
import hmac
import calendar
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date
from managers import (valid_date, date_options, time_options, BookingManager,
                      MembershipManager, RankingManager, FinanceManager)


def center_window(window):
    """Center a Tkinter window on the screen after its widgets are laid out."""
    window.update_idletasks()
    width = window.winfo_reqwidth()
    height = window.winfo_reqheight()
    # Keep an explicitly configured size when one is larger than requested.
    try:
        current = window.geometry().split("+")[0].split("x")
        width = max(width, int(current[0]))
        height = max(height, int(current[1]))
    except (ValueError, IndexError):
        pass
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = max(0, (screen_width - width) // 2)
    y = max(0, (screen_height - height) // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")

# -------------------- SIMPLE PAGE NAVIGATION (NO MODULE TABS) --------------------

class PageContainer(tk.Frame):
    """Tkinter page container that shows one page at a time without tabs."""

    def __init__(self, parent):
        super().__init__(parent, bg="#F3F6FB")
        self.pages = []
        self.pack(fill="both", expand=True, padx=16, pady=(0, 12))

    def add(self, page, text=""):
        self.pages.append(page)
        page.place(x=0, y=0, relwidth=1, relheight=1)

    def select(self, page_number):
        if isinstance(page_number, int):
            if 0 <= page_number < len(self.pages):
                self.pages[page_number].tkraise()
        elif page_number in self.pages:
            page_number.tkraise()


# -------------------- GUI: REUSABLE MODULE PAGE --------------------

class ModulePage:
    def __init__(self, notebook, title, manager, style):
        self.manager = manager
        self.fields = manager.fields
        self.entries = []
        self.style = style
        self.title = title

        self.frame = ttk.Frame(notebook, style="Page.TFrame", padding=16)
        notebook.add(self.frame, text=title)

        heading_row = ttk.Frame(self.frame, style="Page.TFrame")
        heading_row.pack(fill="x", pady=(0, 4))
        heading = ttk.Label(heading_row, text=title, style="PageTitle.TLabel")
        heading.pack(side="left", anchor="w")
        ttk.Button(
            heading_row, text="← Main Menu", style="Menu.TButton",
            command=lambda: self.style.notebook.select(0)
        ).pack(side="right")

        subtitle_text = "Manage records: add, view, search, update and delete."
        if isinstance(manager, MembershipManager):
            subtitle_text = "Register members and maintain membership information."
        elif isinstance(manager, BookingManager):
            subtitle_text = "Manage court reservations and check hourly court availability."
        elif isinstance(manager, RankingManager):
            subtitle_text = "Maintain player results, wins, losses and points."
        elif isinstance(manager, FinanceManager):
            subtitle_text = "Record payments and review daily revenue by category."

        ttk.Label(self.frame, text=subtitle_text, style="Subtitle.TLabel").pack(
            anchor="w", pady=(0, 14))

        content = ttk.Frame(self.frame, style="Page.TFrame")
        content.pack(fill="both", expand=True)

        form = ttk.LabelFrame(content, text="Record Details", padding=14)
        form.pack(side="left", fill="y", padx=(0, 14))

        for number in range(len(self.fields)):
            ttk.Label(form, text=self.fields[number], style="Field.TLabel").grid(
                row=number, column=0, sticky="w", pady=3, padx=(0, 10))

            entry = self.make_entry(number, form)
            entry.grid(row=number, column=1, sticky="ew", pady=3)
            self.entries.append(entry)
            if self.is_date_field(number):
                entry.bind("<Button-1>", lambda event, e=entry: self.open_date_picker(e))
                entry.bind("<Return>", lambda event, e=entry: self.open_date_picker(e))
                entry.configure(cursor="hand2")

        if isinstance(self.manager, MembershipManager):
            self.discount_hint = ttk.Label(form, text="Booking discount: Select a membership type",
                                           style="Subtitle.TLabel")
            self.discount_hint.grid(row=len(self.fields), column=0, columnspan=2,
                                    sticky="w", pady=(3, 0))
            self.entries[2].bind("<<ComboboxSelected>>", self.update_membership_discount)
        if isinstance(self.manager, FinanceManager):
            self.entries[5].bind("<<ComboboxSelected>>", self.update_payment_status)
        if isinstance(self.manager, BookingManager):
            self.entries[2].bind("<<ComboboxSelected>>", self.update_booking_courts)
            self.entries[2].bind("<<ComboboxSelected>>", self.update_booking_price, add="+")
            for number in (5, 8):
                self.entries[number].bind("<<ComboboxSelected>>", self.update_booking_courts)
                self.entries[number].bind("<<ComboboxSelected>>", self.update_booking_price, add="+")
            self.entries[7].bind("<FocusOut>", self.update_booking_price)
            self.entries[7].bind("<Return>", self.update_booking_price)
            self.entries[8].set("1")
            ttk.Label(form, text="Discount depends on active membership type.",
                      style="Subtitle.TLabel", wraplength=260).grid(
                          row=len(self.fields), column=0, columnspan=2,
                          sticky="w", pady=(3, 0))

        form.columnconfigure(1, weight=1)

        # Ranking actions are placed above the records table to keep the form compact.

        buttons = ttk.Frame(form)
        button_row = len(self.fields) + (1 if isinstance(
            self.manager, (MembershipManager, BookingManager)) else 0)
        buttons.grid(row=button_row, column=0, columnspan=2,
                     sticky="ew", pady=(14, 0))
        self.add_button = ttk.Button(buttons, text="Add Record", style="Primary.TButton",
                                     command=self.add)
        self.add_button.grid(row=0, column=0, sticky="ew", padx=3, pady=3)
        ttk.Button(buttons, text="Update", style="Update.TButton", command=self.update).grid(
            row=0, column=1, sticky="ew", padx=3, pady=3)
        ttk.Button(buttons, text="Delete", style="Danger.TButton",
                   command=self.delete).grid(row=1, column=0, sticky="ew", padx=3, pady=3)
        ttk.Button(buttons, text="Clear", style="Clear.TButton", command=self.clear).grid(
            row=1, column=1, sticky="ew", padx=3, pady=3)
        buttons.columnconfigure(0, weight=1)
        buttons.columnconfigure(1, weight=1)

        if isinstance(manager, MembershipManager):
            self.set_auto_fields()

        if isinstance(manager, (BookingManager, RankingManager, FinanceManager)):
            self.set_auto_fields()

        if isinstance(manager, BookingManager):
            ttk.Button(form, text="View Hourly Availability",
                       command=self.show_booking_calendar).grid(
                           row=len(self.fields) + 2, column=0, columnspan=2,
                           sticky="ew", pady=(10, 0))

        table_area = ttk.LabelFrame(content, text="Saved Records", padding=10)
        table_area.pack(side="left", fill="both", expand=True)

        if isinstance(manager, RankingManager):
            ranking_panel = ttk.LabelFrame(table_area, text="Match Results & Rankings", padding=8)
            ranking_panel.pack(fill="x", pady=(0, 8))
            ttk.Label(ranking_panel, text="Match Result:").pack(side="left", padx=(2, 6))
            self.match_result_entry = ttk.Combobox(
                ranking_panel, width=12, state="readonly", values=("Win", "Loss"))
            self.match_result_entry.pack(side="left", padx=4)
            ttk.Button(ranking_panel, text="Record Match Result / Update Points",
                       style="Primary.TButton", command=self.record_match_result).pack(side="left", padx=5)
            ttk.Button(ranking_panel, text="View Player Rankings",
                       command=self.show_player_rankings).pack(side="left", padx=5)

        search_bar = ttk.Frame(table_area)
        search_bar.pack(fill="x", pady=(0, 10))
        ttk.Label(search_bar, text="Search:").pack(side="left")
        self.search_entry = ttk.Entry(search_bar, width=24)
        self.search_entry.pack(side="left", padx=7)
        ttk.Button(search_bar, text="Search", command=self.search).pack(side="left", padx=3)
        ttk.Button(search_bar, text="Show All", command=self.refresh).pack(side="left", padx=3)
        if isinstance(manager, MembershipManager):
            ttk.Button(search_bar, text="Download Member Information (CSV)",
                       style="Export.TButton", command=self.export_members).pack(
                           side="right", padx=3)

        table_frame = ttk.Frame(table_area)
        # Keep enough vertical space for the Finance summary below the records table.
        # Other modules continue to use the full expandable table area.
        if isinstance(manager, FinanceManager):
            table_frame.configure(height=245)
            table_frame.pack(fill="both", expand=False)
            table_frame.pack_propagate(False)
            tree_height = 8
        else:
            table_frame.pack(fill="both", expand=True)
            tree_height = 16

        style = ttk.Style()
        style.configure("FinanceHint.TLabel", font=("Arial", 10), foreground="#40566F")
        style.configure("Records.Treeview", font=("Arial", 10), rowheight=27,
                        foreground="#172B43", fieldbackground="#FFFFFF")
        style.map("Records.Treeview", foreground=[("selected", "#111827")],
                  background=[("selected", "#CFE3F7")])
        self.tree = ttk.Treeview(table_frame, columns=self.fields,
                                 show="headings", height=tree_height,
                                 style="Records.Treeview")
        for field in self.fields:
            self.tree.heading(field, text=field)
            self.tree.column(field, width=112, minwidth=85, anchor="center")
        vertical = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        horizontal = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)
        self.tree.bind("<<TreeviewSelect>>", self.select_record)

        self.refresh()

        if isinstance(manager, FinanceManager):
            ttk.Label(
                table_area,
                text="New memberships and court bookings appear automatically as Unpaid. Select a payment method to update its Paid/Unpaid status.",
                style="FinanceHint.TLabel",
                wraplength=1400,
                justify="left"
            ).pack(anchor="w", pady=(8, 0))
            self.create_finance_summary(table_area)

    def is_date_field(self, number):
        return ((isinstance(self.manager, BookingManager) and number == 4) or
                (isinstance(self.manager, MembershipManager) and number == 4) or
                (isinstance(self.manager, FinanceManager) and number == 1))

    @staticmethod
    def set_readonly_value(entry, value):
        entry.configure(state="normal")
        entry.delete(0, tk.END)
        entry.insert(0, value)
        entry.configure(state="readonly")

    def make_entry(self, number, parent):
        # IDs are generated by the system, not typed by the user.
        if ((isinstance(self.manager, BookingManager) and number == 0)
                or (isinstance(self.manager, MembershipManager) and number == 0)
                or (isinstance(self.manager, RankingManager) and number == 0)
                or (isinstance(self.manager, FinanceManager) and number == 0)):
            return ttk.Entry(parent, width=28, state="readonly")
        # Match statistics always start at zero and are changed only by recording a result.
        if isinstance(self.manager, RankingManager) and number in (3, 4, 5):
            return ttk.Entry(parent, width=28, state="readonly")
        if isinstance(self.manager, MembershipManager) and number == 2:
            return ttk.Combobox(parent, width=25, state="readonly",
                                values=("Annual", "Monthly", "Pay-As-You-Go",
                                        "VIP", "Youth", "Senior", "Family"))
        if isinstance(self.manager, MembershipManager) and number == 5:
            return ttk.Combobox(parent, width=25, state="readonly",
                                values=("Active", "Suspended"))
        if isinstance(self.manager, BookingManager) and number == 2:
            return ttk.Combobox(parent, width=25, state="readonly",
                                values=("Badminton", "Futsal", "Swimming", "Gym"))
        if isinstance(self.manager, BookingManager) and number == 3:
            return ttk.Combobox(parent, width=25, state="readonly", values=())
        if isinstance(self.manager, BookingManager) and number == 4:
            return ttk.Entry(parent, width=28, state="readonly")
        if isinstance(self.manager, BookingManager) and number == 5:
            return ttk.Combobox(parent, width=25, state="readonly", values=time_options())
        if isinstance(self.manager, BookingManager) and number == 6:
            return ttk.Entry(parent, width=28, state="readonly")
        if isinstance(self.manager, BookingManager) and number == 7:
            # Optional manual Member ID: leave blank for non-members.
            return ttk.Entry(parent, width=28)
        if isinstance(self.manager, BookingManager) and number == 8:
            return ttk.Combobox(parent, width=25, state="readonly", values=("1", "2", "3"))
        if isinstance(self.manager, RankingManager) and number == 2:
            return ttk.Combobox(parent, width=25, state="readonly",
                                values=("Badminton", "Futsal", "Swimming", "Tennis"))
        if isinstance(self.manager, MembershipManager) and number == 4:
            return ttk.Entry(parent, width=28, state="readonly")
        if isinstance(self.manager, FinanceManager) and number == 1:
            return ttk.Entry(parent, width=28, state="readonly")
        if isinstance(self.manager, FinanceManager) and number == 2:
            return ttk.Combobox(parent, width=25, state="readonly",
                                values=("Court Rental", "Coaching", "Retail", "Membership"))
        if isinstance(self.manager, FinanceManager) and number == 5:
            return ttk.Combobox(parent, width=25, state="readonly",
                                values=("Pending", "Cash", "Card", "Online", "E-Wallet"))
        if isinstance(self.manager, FinanceManager) and number == 6:
            return ttk.Combobox(parent, width=25, state="readonly", values=("Unpaid", "Paid"))
        return ttk.Entry(parent, width=28)

    def generate_record_id(self):
        """Generate the next unique ID for the current module."""
        prefixes = {
            BookingManager: "B",
            MembershipManager: "M",
            RankingManager: "P",
            FinanceManager: "T"
        }
        prefix = prefixes[type(self.manager)]
        highest = 0
        for saved_record in self.manager.view_records():
            saved_id = saved_record[0]
            if saved_id.startswith(prefix) and saved_id[len(prefix):].isdigit():
                highest = max(highest, int(saved_id[len(prefix):]))
        return "{}{:04d}".format(prefix, highest + 1)

    def set_auto_fields(self):
        """Refresh generated ID and default ranking statistics for a new record."""
        if isinstance(self.manager, (BookingManager, MembershipManager,
                                     RankingManager, FinanceManager)):
            entry = self.entries[0]
            entry.configure(state="normal")
            entry.delete(0, tk.END)
            entry.insert(0, self.generate_record_id())
            entry.configure(state="readonly")
        if isinstance(self.manager, RankingManager):
            for number in (3, 4, 5):
                entry = self.entries[number]
                entry.configure(state="normal")
                entry.delete(0, tk.END)
                entry.insert(0, "0")
                entry.configure(state="readonly")

    def set_member_id(self):
        # Kept as a compatibility wrapper for the membership form.
        if isinstance(self.manager, MembershipManager):
            self.set_auto_fields()

    def open_date_picker(self, target):
        """Open a colour-styled calendar and place the chosen date in the field."""
        today = date.today()
        selected_text = target.get().strip()
        try:
            current = date.fromisoformat(selected_text)
        except ValueError:
            current = today
        month_state = [current.year, current.month]

        # Calendar palette: navy header, pale blue background, and clear
        # highlights for today and the currently selected date.
        palette = {
            "navy": "#1E426B",
            "navy_hover": "#2C5B8C",
            "background": "#F1F6FC",
            "weekday": "#DCEAF8",
            "text": "#24415F",
            "today": "#F4C95D",
            "selected": "#23865A",
            "disabled": "#D8DEE7",
            "white": "#FFFFFF",
        }
        popup = tk.Toplevel(self.frame)
        popup.title("Select Date")
        popup.configure(bg=palette["background"])
        popup.resizable(False, False)
        popup.transient(self.frame.winfo_toplevel())
        popup.grab_set()

        header = tk.Frame(popup, bg=palette["navy"], padx=10, pady=10)
        header.pack(fill="x")
        title = tk.Label(header, text="", bg=palette["navy"], fg=palette["white"],
                         font=("Arial", 12, "bold"), width=18)
        title.pack(side="left", expand=True)

        def nav_button(label, delta):
            return tk.Button(
                header, text=label, width=3, command=lambda: move_month(delta),
                bg=palette["navy_hover"], fg=palette["white"],
                activebackground="#4779AA", activeforeground=palette["white"],
                relief="flat", bd=0, font=("Arial", 11, "bold"), cursor="hand2")

        grid = tk.Frame(popup, bg=palette["background"], padx=10, pady=10)
        grid.pack()

        def draw(y=None, m=None):
            if y is not None and m is not None:
                month_state[:] = [y, m]
            y, m = month_state
            for child in grid.winfo_children():
                child.destroy()
            title.configure(text=f"{calendar.month_name[m]} {y}")

            for col, day_name in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")):
                tk.Label(grid, text=day_name, width=5, pady=5,
                         bg=palette["weekday"], fg=palette["text"],
                         font=("Arial", 9, "bold")).grid(
                             row=0, column=col, padx=2, pady=(0, 5), sticky="nsew")

            allowed_dates = set(date_options())
            for r, week in enumerate(calendar.monthcalendar(y, m), start=1):
                for c, day_num in enumerate(week):
                    if not day_num:
                        tk.Label(grid, text="", width=5, bg=palette["background"]).grid(
                            row=r, column=c, padx=2, pady=2)
                        continue
                    chosen = date(y, m, day_num)
                    is_allowed = chosen.isoformat() in allowed_dates
                    is_selected = chosen == current
                    is_today = chosen == today
                    if not is_allowed:
                        bg, fg = palette["disabled"], "#929BA8"
                    elif is_selected:
                        bg, fg = palette["selected"], palette["white"]
                    elif is_today:
                        bg, fg = palette["today"], palette["text"]
                    else:
                        bg, fg = palette["white"], palette["text"]
                    btn = tk.Button(
                        grid, text=str(day_num), width=4, pady=5,
                        command=lambda d=chosen: self.apply_picked_date(target, d, popup),
                        state="normal" if is_allowed else "disabled",
                        bg=bg, fg=fg, disabledforeground="#929BA8",
                        activebackground="#B9D8F3", activeforeground=palette["text"],
                        relief="flat", bd=0, font=("Arial", 9, "bold"),
                        cursor="hand2" if is_allowed else "arrow")
                    btn.grid(row=r, column=c, padx=2, pady=2, sticky="nsew")

        def move_month(delta):
            y, m = month_state
            m += delta
            if m < 1:
                y, m = y - 1, 12
            elif m > 12:
                y, m = y + 1, 1
            draw(y, m)

        nav_button("‹", -1).pack(side="left")
        nav_button("›", 1).pack(side="right")
        draw()
        center_window(popup)

    def apply_picked_date(self, target, chosen_date, popup):
        self.set_readonly_value(target, chosen_date.isoformat())
        popup.destroy()
        if isinstance(self.manager, BookingManager) and target is self.entries[4]:
            self.update_booking_courts()
            self.update_booking_price()

    def update_membership_discount(self, event=None):
        membership_type = self.entries[2].get().strip().lower()
        discounts = getattr(BookingManager, "MEMBER_DISCOUNTS", {})
        if membership_type in discounts:
            percentage = int(discounts[membership_type] * 100)
            self.discount_hint.configure(
                text=f"Booking discount for {membership_type.title()} members: {percentage}%")
        else:
            self.discount_hint.configure(text="Booking discount: Select a membership type")

    def export_members(self):
        """Export all member information to a local CSV file."""
        members = self.manager.view_records()
        if not members:
            messagebox.showinfo("Export Members", "There are no member records to export.")
            return
        path = filedialog.asksaveasfilename(
            title="Save Member Information",
            defaultextension=".csv",
            filetypes=(("CSV files", "*.csv"), ("All files", "*.*")),
            initialfile="SportsCentre_Members.csv"
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)
                writer.writerow(self.fields)
                writer.writerows(members)
            messagebox.showinfo("Export Successful", "Member information saved to:\n" + path)
        except Exception as error:
            messagebox.showerror("Export Error", str(error))

    def update_payment_status(self, event=None):
        if isinstance(self.manager, FinanceManager):
            method = self.entries[5].get().strip().lower()
            status = "Unpaid" if method == "pending" else "Paid"
            self.entries[6].set(status)

    def update_booking_courts(self, event=None):
        """Refresh the court list whenever sport, date, time or duration changes."""
        if not isinstance(self.manager, BookingManager):
            return
        sport = self.entries[2].get().strip()
        selected_date = self.entries[4].get().strip()
        start_time = self.entries[5].get().strip()
        duration = self.entries[8].get().strip() or "1"
        current_court = self.entries[3].get().strip()
        exclude_id = self.entries[0].get().strip()
        if sport and selected_date:
            valid_times = self.manager.available_start_times(
                sport, selected_date, duration, current_court, exclude_id)
            self.entries[5]["values"] = valid_times
            if start_time and start_time not in valid_times:
                self.entries[5].set("")
                start_time = ""

        courts = self.manager.available_courts(
            sport, selected_date, start_time, duration, exclude_id)
        if courts:
            self.entries[3]["values"] = courts
            if current_court not in courts:
                self.entries[3].set("")
        else:
            self.entries[3]["values"] = ("FULL - No courts available",)
            self.entries[3].set("FULL - No courts available")

    def update_booking_price(self, event=None):
        sport = self.entries[2].get().strip()
        member_id = self.entries[7].get().strip()
        duration = self.entries[8].get().strip() or "1"
        if sport == "":
            return
        fee, error = self.manager.calculate_fee(sport, member_id, duration)
        if error:
            self.entries[6].configure(state="normal")
            self.entries[6].delete(0, tk.END)
            self.entries[6].configure(state="readonly")
            if member_id:
                messagebox.showwarning("Member ID", error)
            return
        self.entries[6].configure(state="normal")
        self.entries[6].delete(0, tk.END)
        self.entries[6].insert(0, format(fee, ".2f"))
        self.entries[6].configure(state="readonly")
        if member_id:
            member = self.manager.membership_manager.search_record(member_id)
            if member is not None:
                self.entries[1].delete(0, tk.END)
                self.entries[1].insert(0, member[1])
        self.update_booking_courts()

    def collect_input(self):
        record = []
        for entry in self.entries:
            record.append(entry.get().strip().replace("|", "/"))
        return record

    def add(self):
        # Assign generated IDs and initial ranking statistics automatically.
        if isinstance(self.manager, (BookingManager, MembershipManager,
                                     RankingManager, FinanceManager)):
            self.set_auto_fields()
        if isinstance(self.manager, RankingManager):
            for number in (3, 4, 5):
                self.entries[number].configure(state="normal")
                self.entries[number].delete(0, tk.END)
                self.entries[number].insert(0, "0")
                self.entries[number].configure(state="readonly")
        record = self.collect_input()
        # Store a clear label for non-member bookings when Member ID is left blank.
        if isinstance(self.manager, BookingManager) and record[7].strip() == "":
            record[7] = "NON-MEMBER"
        if isinstance(self.manager, FinanceManager):
            record[6] = "Unpaid" if record[5].lower() == "pending" else "Paid"
        missing_fields = [
            self.fields[index] for index, value in enumerate(record)
            if value == "" and not (
                isinstance(self.manager, BookingManager) and index == 7
            )
        ]
        if missing_fields:
            messagebox.showwarning(
                "Missing Data",
                "Please fill in all required fields. Member ID is optional for non-members."
            )
            return
        error = self.manager.validate_record(record)
        if error != "":
            messagebox.showerror("Invalid Data", error)
            return
        if self.manager.add_record(record):
            extra_message = ""
            if isinstance(self.manager, MembershipManager):
                payment_created = self.style.finance_manager.create_membership_payment(record)
                if payment_created:
                    extra_message = "\nA pending membership payment has been added to the Billing, Payments & Finance page."
                else:
                    extra_message = "\nWarning: the membership payment record could not be created on the Billing, Payments & Finance page."
            elif isinstance(self.manager, BookingManager):
                payment_created = self.style.finance_manager.create_booking_payment(record)
                if payment_created:
                    extra_message = "\nA pending court rental payment has been added to the Billing, Payments & Finance page."
                else:
                    extra_message = "\nWarning: the booking payment record could not be created on the Billing, Payments & Finance page."

            if extra_message != "" and hasattr(self.style, "finance_page"):
                self.style.finance_page.refresh()
            # Refresh the saved-record table first, then clear the form for the next entry.
            self.refresh()
            self.style.refresh_stats()
            self.clear()
            messagebox.showinfo("Success", "Record added successfully." + extra_message)
        else:
            messagebox.showerror("Duplicate ID", "This ID already exists.")

    def update(self):
        record = self.collect_input()
        if isinstance(self.manager, FinanceManager):
            record[6] = "Unpaid" if record[5].lower() == "pending" else "Paid"
        if any(value == "" for value in record):
            messagebox.showwarning("Missing Data", "Please fill in all fields.")
            return
        error = self.manager.validate_record(record)
        if error != "":
            messagebox.showerror("Invalid Data", error)
            return
        if self.manager.update_record(record[0], record):
            sync_message = ""
            if isinstance(self.manager, BookingManager):
                self.style.finance_manager.sync_booking_payment(record)
                sync_message = "\nThe related Finance transaction has also been updated."
                if hasattr(self.style, "finance_page"):
                    self.style.finance_page.refresh()
            elif isinstance(self.manager, MembershipManager):
                invoice_updated = self.style.finance_manager.sync_membership_payment(record)
                if invoice_updated:
                    sync_message = "\nThe related Unpaid membership invoice has also been updated."
                else:
                    sync_message = "\nAny Paid membership invoice was kept unchanged to preserve financial history."
                if hasattr(self.style, "finance_page"):
                    self.style.finance_page.refresh()
            messagebox.showinfo("Success", "Record updated successfully." + sync_message)
            self.clear()
            self.refresh()
            self.style.refresh_stats()
        else:
            messagebox.showerror("Not Found", "Select a record and enter its ID.")

    def delete(self):
        record_id = self.entries[0].get().strip()
        if record_id == "":
            messagebox.showwarning("Missing ID", "Enter or select a record ID.")
            return
        if isinstance(self.manager, BookingManager):
            confirm_text = ("Cancel this booking? Its related payment record will also be deleted "
                            "from Billing, Payments & Finance.")
        elif isinstance(self.manager, MembershipManager):
            if self.style.finance_manager.membership_has_paid_invoice(record_id):
                messagebox.showwarning(
                    "Paid Membership Invoice",
                    "This member has a Paid Finance transaction. The member cannot be deleted "
                    "because the financial history must be preserved. You may change the member status to Suspended.")
                return
            confirm_text = ("Delete this member? The related Unpaid membership invoice "
                            "will also be deleted from Finance.")
        else:
            confirm_text = "Delete this record?"

        if messagebox.askyesno("Confirm Delete", confirm_text):
            if self.manager.delete_record(record_id):
                # Keep Module 1 and Module 4 synchronized: cancelling a booking
                # also removes the automatically generated BILL transaction.
                if isinstance(self.manager, BookingManager):
                    self.style.finance_manager.delete_record("BILL" + record_id)
                elif isinstance(self.manager, MembershipManager):
                    self.style.finance_manager.delete_record("MEM" + record_id)
                if isinstance(self.manager, (BookingManager, MembershipManager)) and hasattr(self.style, "finance_page"):
                    self.style.finance_page.refresh()
                messagebox.showinfo("Success", "Record deleted.")
                self.clear()
                self.refresh()
                self.style.refresh_stats()
            else:
                messagebox.showerror("Not Found", "Record ID was not found.")

    def display_record(self, record):
        # Add RM only in the table display; keep the saved numeric value unchanged.
        display_values = list(record)
        if isinstance(self.manager, BookingManager):
            display_values[6] = "RM " + format(float(display_values[6]), ".2f")
        elif isinstance(self.manager, FinanceManager):
            display_values[4] = "RM " + format(float(display_values[4]), ".2f")
        return display_values

    def ordered_records(self, records):
        """Group Finance records by payment status: Paid first, then Unpaid."""
        if isinstance(self.manager, FinanceManager):
            return sorted(
                records,
                key=lambda record: 0 if len(record) > 6 and record[6].strip().lower() == "paid" else 1
            )
        return records

    def search(self):
        keyword = self.search_entry.get().strip().lower()
        matches = []
        for record in self.manager.view_records():
            if any(keyword in value.lower() for value in record):
                matches.append(record)
        self.clear_table()
        for record in self.ordered_records(matches):
            self.tree.insert("", "end", values=self.display_record(record))

    def refresh(self):
        self.clear_table()
        for record in self.ordered_records(self.manager.view_records()):
            self.tree.insert("", "end", values=self.display_record(record))

    def clear_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def clear(self):
        # Clear selection so the form is ready for a completely new record.
        if hasattr(self, "tree"):
            selected = self.tree.selection()
            if selected:
                self.tree.selection_remove(selected)
            self.tree.focus("")

        if hasattr(self, "add_button"):
            self.add_button.grid()
        for number, entry in enumerate(self.entries):
            readonly = ((isinstance(self.manager, BookingManager) and number in (0, 4, 6)) or
                        (isinstance(self.manager, MembershipManager) and number in (0, 4)) or
                        (isinstance(self.manager, RankingManager) and number in (0, 3, 4, 5)) or
                        (isinstance(self.manager, FinanceManager) and number in (0, 1)))
            if readonly:
                entry.configure(state="normal")
                entry.delete(0, tk.END)
                entry.configure(state="readonly")
            elif isinstance(entry, ttk.Combobox):
                entry.set("")
            else:
                entry.delete(0, tk.END)
        if isinstance(self.manager, (BookingManager, MembershipManager,
                                     RankingManager, FinanceManager)):
            self.set_auto_fields()
        self.search_entry.delete(0, tk.END)
        if isinstance(self.manager, RankingManager):
            self.match_result_entry.set("")
        if isinstance(self.manager, MembershipManager):
            self.update_membership_discount()

    def select_record(self, event):
        selected = self.tree.selection()
        if selected:
            if hasattr(self, "add_button"):
                self.add_button.grid_remove()
            values = list(self.tree.item(selected[0], "values"))
            # Remove the display-only currency prefix before putting values in the form.
            if isinstance(self.manager, BookingManager):
                values[6] = str(values[6]).replace("RM ", "", 1)
            elif isinstance(self.manager, FinanceManager):
                values[4] = str(values[4]).replace("RM ", "", 1)

            for number in range(len(self.entries)):
                if ((isinstance(self.manager, BookingManager) and number in (0, 4, 6)) or
                        (isinstance(self.manager, MembershipManager) and number in (0, 4)) or
                        (isinstance(self.manager, RankingManager) and number in (0, 3, 4, 5)) or
                        (isinstance(self.manager, FinanceManager) and number in (0, 1))):
                    self.entries[number].configure(state="normal")
                    self.entries[number].delete(0, tk.END)
                    if isinstance(self.manager, BookingManager) and number == 6:
                        self.entries[number].insert(0, format(float(values[number]), ".2f"))
                    else:
                        self.entries[number].insert(0, values[number])
                    self.entries[number].configure(state="readonly")
                elif isinstance(self.entries[number], ttk.Combobox):
                    self.entries[number].set(values[number])
                else:
                    self.entries[number].delete(0, tk.END)
                    self.entries[number].insert(0, values[number])

    def record_match_result(self):
        # Apply one match result to the selected player's cumulative statistics.
        player_id = self.entries[0].get().strip()
        result = self.match_result_entry.get().strip()
        if player_id == "":
            messagebox.showwarning("Missing Player ID", "Enter or select a Player ID first.")
            return
        if result not in ("Win", "Loss"):
            messagebox.showwarning("Missing Match Result", "Please select Win or Loss.")
            return

        player = self.manager.search_record(player_id)
        if player is None:
            messagebox.showerror("Player Not Found", "Add the player first, then record a match result.")
            return

        sport_key = player[2].lower()
        win_points, loss_deduction = self.manager.SPORT_POINTS[sport_key]
        wins = int(player[3])
        losses = int(player[4])
        points = int(player[5])

        if result == "Win":
            wins += 1
            points += win_points
            change_text = "+{} points".format(win_points)
        else:
            losses += 1
            points = max(0, points - loss_deduction)
            change_text = "-{} points (minimum total: 0)".format(loss_deduction)

        updated_player = [player[0], player[1], player[2],
                          str(wins), str(losses), str(points)]
        if self.manager.update_record(player_id, updated_player):
            self.refresh()
            self.style.refresh_stats()
            for number, value in ((3, wins), (4, losses), (5, points)):
                self.entries[number].configure(state="normal")
                self.entries[number].delete(0, tk.END)
                self.entries[number].insert(0, str(value))
                self.entries[number].configure(state="readonly")
            messagebox.showinfo(
                "Match Result Saved",
                "Name: {}\nResult: {}\nPoint: {}\nTotal: {}".format(
                    player[1], result, change_text, points)
            )

    def show_player_rankings(self):
        # Read all saved players and sort them by points, then wins.
        players = self.manager.view_records()
        if not players:
            messagebox.showinfo("Player Rankings", "No player records are available yet.")
            return

        players = sorted(
            players,
            key=lambda record: (int(record[5]), int(record[3])),
            reverse=True
        )

        popup = tk.Toplevel(self.frame)
        popup.title("Player Rankings")
        popup.geometry("760x470")
        popup.transient(self.frame.winfo_toplevel())

        ttk.Label(
            popup, text="PLAYER RANKINGS",
            style="PageTitle.TLabel"
        ).pack(anchor="w", padx=16, pady=(14, 4))
        ttk.Label(
            popup,
            text="Players are ranked by Points (highest first). Wins are used to break ties.",
            style="Subtitle.TLabel"
        ).pack(anchor="w", padx=16, pady=(0, 4))

        sports_text = ", ".join(self.manager.get_unique_sports())
        ttk.Label(
            popup,
            text="Sports represented: " + sports_text,
            style="Subtitle.TLabel"
        ).pack(anchor="w", padx=16, pady=(0, 12))

        columns = ("Rank", "Player ID", "Player Name", "Sport",
                   "Wins", "Losses", "Points")
        table = ttk.Treeview(popup, columns=columns, show="headings", height=14)
        for column in columns:
            table.heading(column, text=column)
            table.column(column, width=95, anchor="center")
        table.column("Player Name", width=150)
        table.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        for rank, player in enumerate(players, start=1):
            values = (rank, player[0], player[1], player[2],
                      player[3], player[4], player[5])
            table.insert("", "end", values=values)
        center_window(popup)

    def create_finance_summary(self, parent):
        summary = ttk.LabelFrame(parent, text="Daily Revenue Summary", padding=8)
        summary.pack(fill="x", pady=(12, 0))
        self.revenue_date = ttk.Entry(summary, width=16, state="readonly")
        self.revenue_date.pack(side="left", padx=4)
        self.set_readonly_value(self.revenue_date, date.today().strftime("%Y-%m-%d"))
        self.revenue_date.bind("<Button-1>", lambda event: self.open_date_picker(self.revenue_date))
        self.revenue_date.bind("<Return>", lambda event: self.open_date_picker(self.revenue_date))
        self.revenue_date.configure(cursor="hand2")
        ttk.Button(summary, text="Calculate", command=self.show_revenue).pack(
            side="left", padx=4)
        self.revenue_result = ttk.Label(
            summary,
            text="Court Rental: RM 0.00   |   Coaching: RM 0.00   |   Retail: RM 0.00   |   Membership: RM 0.00   |   TOTAL: RM 0.00",
            wraplength=850,
            justify="left"
        )
        self.revenue_result.pack(anchor="w", fill="x", padx=4, pady=(8, 2))
        # Show the selected day's totals immediately; Calculate can refresh them.
        self.show_revenue()

    def show_revenue(self):
        date_value = self.revenue_date.get().strip()
        if not valid_date(date_value):
            messagebox.showwarning("Invalid Date", "Enter a real date as YYYY-MM-DD.")
            return
        totals = self.manager.daily_revenue_by_category(date_value)
        total = 0.0
        result = []
        for category in totals:
            total = total + totals[category]
            result.append(category + ": RM " + str(round(totals[category], 2)))
        result.append("TOTAL: RM " + str(round(total, 2)))
        self.revenue_result.config(text="   |   ".join(result))

    def show_booking_calendar(self):
        """Display court availability as a simple colour-coded list with dividers."""
        popup = tk.Toplevel(self.frame)
        popup.title("Hourly Court Availability")
        # Use a larger, centred window so the availability list is easier to view.
        popup_width = 900
        popup_height = 680
        popup.minsize(760, 560)
        popup.transient(self.frame.winfo_toplevel())
        popup.geometry(f"{popup_width}x{popup_height}")

        palette = {
            "navy": "#1E426B", "pale": "#EAF2FA", "line": "#C8D4E2",
            "green_bg": "#E3F4E9", "green_fg": "#237A45",
            "red_bg": "#FCE8E8", "red_fg": "#B83232", "white": "#FFFFFF",
            "text": "#24415F", "muted": "#64748B"
        }

        top = tk.Frame(popup, bg=palette["pale"], padx=14, pady=12)
        top.pack(fill="x")
        tk.Label(top, text="Sport:", bg=palette["pale"], fg=palette["text"],
                 font=("Arial", 10, "bold")).pack(side="left")
        sport_choice = ttk.Combobox(
            top, width=16, state="readonly",
            values=("Badminton", "Futsal", "Swimming", "Gym"))
        sport_choice.pack(side="left", padx=(6, 16))
        sport_choice.set("Badminton")

        location_label = tk.Label(top, text="Court:", bg=palette["pale"], fg=palette["text"],
                                  font=("Arial", 10, "bold"))
        location_label.pack(side="left")
        location_choice = ttk.Combobox(top, width=23, state="readonly")
        location_choice.pack(side="left", padx=(6, 16))

        tk.Label(top, text="Booking Date:", bg=palette["pale"], fg=palette["text"],
                 font=("Arial", 10, "bold")).pack(side="left")
        date_value = tk.StringVar(value=date.today().strftime("%Y-%m-%d"))
        date_entry = ttk.Entry(top, width=14, textvariable=date_value, state="readonly")
        date_entry.pack(side="left", padx=7)
        date_entry.bind("<Button-1>", lambda event: self.open_date_picker(date_entry))

        table_heading = tk.Label(
            popup, text="TIME     |     AVAILABILITY",
            bg=palette["navy"], fg=palette["white"],
            font=("Arial", 10, "bold"), anchor="w", padx=12, pady=10)
        table_heading.pack(fill="x", padx=14, pady=(12, 0))

        list_outer = tk.Frame(popup, bg=palette["white"], bd=1, relief="solid",
                              highlightbackground=palette["line"])
        list_outer.pack(fill="both", expand=True, padx=14, pady=(0, 8))
        canvas = tk.Canvas(list_outer, bg=palette["white"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_outer, orient="vertical", command=canvas.yview)
        rows_frame = tk.Frame(canvas, bg=palette["white"])
        rows_window = canvas.create_window((0, 0), window=rows_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        rows_frame.bind("<Configure>", lambda event: canvas.configure(
            scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda event: canvas.itemconfigure(
            rows_window, width=event.width))

        def refresh_calendar(event=None):
            selected_date = date_entry.get().strip()
            selected_sport = sport_choice.get().strip().lower()
            selected_location = location_choice.get().strip()
            if not valid_date(selected_date):
                messagebox.showwarning(
                    "Invalid Date", "Choose a date within the next 30 days.")
                return
            for child in rows_frame.winfo_children():
                child.destroy()

            bookings = []
            for record in self.manager.view_records():
                if record[4] != selected_date:
                    continue
                try:
                    begin = int(record[5].split(":")[0])
                    length = (int(record[8]) if len(record) > 8
                              and record[8].isdigit() else 1)
                    bookings.append((record[3].strip().lower(), begin, begin + length))
                except (ValueError, IndexError):
                    continue

            sport_locations = self.manager.SPORT_COURTS.get(selected_sport, [])
            if selected_location not in sport_locations:
                return

            for hour in range(8, 22):
                status = "Available"
                for booked_location, booked_start, booked_end in bookings:
                    if (booked_location == selected_location.lower()
                            and booked_start <= hour < booked_end):
                        status = "BOOKED"
                        break
                row = tk.Frame(rows_frame, bg=palette["white"])
                row.pack(fill="x")
                tk.Label(row, text="{:02d}:00".format(hour), width=22, anchor="w",
                         padx=12, pady=8, bg=palette["white"], fg=palette["text"],
                         font=("Arial", 10)).pack(side="left")
                is_available = status == "Available"
                tk.Label(row, text=status, width=18, anchor="center", padx=8, pady=5,
                         bg=palette["green_bg"] if is_available else palette["red_bg"],
                         fg=palette["green_fg"] if is_available else palette["red_fg"],
                         font=("Arial", 9, "bold")).pack(side="right", padx=12, pady=3)
                tk.Frame(rows_frame, height=1, bg=palette["line"]).pack(fill="x")

        def update_location_options(event=None):
            selected_sport = sport_choice.get().strip().lower()
            locations = self.manager.SPORT_COURTS.get(selected_sport, [])
            location_choice.configure(values=locations)
            if locations:
                location_choice.set(locations[0])
            location_label.configure(text={
                "badminton": "Court:", "futsal": "Court:",
                "swimming": "Lane:", "gym": "Zone:"
            }.get(selected_sport, "Court:"))
            table_heading.configure(
                text="{}: {}     |     TIME     |     AVAILABILITY".format(
                    location_label.cget("text").rstrip(":"),
                    location_choice.get()))
            refresh_calendar()

        def refresh_with_heading(event=None):
            table_heading.configure(
                text="{}: {}     |     TIME     |     AVAILABILITY".format(
                    location_label.cget("text").rstrip(":"), location_choice.get()))
            refresh_calendar()

        ttk.Button(top, text="Refresh", command=refresh_with_heading,
                   style="Primary.TButton").pack(side="left", padx=8)
        sport_choice.bind("<<ComboboxSelected>>", update_location_options)
        location_choice.bind("<<ComboboxSelected>>", refresh_with_heading)
        date_value.trace_add("write", lambda *_: refresh_calendar())
        update_location_options()
        tk.Label(popup,
                 text="Green = Available     Red = BOOKED     |     Click the date field to open the calendar.",
                 bg=palette["white"], fg=palette["muted"],
                 font=("Arial", 9), anchor="w").pack(fill="x", padx=16, pady=(0, 10))
        refresh_calendar()
        center_window(popup)


# -------------------- LOGIN PAGE --------------------

class LoginPage:
    """Simple login screen shown before opening the management system."""

    USERNAME = "admin"
    PASSWORD = "6767"

    def __init__(self, root, on_success):
        self.root = root
        self.on_success = on_success
        root.title("Sports Centre Management System - Login")
        root.geometry("560x470")
        root.minsize(500, 430)
        root.configure(bg="#F3F6FB")
        root._app_icon = tk.PhotoImage(
            file=os.path.join(os.path.dirname(os.path.abspath(__file__)), "dumbbell.png"))
        root.iconphoto(True, root._app_icon)

        panel = tk.Frame(root, bg="white", highlightbackground="#D7E0EA",
                         highlightthickness=1, padx=38, pady=30)
        panel.pack(fill="both", expand=True, padx=34, pady=30)

        tk.Label(panel, text="🏋", bg="white", fg="#173B67",
                 font=("Arial", 34, "bold")).pack(pady=(0, 4))
        tk.Label(panel, text="SPORTS CENTRE", bg="white", fg="#173B67",
                 font=("Arial", 22, "bold")).pack()
        tk.Label(panel, text="MANAGEMENT SYSTEM LOGIN", bg="white", fg="#64748B",
                 font=("Arial", 10, "bold")).pack(pady=(4, 24))

        tk.Label(panel, text="Username", bg="white", fg="#334155",
                 font=("Arial", 10, "bold")).pack(anchor="w")
        self.username = ttk.Entry(panel, font=("Arial", 12))
        self.username.pack(fill="x", ipady=6, pady=(6, 15))

        tk.Label(panel, text="Password", bg="white", fg="#334155",
                 font=("Arial", 10, "bold")).pack(anchor="w")
        password_row = tk.Frame(panel, bg="white")
        password_row.pack(fill="x", pady=(6, 18))
        self.password = ttk.Entry(password_row, show="*", font=("Arial", 12))
        self.password.pack(side="left", fill="x", expand=True, ipady=6)
        self.password_visible = False
        self.toggle_password_button = ttk.Button(
            password_row, text="Show", width=8, command=self.toggle_password
        )
        self.toggle_password_button.pack(side="left", padx=(8, 0), ipady=3)
        self.password.bind("<Return>", lambda event: self.login())

        ttk.Button(panel, text="LOGIN", style="Login.TButton",
                   command=self.login).pack(fill="x", ipady=7)
        tk.Label(panel, text="Please sign in to continue.", bg="white", fg="#64748B",
                 font=("Arial", 9)).pack(pady=(15, 0))
        self.username.focus_set()
        center_window(root)

    def toggle_password(self):
        """Show or hide the password currently entered by the user."""
        self.password_visible = not self.password_visible
        self.password.configure(show="" if self.password_visible else "*")
        self.toggle_password_button.configure(
            text="Hide" if self.password_visible else "Show"
        )

    def login(self):
        credentials = os.path.join(os.path.dirname(os.path.abspath(__file__)), "login.txt")
        expected_username, expected_password = self.USERNAME, self.PASSWORD
        try:
            with open(credentials, "r", encoding="utf-8") as file:
                saved = file.read().strip().split("|", 1)
            if len(saved) == 2:
                expected_username, expected_password = saved
        except FileNotFoundError:
            pass
        entered_password = self.password.get()
        # Support both the PBKDF2 hashes written by app.py and older
        # plain-text login.txt files created by previous project versions.
        if expected_password.startswith("pbkdf2$"):
            try:
                algorithm, iterations, salt, expected_digest = expected_password.split("$", 3)
                if algorithm != "pbkdf2":
                    password_is_valid = False
                else:
                    actual_digest = hashlib.pbkdf2_hmac(
                        "sha256",
                        entered_password.encode("utf-8"),
                        bytes.fromhex(salt),
                        int(iterations)
                    ).hex()
                    password_is_valid = hmac.compare_digest(
                        actual_digest, expected_digest
                    )
            except (ValueError, TypeError):
                password_is_valid = False
        else:
            password_is_valid = hmac.compare_digest(
                entered_password, expected_password
            )

        if (self.username.get().strip() == expected_username
                and password_is_valid):
            for widget in self.root.winfo_children():
                widget.destroy()
            self.on_success()
        else:
            messagebox.showerror("Login Failed", "Incorrect username or password. Please try again.")
            self.password.delete(0, tk.END)
            self.password.focus_set()



