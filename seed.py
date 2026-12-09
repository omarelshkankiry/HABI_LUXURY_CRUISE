from datetime import date, timedelta
from manager import CruiseManager


def add_demo_data(manager: CruiseManager):
    if manager.db.fetch_one("SELECT COUNT(*) AS n FROM bookings")["n"]:
        return False
    today = date.today()
    samples = [
        ("Mariam Hassan", "01012345678", "P100001", 102, today + timedelta(days=12), 3, 0, "Window seat preferred", "Confirmed"),
        ("Omar Ali", "01098765432", "P100002", 110, today + timedelta(days=20), 2, 1, "Birthday arrangement", "Pending"),
        ("Laila Ahmed", "01122334455", "P100003", 118, today + timedelta(days=35), 2, 0, "", "Confirmed"),
        ("Youssef Samir", "01234567890", "P100004", 125, today + timedelta(days=48), 2, 2, "Extra towels", "Confirmed"),
        ("Nour Khaled", "01055556666", "P100005", 106, today + timedelta(days=60), 1, 0, "Late arrival", "Cancelled"),
    ]
    for name, phone, passport, cabin, checkin, nights, children, notes, status in samples:
        checkout = checkin + timedelta(days=nights)
        # Demo rows are inserted directly so the sample data is deterministic and quick to load.
        cabin_obj = manager.get_cabin(cabin)
        total = cabin_obj.get_total(nights)
        manager.db.execute("""INSERT INTO bookings
            (guest_name, phone, passport_no, cabin_no, check_in, check_out, adults, children, special_requests, status, total_price)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (name, phone, passport, cabin, checkin.isoformat(), checkout.isoformat(), 2 if children else 1,
             children, notes, status, total))
    expenses = [
        ("Maintenance", 12500, today - timedelta(days=4), "Routine engine and cabin maintenance"),
        ("Staff Salaries", 42000, today - timedelta(days=3), "Monthly staff payroll"),
        ("Food & Beverages", 18500, today - timedelta(days=2), "Restaurant supplies"),
        ("Other Expenses", 3500, today - timedelta(days=1), "Guest welcome supplies"),
    ]
    for category, amount, expense_date, notes in expenses:
        manager.add_expense(category, amount, expense_date.isoformat(), notes)
    return True
