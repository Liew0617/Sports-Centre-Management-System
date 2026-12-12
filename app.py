"""Main application window and application-level navigation/settings."""
import os
import hashlib
import hmac
import secrets
import tkinter as tk
from tkinter import ttk, messagebox
from managers import BookingManager, MembershipManager, RankingManager, FinanceManager
from ui_pages import PageContainer, ModulePage, LoginPage


def center_window(window):
    """Center a Tkinter window on the screen after its widgets are laid out."""
    window.update_idletasks()
    width = window.winfo_reqwidth()
    height = window.winfo_reqheight()
    try:
        current = window.geometry().split("+")[0].split("x")
        width = max(width, int(current[0]))
        height = max(height, int(current[1]))
    except (ValueError, IndexError):
        pass
    x = max(0, (window.winfo_screenwidth() - width) // 2)
    y = max(0, (window.winfo_screenheight() - height) // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")

# -------------------- PASSWORD SECURITY HELPERS --------------------
def hash_password(password):
    """Return a salted PBKDF2 password hash for local credential storage."""
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"),
                                 bytes.fromhex(salt), 200000).hex()
    return "pbkdf2$200000${}${}".format(salt, digest)

def verify_password(password, stored_value):
    """Verify new PBKDF2 credentials and migrate-compatible legacy plain text."""
    if stored_value.startswith("pbkdf2$"):
        try:
            _, iterations, salt, expected = stored_value.split("$", 3)
            digest = hashlib.pbkdf2_hmac(
                "sha256", password.encode("utf-8"), bytes.fromhex(salt), int(iterations)
            ).hex()
            return hmac.compare_digest(digest, expected)
        except (ValueError, TypeError):
            return False
    return hmac.compare_digest(password, stored_value)


# -------------------- MAIN APPLICATION --------------------

class SportsCentreApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sports Centre Management System")
        # Adapt to the available screen instead of forcing a fixed 1280x800
        # window that may be clipped on smaller displays or high-DPI laptops.
        self.root.update_idletasks()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        initial_width = min(1280, max(900, screen_width - 40))
        initial_height = min(800, max(600, screen_height - 80))
        self.root.geometry("{}x{}+0+0".format(initial_width, initial_height))
        self.root.minsize(900, 600)
        self.root.configure(bg="#F3F6FB")
        # On Windows, start maximized so all four module cards and their buttons
        # have enough room. If the window manager does not support this state,
        # keep the responsive geometry above.
        try:
            self.root.state("zoomed")
        except tk.TclError:
            pass
        self.root._app_icon = tk.PhotoImage(
            file=os.path.join(os.path.dirname(os.path.abspath(__file__)), "dumbbell.png"))
        self.root.iconphoto(True, self.root._app_icon)

        self.setup_style()

        header = tk.Frame(root, bg="#173B67", height=96)
        header.pack(fill="x")
        header.pack_propagate(False)

        brand_row = tk.Frame(header, bg="#173B67")
        brand_row.pack(anchor="w", padx=27, pady=(2, 0))
        self.header_dumbbell = tk.PhotoImage(
            file=os.path.join(os.path.dirname(os.path.abspath(__file__)), "dumbbell_header.png"))
        tk.Label(brand_row, image=self.header_dumbbell, bg="#173B67").pack(side="left", padx=(0, 10))
        tk.Label(brand_row, text="SPORTS CENTRE", bg="#173B67", fg="white",
                 font=("Arial", 22, "bold")).pack(side="left", anchor="center")
        tk.Label(header, text="BOOKING   |   MEMBERSHIP   |   PLAYER RANKINGS   |   FINANCE",
                 bg="#173B67", fg="#D7E6F7",
                 font=("Arial", 9, "bold")).place(x=29, y=70)
        ttk.Button(header, text="⚙ Settings", command=self.open_settings,
                   style="Menu.TButton").place(relx=0.98, rely=0.5, anchor="e")

        self.booking_manager = BookingManager()
        self.membership_manager = MembershipManager()
        self.booking_manager.membership_manager = self.membership_manager
        self.ranking_manager = RankingManager()
        self.finance_manager = FinanceManager()

        stats = ttk.Frame(root, padding=(16, 12), style="App.TFrame")
        stats.pack(fill="x")
        self.stat_labels = []
        stat_info = [
            ("BOOKINGS", self.booking_manager),
            ("MEMBERS", self.membership_manager),
            ("PLAYERS", self.ranking_manager),
            ("TRANSACTIONS", self.finance_manager)
        ]
        for title, manager in stat_info:
            card = ttk.Frame(stats, style="Card.TFrame", padding=(15, 10))
            card.pack(side="left", fill="x", expand=True, padx=5)
            ttk.Label(card, text=title, style="CardTitle.TLabel").pack(anchor="w")
            value = ttk.Label(card, text=str(len(manager.view_records())),
                              style="CardValue.TLabel")
            value.pack(anchor="w")
            self.stat_labels.append((value, manager))

        # A page container replaces Notebook so module tabs are never shown.
        self.notebook = PageContainer(root)

        # Main Menu is the only navigation point for the four modules.
        self.main_menu = ttk.Frame(self.notebook, style="Page.TFrame", padding=16)
        self.notebook.add(self.main_menu, text="Main Menu")

        ttk.Label(self.main_menu, text="MANAGEMENT MODULES",
                  style="MenuHeading.TLabel").pack(anchor="w", pady=(0, 3))
        ttk.Label(self.main_menu, text="Choose a module to manage your sports centre operations.",
                  style="MenuSubtitle.TLabel").pack(anchor="w", pady=(0, 8))

        # Center the welcome heading between the module introduction and module cards.
        welcome = tk.Frame(self.main_menu, bg="#E7F0FA", padx=18, pady=16,
                           highlightbackground="#D4E2F0", highlightthickness=1)
        welcome.pack(fill="x", pady=(4, 16))
        tk.Label(welcome, text="YOUR SPORTS CENTRE, MANAGED IN ONE PLACE",
                 bg="#E7F0FA", fg="#173B67",
                 font=("Arial", 21, "bold"),
                 anchor="center", justify="center").pack(fill="x", expand=True)

        menu_cards = ttk.Frame(self.main_menu, style="Page.TFrame")
        menu_cards.pack(fill="both", expand=True)

        menu_items = [
            ("01", "Facility & Court Booking",
             "Create and manage court reservations. View hourly availability.", 1),
            ("02", "Membership Registration",
             "Register members and manage membership details and status.", 2),
            ("03", "Player Rankings & Ratings",
             "Maintain player records, wins, losses and ranking points.", 3),
            ("04", "Billing, Payments & Finance",
             "Record payments and review daily revenue by category.", 4)
        ]

        for index, item in enumerate(menu_items):
            number, title, description, tab_number = item
            card = ttk.Frame(menu_cards, style="Card.TFrame", padding=14)
            row = index // 2
            column = index % 2
            card.grid(row=row, column=column, sticky="nsew",
                      padx=8, pady=8)

            # Larger card typography improves readability while keeping
            # the module button visible at the bottom-right of each card.
            top_line = tk.Frame(card, bg="white")
            top_line.pack(fill="x")
            tk.Label(top_line, text=number, bg="#DCEAF8", fg="#1D5D9B",
                     font=("Arial", 20, "bold"), width=3, pady=7).pack(side="left")
            ttk.Label(top_line, text=title, style="MenuCardTitle.TLabel").pack(
                side="left", anchor="w", padx=14)
            ttk.Label(card, text=description, wraplength=420,
                      justify="left", style="MenuDescription.TLabel").pack(
                          anchor="w", pady=(12, 10), fill="x")
            open_button = tk.Button(
                card, text="OPEN MODULE  →",
                command=lambda index=tab_number: self.notebook.select(index),
                bg="#1D5D9B", fg="#FFFFFF",
                activebackground="#174A7C", activeforeground="#FFFFFF",
                font=("Arial", 10, "bold"),
                padx=18, pady=8, relief="flat", bd=0,
                cursor="hand2", takefocus=True
            )
            open_button.pack(anchor="e", side="bottom", pady=(5, 0))

        menu_cards.columnconfigure(0, weight=1, uniform="menu")
        menu_cards.columnconfigure(1, weight=1, uniform="menu")
        menu_cards.rowconfigure(0, weight=1, uniform="menu")
        menu_cards.rowconfigure(1, weight=1, uniform="menu")

        # MODULE 1 - Facility & Court Booking GUI
        self.booking_page = ModulePage(self.notebook, "Facility & Court Booking",
                                       self.booking_manager, self)

        # MODULE 2 - Membership Registration GUI
        self.membership_page = ModulePage(self.notebook, "Membership Registration",
                                          self.membership_manager, self)

        # MODULE 3 - Player Rankings & Ratings GUI
        self.ranking_page = ModulePage(self.notebook, "Player Rankings & Ratings",
                                       self.ranking_manager, self)

        # MODULE 4 - Billing, Payments & Finance GUI
        self.finance_page = ModulePage(self.notebook, "Billing, Payments & Finance",
                                       self.finance_manager, self)

        self.notebook.select(0)

        footer = tk.Label(root, text="Sports Centre Management System",
                          bg="#E8EEF6", fg="#52657A", font=("Arial", 9), pady=7)
        footer.pack(fill="x")

    def open_settings(self):
        """Open settings for password changes, logout and application exit."""
        window = tk.Toplevel(self.root)
        window.title("Settings")
        window.geometry("430x410")
        window.resizable(False, False)
        window.transient(self.root)
        window.grab_set()
        panel = ttk.Frame(window, padding=22)
        panel.pack(fill="both", expand=True)
        ttk.Label(panel, text="SYSTEM SETTINGS", style="PageTitle.TLabel").pack(anchor="w", pady=(0, 12))
        ttk.Button(panel, text="Change Password", style="Primary.TButton",
                   command=lambda: self.change_password(window)).pack(fill="x", pady=6, ipady=5)
        ttk.Button(panel, text="Log Out", style="Update.TButton",
                   command=lambda: self.logout(window)).pack(fill="x", pady=6, ipady=5)
        ttk.Button(panel, text="Exit Application", style="Danger.TButton",
                   command=self.exit_application).pack(fill="x", pady=6, ipady=5)
        tk.Button(panel, text="Close", command=window.destroy,
                  bg="#CBD5E1", fg="#1E293B", activebackground="#B6C3D3",
                  activeforeground="#0F172A", relief="raised", bd=1,
                  font=("Arial", 10, "bold"), cursor="hand2").pack(
                      fill="x", pady=(14, 0), ipady=5)
        center_window(window)

    def change_password(self, settings_window=None):
        """Change the local login password and persist it for the next login."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Change Password")
        dialog.resizable(False, False)
        dialog.transient(settings_window or self.root)
        dialog.grab_set()
        panel = ttk.Frame(dialog, padding=20)
        panel.pack(fill="both", expand=True)
        dialog.geometry("430x350")
        password_entries = []
        for label in ("Current Password", "New Password", "Confirm New Password"):
            ttk.Label(panel, text=label).pack(anchor="w")
            row = ttk.Frame(panel)
            row.pack(fill="x", pady=(3, 10))
            field = ttk.Entry(row, show="*")
            field.pack(side="left", fill="x", expand=True)
            password_entries.append(field)
            toggle = ttk.Button(row, text="Show", width=8)
            toggle.pack(side="left", padx=(6, 0))
            def toggle_visibility(entry=field, button=toggle):
                visible = entry.cget("show") == "*"
                entry.configure(show="" if visible else "*")
                button.configure(text="Hide" if visible else "Show")
            toggle.configure(command=toggle_visibility)
        current, new, confirm = password_entries

        def save_password():
            credentials = os.path.join(os.path.dirname(os.path.abspath(__file__)), "login.txt")
            try:
                with open(credentials, "r", encoding="utf-8") as file:
                    saved = file.read().strip().split("|", 1)
                saved_password = saved[1] if len(saved) == 2 else "6767"
            except FileNotFoundError:
                saved_password = "6767"
            if not verify_password(current.get(), saved_password):
                messagebox.showerror("Password Error", "Current password is incorrect.", parent=dialog)
                return
            if len(new.get()) < 4:
                messagebox.showwarning("Password", "New password must contain at least 4 characters.", parent=dialog)
                return
            if new.get() != confirm.get():
                messagebox.showwarning("Password", "New passwords do not match.", parent=dialog)
                return
            with open(credentials, "w", encoding="utf-8") as file:
                file.write("admin|" + hash_password(new.get()))
            messagebox.showinfo("Password Changed", "Your new password has been saved.", parent=dialog)
            dialog.destroy()

        ttk.Button(panel, text="Save New Password", style="Primary.TButton",
                   command=save_password).pack(fill="x")
        center_window(dialog)

    def logout(self, settings_window=None):
        if not messagebox.askyesno("Log Out", "Are you sure you want to log out?", parent=settings_window or self.root):
            return
        if settings_window and settings_window.winfo_exists():
            settings_window.destroy()
        for widget in self.root.winfo_children():
            widget.destroy()
        LoginPage(self.root, lambda: SportsCentreApp(self.root))

    def exit_application(self):
        if messagebox.askyesno("Exit", "Are you sure you want to exit the application?", parent=self.root):
            self.root.destroy()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("App.TFrame", background="#F3F6FB")
        style.configure("Page.TFrame", background="#F3F6FB")
        style.configure("Card.TFrame", background="white", relief="solid", borderwidth=1)
        style.configure("CardTitle.TLabel", background="white", foreground="#62758A",
                        font=("Arial", 9, "bold"))
        style.configure("CardValue.TLabel", background="white", foreground="#173B67",
                        font=("Arial", 20, "bold"))
        style.configure("PageTitle.TLabel", background="#F3F6FB", foreground="#173B67",
                        font=("Arial", 17, "bold"))
        style.configure("Subtitle.TLabel", background="#F3F6FB", foreground="#64748B",
                        font=("Arial", 9))
        style.configure("Field.TLabel", font=("Arial", 9, "bold"), foreground="#334155")
        style.configure("TLabel", font=("Arial", 9))
        style.configure("TButton", font=("Arial", 9), padding=(9, 6))
        style.configure("Update.TButton", background="#2878B8", foreground="white",
                        font=("Arial", 9, "bold"), padding=(10, 7))
        style.map("Update.TButton", background=[("active", "#1E6096")])
        style.configure("Clear.TButton", background="#F4C95D", foreground="#3B2F12",
                        font=("Arial", 9, "bold"), padding=(10, 7))
        style.map("Clear.TButton", background=[("active", "#E6B93F")])
        style.configure("Menu.TButton", background="#2878B8", foreground="white",
                        font=("Arial", 10, "bold"), padding=(13, 8))
        style.map("Menu.TButton", background=[("active", "#1E6096")])
        style.configure("Export.TButton", background="#16856B", foreground="white",
                        font=("Arial", 9, "bold"), padding=(10, 8))
        style.map("Export.TButton", background=[("active", "#116A55")])
        style.configure("OpenModule.TButton", background="#1D5D9B", foreground="white",
                        font=("Arial", 12, "bold"), padding=(18, 10))
        style.configure("Login.TButton", background="#1D5D9B", foreground="white",
                        font=("Arial", 12, "bold"), padding=(14, 10))
        style.map("Login.TButton", background=[("active", "#174A7C")])
        style.map("OpenModule.TButton", background=[("active", "#174A7C")])
        style.configure("MenuHeading.TLabel", background="#F3F6FB", foreground="#173B67",
                        font=("Arial", 18, "bold"))
        style.configure("MenuSubtitle.TLabel", background="#F3F6FB", foreground="#64748B",
                        font=("Arial", 10))
        style.configure("MenuCardTitle.TLabel", background="white", foreground="#173B67",
                        font=("Arial", 16, "bold"))
        style.configure("MenuDescription.TLabel", background="white", foreground="#52657A",
                        font=("Arial", 11))
        style.configure("Primary.TButton", background="#1D5D9B", foreground="white",
                        font=("Arial", 9, "bold"))
        style.map("Primary.TButton", background=[("active", "#174A7C")])
        style.configure("Danger.TButton", background="#FCE8E8", foreground="#A52A2A")
        style.configure("TNotebook", background="#F3F6FB", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(15, 9), font=("Arial", 9, "bold"))
        style.configure("TLabelframe", background="#FFFFFF", bordercolor="#D7E0EA")
        style.configure("TLabelframe.Label", background="#FFFFFF",
                        foreground="#173B67", font=("Arial", 10, "bold"))
        style.configure("Treeview", rowheight=27, font=("Arial", 9),
                        background="white", fieldbackground="white")
        style.configure("Treeview.Heading", font=("Arial", 9, "bold"),
                        background="#E7EEF7", foreground="#173B67")
        style.map("Treeview", background=[("selected", "#CFE3F8")])

    def refresh_stats(self):
        for label, manager in self.stat_labels:
            label.config(text=str(len(manager.view_records())))


def start_application():
    """Create the root window and start the login-first application flow."""
    try:
        window = tk.Tk()
        LoginPage(window, lambda: SportsCentreApp(window))
        window.mainloop()
    except Exception as error:
        print("The program could not start:", error)

