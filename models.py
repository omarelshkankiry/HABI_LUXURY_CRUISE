from dataclasses import dataclass


@dataclass
class Cabin:
    cabin_no: int
    cabin_type: str
    price_per_night: float
    ocean_view: bool
    max_guests: int
    facilities: str

    def get_total(self, nights: int) -> float:
        total = self.price_per_night * nights
        # Keep the original project rule: VIP has a one-time 1,000 EGP surcharge.
        if self.cabin_type == "VIP":
            total += 1000
        return total


@dataclass
class Booking:
    booking_id: int
    guest_name: str
    phone: str
    passport_no: str
    cabin_no: int
    check_in: str
    check_out: str
    adults: int
    children: int
    special_requests: str
    status: str
    total_price: float
    created_at: str


@dataclass
class Expense:
    expense_id: int
    category: str
    amount: float
    expense_date: str
    notes: str
