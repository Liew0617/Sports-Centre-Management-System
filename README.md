# Sports Centre Management System

A Python 3.10+ and Tkinter coursework prototype with four integrated modules.

## How to run
1. Extract the complete ZIP into one folder.
2. Keep all `.py` files and `dumbbell.png` in the same folder.
3. Run `python main.py` from that folder.
4. Enter the default credentials manually on the login screen:
   - Username: `admin`
   - Password: `6767`

The Username field is blank when the login page opens; type the username yourself.

## Project structure
- `main.py` — small launcher only; it calls `start_application()`.
- `app.py` — main application window, main menu, settings, logout and exit.
- `ui_pages.py` — reusable GUI pages, forms, tables, login screen and booking availability window.
- `core.py` — shared validation, date/time options and `RecordManager` parent class.
- `booking.py` — Module 1: Facility & Court Booking.
- `membership.py` — Module 2: Membership Registration.
- `ranking.py` — Module 3: Player Rankings & Ratings.
- `finance.py` — Module 4: Billing, Payments & Finance.
- `managers.py` — convenience imports for the four module managers.
- `dumbbell.png` / `dumbbell.ico` — application icon assets.

## Settings
Use the **Settings** button in the application header to:
- Change the login password.
- Log out and return to the login screen.
- Exit the application.

The default password is `6767`. After changing it, the application saves the new password in a local `login.txt` file beside the Python files. Keep that file private.

## Booking availability
The hourly availability window reads saved booking records and their full duration (1–3 hours). A reserved court is marked `BOOKED` for every hour included in the reservation. The booking form also checks overlapping reservations before saving.

## Data files
The system creates local text data files when records are saved:
- `bookings.txt`
- `members.txt`
- `players.txt`
- `transactions.txt`

Keep these files in the same working folder when running the application so saved records remain available.

## Notes
- Prices, membership discounts and court/zone quantities are coursework sample settings.
- The login is a simple local prototype, not a production authentication system.
- Run the program on the target Windows computer to confirm GUI behaviour in its actual display environment.


## Sport-filtered hourly availability
In Module 1, the Hourly Court Availability window now has a Sport selector.
Only the courts/zones for the selected sport are shown. Changing the sport or
booking date refreshes the table.

The booking form refreshes available start times after sport, date, duration,
or court selection changes. For the requested example, a reservation on a
specific court from 08:00 for 2 hours marks 08:00, 09:00 and 10:00 as unavailable
new start times for that same court. Other courts remain independently available.


## Booking Member ID (optional manual input)
Module 1 Member ID is a normal text field. Type an active Member ID to apply
the membership discount. Leave it blank for a non-member; the public fee applies.
For non-members, Customer Name must still be entered manually.
After a successful Add Record, the saved table refreshes, the input form clears,
the selected row is deselected, a new Booking ID is generated, and a success
message appears.


## Non-member booking label
When the Booking Member ID input is left blank, the application automatically
stores and displays `NON-MEMBER`. The booking uses the public price and does
not attempt a membership lookup. A typed valid active Member ID still applies
the appropriate membership discount.


## Display compatibility
The application now sizes itself using the available screen dimensions and
starts maximized on Windows where supported. Main Menu Open Module controls use
a standard Tk button with explicit foreground/background colors so the label
remains visible across different ttk themes and Windows display settings.


## Final code cleanup
- Removed unused imports from the shared core, finance and ranking modules.
- Added explicit Tkinter messagebox imports to modules that display file errors.
- Kept managers.py as a convenience re-export module; its imports are intentional.
- Removed generated __pycache__ files from the shareable project package.
- No application features or data formats were intentionally removed.

## Additional data protection and synchronization
- Updating a booking also updates its generated Finance transaction.
- Updating a member updates the related Unpaid membership invoice. Paid invoices are preserved as financial history.
- Deleting a member with a Paid membership invoice is blocked; suspend the member instead. Deleting a member with an Unpaid invoice removes that invoice too.
- Settings includes Backup Data and Restore Data for the application's text data files and login credentials.
- New passwords are stored as salted PBKDF2-HMAC-SHA256 hashes. Existing plain-text credentials remain readable for migration compatibility until the password is changed.
- Names may contain letters, spaces, apostrophes and hyphens (for example, Anne-Marie and O'Connor).
