# ℌ𝔞𝔭𝔦 — Luxury Cruise Management System

A Streamlit + SQLite cruise hotel management project built with medium-level Python OOP.

## Features

- Navy blue and white responsive interface with a top navigation bar.
- Homepage hero, dashboard metrics and cruise amenities.
- 30 cabins across Standard, VIP, Deluxe and Suite categories.
- Date-based cabin availability (overlapping non-cancelled bookings block a cabin).
- Booking creation with automatic booking IDs, guest details, guest counts and special requests.
- Search by booking ID, guest name, phone number or cabin number.
- Booking editing, status changes, confirmation before deletion and downloadable printable HTML receipts.
- Finance page with confirmed-booking revenue, monthly line chart, revenue by cabin type, expenses and net profit/loss.
- Printable text financial report.
- SQLite database stored locally at `data/cruise.db`.
- Demo bookings and expense entries on first launch.

## Cabin pricing

| Cabin type | Per night | Capacity | Additional rule |
|---|---:|---:|---|
| Standard | EGP 2,500 | 2 | — |
| VIP | EGP 4,500 | 2 | EGP 1,000 one-time surcharge per booking |
| Deluxe | EGP 6,500 | 3 | — |
| Suite | EGP 9,000 | 4 | — |

The Standard and VIP prices follow the original sample code. Deluxe and Suite prices are starter demo values and can be changed in `manager.py` (`CABIN_PRICES`). Cabin capacity values can be changed in `manager.py` (`CABIN_CAPACITY`).

## Run the project

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. (Optional but recommended) Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   Windows:

   ```bash
   .venv\\Scripts\\activate
   ```

   macOS / Linux:

   ```bash
   source .venv/bin/activate
   ```

4. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

5. Download the photo assets into `images/`:

   ```bash
   python download_images.py
   ```

   The app also has online image fallbacks if a source blocks downloading. The photo URLs and source credits are listed in `IMAGE_SOURCES.md`.

6. Start the app:

   ```bash
   streamlit run main.py
   ```

The SQLite database and demo data are created automatically on the first launch.

## Project structure

```text
Hapi_Luxury_Cruise/
├── main.py               # Streamlit interface and pages
├── manager.py            # CruiseManager business logic
├── models.py             # Cabin, Booking and Expense classes
├── database.py           # SQLite connection and tables
├── seed.py               # Demo data
├── download_images.py    # Downloads photo assets into images/
├── requirements.txt
├── IMAGE_SOURCES.md
├── images/               # Downloaded photos are stored here
└── data/                 # SQLite database is created here
```

## Notes

- This version intentionally has no login screen, matching the selected requirement. The Admin / Receptionist selector on Profile is a display-only demo and does not provide access control.
- Password hashing is not implemented because authentication was switched off. If login is added later, password hashing should be implemented before storing user accounts.
- Cancelled bookings do not block cabin availability and are excluded from revenue.
- Pending bookings do block cabin availability to avoid double booking.
- VIP pricing keeps the original code's rule: `nights * 4,500 + 1,000`.
- The app is a local educational/demo system, not a live payment or production booking platform.
