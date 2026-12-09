from datetime import date
from database import Database
from models import Cabin


CABIN_PRICES = {"Standard": 2500, "VIP": 4500, "Deluxe": 6500, "Suite": 9000}
CABIN_CAPACITY = {"Standard": 2, "VIP": 2, "Deluxe": 3, "Suite": 4}
FACILITIES = "Private Balcony, Ocean View, King Size Bed, Private Bathroom, Mini Bar, Living Area"
STATUSES = ["Pending", "Confirmed", "Cancelled"]
EXPENSE_CATEGORIES = ["Maintenance", "Staff Salaries", "Food & Beverages", "Other Expenses"]


class CruiseManager:
    def __init__(self, database=None):
        self.db = database or Database()
        self.seed_cabins()

    def seed_cabins(self):
        existing = self.db.fetch_one("SELECT COUNT(*) AS total FROM cabins")
        if existing["total"]:
            return
        cabin_no = 101
        distribution = [("Standard", 8), ("VIP", 8), ("Deluxe", 7), ("Suite", 7)]
        for cabin_type, count in distribution:
            for _ in range(count):
                self.db.execute(
                    "INSERT INTO cabins (cabin_no, cabin_type, price_per_night, ocean_view, max_guests, facilities) VALUES (?, ?, ?, 1, ?, ?)",
                    (cabin_no, cabin_type, CABIN_PRICES[cabin_type], CABIN_CAPACITY[cabin_type], FACILITIES),
                )
                cabin_no += 1

    @staticmethod
    def nights_between(check_in, check_out):
        return (date.fromisoformat(str(check_out)) - date.fromisoformat(str(check_in))).days

    def get_cabins(self):
        rows = self.db.fetch_all("SELECT * FROM cabins ORDER BY cabin_no")
        return [Cabin(r["cabin_no"], r["cabin_type"], r["price_per_night"], bool(r["ocean_view"]), r["max_guests"], r["facilities"]) for r in rows]

    def get_cabin(self, cabin_no):
        r = self.db.fetch_one("SELECT * FROM cabins WHERE cabin_no = ?", (int(cabin_no),))
        if not r:
            return None
        return Cabin(r["cabin_no"], r["cabin_type"], r["price_per_night"], bool(r["ocean_view"]), r["max_guests"], r["facilities"])

    def available_cabins(self, check_in, check_out, exclude_booking_id=None):
        params = [str(check_out), str(check_in)]
        sql = """SELECT c.* FROM cabins c WHERE NOT EXISTS (
            SELECT 1 FROM bookings b
            WHERE b.cabin_no = c.cabin_no
              AND b.status != 'Cancelled'
              AND date(b.check_in) < date(?)
              AND date(b.check_out) > date(?)
        """
        if exclude_booking_id is not None:
            sql += " AND b.booking_id != ?"
            params.append(int(exclude_booking_id))
        sql += ") ORDER BY c.cabin_no"
        rows = self.db.fetch_all(sql, tuple(params))
        return [Cabin(r["cabin_no"], r["cabin_type"], r["price_per_night"], bool(r["ocean_view"]), r["max_guests"], r["facilities"]) for r in rows]

    def create_booking(self, data):
        nights = self.nights_between(data["check_in"], data["check_out"])
        if nights <= 0:
            raise ValueError("Check-out must be after check-in.")
        if date.fromisoformat(data["check_in"]) < date.today():
            raise ValueError("Check-in date cannot be in the past.")
        cabin = self.get_cabin(data["cabin_no"])
        if not cabin:
            raise ValueError("Selected cabin does not exist.")
        if int(data["adults"]) + int(data["children"]) > cabin.max_guests:
            raise ValueError(f"This cabin allows up to {cabin.max_guests} guests.")
        available = {c.cabin_no for c in self.available_cabins(data["check_in"], data["check_out"])}
        if cabin.cabin_no not in available:
            raise ValueError("This cabin is already booked for the selected dates.")
        total = cabin.get_total(nights)
        return self.db.execute("""INSERT INTO bookings
            (guest_name, phone, passport_no, cabin_no, check_in, check_out, adults, children, special_requests, status, total_price)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (data["guest_name"].strip(), data["phone"].strip(), data["passport_no"].strip(), cabin.cabin_no,
             data["check_in"], data["check_out"], int(data["adults"]), int(data["children"]),
             data.get("special_requests", "").strip(), data.get("status", "Pending"), total))

    def get_bookings(self, search="", status="All"):
        sql = """SELECT b.*, c.cabin_type FROM bookings b JOIN cabins c ON c.cabin_no=b.cabin_no WHERE 1=1"""
        params = []
        if status != "All":
            sql += " AND b.status = ?"
            params.append(status)
        if search.strip():
            term = f"%{search.strip()}%"
            sql += " AND (CAST(b.booking_id AS TEXT) LIKE ? OR b.guest_name LIKE ? OR b.phone LIKE ? OR CAST(b.cabin_no AS TEXT) LIKE ?)"
            params.extend([term, term, term, term])
        sql += " ORDER BY b.booking_id DESC"
        return self.db.fetch_all(sql, tuple(params))

    def get_booking(self, booking_id):
        return self.db.fetch_one("""SELECT b.*, c.cabin_type, c.max_guests FROM bookings b
            JOIN cabins c ON c.cabin_no=b.cabin_no WHERE b.booking_id=?""", (int(booking_id),))

    def update_booking(self, booking_id, data):
        booking = self.get_booking(booking_id)
        if not booking:
            raise ValueError("Booking was not found.")
        nights = self.nights_between(data["check_in"], data["check_out"])
        if nights <= 0:
            raise ValueError("Check-out must be after check-in.")
        cabin = self.get_cabin(data["cabin_no"])
        if not cabin:
            raise ValueError("Selected cabin does not exist.")
        if int(data["adults"]) + int(data["children"]) > cabin.max_guests:
            raise ValueError(f"This cabin allows up to {cabin.max_guests} guests.")
        available = {c.cabin_no for c in self.available_cabins(data["check_in"], data["check_out"], booking_id)}
        if cabin.cabin_no not in available:
            raise ValueError("This cabin is already booked for the selected dates.")
        total = cabin.get_total(nights)
        self.db.execute("""UPDATE bookings SET guest_name=?, phone=?, passport_no=?, cabin_no=?, check_in=?, check_out=?,
            adults=?, children=?, special_requests=?, total_price=? WHERE booking_id=?""",
            (data["guest_name"].strip(), data["phone"].strip(), data["passport_no"].strip(), cabin.cabin_no,
             data["check_in"], data["check_out"], int(data["adults"]), int(data["children"]),
             data.get("special_requests", "").strip(), total, int(booking_id)))

    def update_status(self, booking_id, status):
        if status not in STATUSES:
            raise ValueError("Invalid booking status.")
        self.db.execute("UPDATE bookings SET status=? WHERE booking_id=?", (status, int(booking_id)))

    def delete_booking(self, booking_id):
        self.db.execute("DELETE FROM bookings WHERE booking_id=?", (int(booking_id),))

    def add_expense(self, category, amount, expense_date, notes=""):
        if category not in EXPENSE_CATEGORIES or float(amount) <= 0:
            raise ValueError("Choose a valid category and an amount greater than zero.")
        return self.db.execute("INSERT INTO expenses (category, amount, expense_date, notes) VALUES (?, ?, ?, ?)",
                               (category, float(amount), str(expense_date), notes.strip()))

    def get_expenses(self):
        return self.db.fetch_all("SELECT * FROM expenses ORDER BY expense_date DESC, expense_id DESC")

    def delete_expense(self, expense_id):
        self.db.execute("DELETE FROM expenses WHERE expense_id=?", (int(expense_id),))

    def dashboard_stats(self):
        total = self.db.fetch_one("SELECT COUNT(*) AS n FROM bookings")["n"]
        confirmed = self.db.fetch_one("SELECT COUNT(*) AS n FROM bookings WHERE status='Confirmed'")["n"]
        revenue = self.db.fetch_one("SELECT COALESCE(SUM(total_price),0) AS n FROM bookings WHERE status='Confirmed'")["n"]
        return {"bookings": total, "confirmed": confirmed, "revenue": revenue, "available": 30 - self.db.fetch_one("SELECT COUNT(DISTINCT cabin_no) AS n FROM bookings WHERE status!='Cancelled' AND date(check_in)<=date('now') AND date(check_out)>date('now')")["n"]}

    def monthly_revenue(self):
        rows = self.db.fetch_all("""SELECT strftime('%Y-%m', check_in) AS month, SUM(total_price) AS revenue
            FROM bookings WHERE status='Confirmed' GROUP BY month ORDER BY month""")
        return {r["month"]: r["revenue"] for r in rows}

    def revenue_by_type(self):
        return self.db.fetch_all("""SELECT c.cabin_type, COALESCE(SUM(b.total_price),0) AS revenue
            FROM cabins c LEFT JOIN bookings b ON b.cabin_no=c.cabin_no AND b.status='Confirmed'
            GROUP BY c.cabin_type ORDER BY c.cabin_type""")

    def finance_totals(self):
        revenue = self.db.fetch_one("SELECT COALESCE(SUM(total_price),0) AS n FROM bookings WHERE status='Confirmed'")["n"]
        expenses = self.db.fetch_one("SELECT COALESCE(SUM(amount),0) AS n FROM expenses")["n"]
        return float(revenue), float(expenses), float(revenue - expenses)
