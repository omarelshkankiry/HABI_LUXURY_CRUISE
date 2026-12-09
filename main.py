from datetime import date, timedelta
from pathlib import Path
import base64
import html
import streamlit as st

st.set_page_config(page_title="Hapi | Luxury Cruise", layout="wide")

st.markdown("""
    <style>
    #MainMenu {visibility: hidden;}
    header {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
    """, unsafe_allow_html=True)


import streamlit as st

from manager import CruiseManager, CABIN_PRICES, CABIN_CAPACITY, STATUSES, EXPENSE_CATEGORIES
from seed import add_demo_data

BASE_DIR = Path(__file__).parent
IMAGE_DIR = BASE_DIR / "images"
DB_PATH = BASE_DIR / "data" / "cruise.db"

st.set_page_config(page_title="ℌ𝔞𝔭𝔦 | Luxury Cruise", page_icon="⚓", layout="wide", initial_sidebar_state="collapsed")

NAVY = "#102A43"
NAVY_2 = "#243F5A"
PALE = "#EAF0F6"


def image_path(name):
    path = IMAGE_DIR / name
    return str(path) if path.exists() else None


def image_or_url(name, fallback_url):
    path = image_path(name)
    return path if path else fallback_url


def image_data_uri(name, fallback_url):
    path = IMAGE_DIR / name
    if path.exists():
        suffix = path.suffix.lower()
        mime = "image/png" if suffix == ".png" else ("image/webp" if suffix == ".webp" else "image/jpeg")
        encoded = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{encoded}"
    return fallback_url


def money(value):
    return f"EGP {float(value):,.0f}"


def apply_style():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap');
    :root { --navy:#102A43; --navy2:#243F5A; --pale:#EAF0F6; }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
    .stApp { background:#F5F8FC; color:#102A43; }
    .block-container { padding-top:1.15rem; padding-bottom:3rem; max-width:1440px; }
    h1,h2,h3 { color:#102A43; }
    .brand { font-family:'Playfair Display',serif; font-size:2.1rem; letter-spacing:.08em; font-weight:700; color:#102A43; }
    .subbrand { color:#6C8298; letter-spacing:.22em; font-size:.67rem; text-transform:uppercase; margin-top:-7px; }
    div[data-testid="stRadio"] > label { display:none; }
    div[role="radiogroup"] { gap:.4rem; }
    div[role="radiogroup"] label { background:white; border:1px solid #DCE5EF; border-radius:999px; padding:.48rem 1rem; color:#243F5A; }
    div[role="radiogroup"] label:has(input:checked) { background:#102A43; color:white; border-color:#102A43; }
    div[role="radiogroup"] label p { font-weight:600; }
    .hero { position:relative; min-height:370px; border-radius:24px; overflow:hidden; background-size:cover; background-position:center; display:flex; align-items:center; padding:48px; box-shadow:0 18px 45px rgba(16,42,67,.16); margin:1rem 0 1.5rem; }
    .hero:before { content:''; position:absolute; inset:0; background:linear-gradient(90deg,rgba(8,27,45,.86),rgba(8,27,45,.52) 48%,rgba(8,27,45,.08)); }
    .hero-content { position:relative; z-index:1; max-width:610px; color:white; }
    .hero-kicker { text-transform:uppercase; letter-spacing:.22em; font-size:.72rem; font-weight:700; color:#D8E6F2; }
    .hero-title { font-family:'Playfair Display',serif; font-size:clamp(2.5rem,5vw,4.5rem); line-height:1.05; margin:.65rem 0; color:white; }
    .hero-copy { font-size:1rem; line-height:1.7; color:#E5EEF6; max-width:490px; }
    .section-kicker { color:#7A91A7; text-transform:uppercase; letter-spacing:.18em; font-size:.7rem; font-weight:800; }
    .section-title { font-family:'Playfair Display',serif; font-size:2rem; color:#102A43; margin:.1rem 0 .9rem; }
    .metric { background:white; border:1px solid #E2EAF2; border-radius:18px; padding:18px 20px; box-shadow:0 6px 18px rgba(16,42,67,.045); min-height:112px; }
    .metric-label { color:#71869A; font-size:.78rem; font-weight:700; text-transform:uppercase; letter-spacing:.08em; }
    .metric-value { color:#102A43; font-size:1.8rem; font-weight:800; margin-top:8px; }
    .cabin-card { background:white; border:1px solid #E3EAF1; border-radius:18px; overflow:hidden; box-shadow:0 8px 24px rgba(16,42,67,.06); height:100%; }
    .cabin-card img { width:100%; height:190px; object-fit:cover; display:block; }
    .cabin-body { padding:17px; }
    .cabin-type { font-family:'Playfair Display',serif; font-size:1.3rem; font-weight:700; color:#102A43; }
    .cabin-price { font-size:1.1rem; color:#102A43; font-weight:800; margin:.45rem 0; }
    .cabin-meta { color:#6D8296; font-size:.82rem; line-height:1.6; }
    .soft-panel { background:white; border:1px solid #E2EAF2; border-radius:18px; padding:20px; }
    .status-pill { display:inline-block; border-radius:999px; padding:4px 10px; font-size:.72rem; font-weight:800; background:#EAF0F6; color:#243F5A; }
    .footer { color:#8A9BAD; text-align:center; padding:2rem 0 .5rem; font-size:.78rem; }
    .stButton > button, .stDownloadButton > button { background:#102A43; color:white; border:1px solid #102A43; border-radius:10px; font-weight:700; padding:.55rem 1rem; }
    .stButton > button:hover, .stDownloadButton > button:hover { background:#243F5A; color:white; border-color:#243F5A; }
    .stTextInput input, .stNumberInput input, .stDateInput input, .stSelectbox div[data-baseweb="select"] { border-radius:10px; }
    [data-testid="stMetric"] { background:white; border:1px solid #E2EAF2; padding:15px; border-radius:14px; }
    @media(max-width:700px){ .hero{padding:25px;min-height:330px}.hero-title{font-size:2.5rem}.block-container{padding-left:1rem;padding-right:1rem} }
    </style>
    """, unsafe_allow_html=True)


def metric_card(label, value):
    st.markdown(f'<div class="metric"><div class="metric-label">{html.escape(label)}</div><div class="metric-value">{html.escape(str(value))}</div></div>', unsafe_allow_html=True)


def section_heading(kicker, title, description=None):
    st.markdown(f'<div class="section-kicker">{html.escape(kicker)}</div><div class="section-title">{html.escape(title)}</div>', unsafe_allow_html=True)
    if description:
        st.caption(description)


def cabin_image_name(cabin_type):
    return {"Standard":"standard_cabin.jpg", "VIP":"vip_cabin.jpg", "Deluxe":"deluxe_cabin.jpg", "Suite":"suite_cabin.jpg"}.get(cabin_type, "standard_cabin.jpg")


def render_cabin_card(cabin):
    fallback = {
        "Standard":"https://static.wixstatic.com/media/c11265_98719a44494a45ee8a88b0cbd69f0865~mv2.jpeg/v1/fill/w_1450%2Ch_967%2Cq_90/c11265_98719a44494a45ee8a88b0cbd69f0865~mv2.jpeg",
        "VIP":"https://www.cruisemapper.com/images/cabins/pictures/2235C-6098-72c3f4f.jpg",
        "Deluxe":"https://explorajourneys.com/content/dam/explora/dm/explora-iii/EXIII_05.jpg.transform/1920x1300/img.jpg",
        "Suite":"https://www.cruiseandtravel.co.uk/_gatsby/file/bbd2b8052ae334552c88062a1a028794/RYMIA-Concierge-Suite-835-Bdrm.jpg",
    }
    src = image_or_url(cabin_image_name(cabin.cabin_type), fallback[cabin.cabin_type])
    vip_note = " + EGP 1,000 one-time surcharge" if cabin.cabin_type == "VIP" else ""
    st.markdown(f'''<div class="cabin-card"><img src="{src}"/><div class="cabin-body"><div class="cabin-type">{html.escape(cabin.cabin_type)} Cabin</div><div class="cabin-price">{money(cabin.price_per_night)} <span style="font-size:.75rem;font-weight:500;color:#71869A">/ night</span></div><div class="cabin-meta">Cabin {cabin.cabin_no} · Up to {cabin.max_guests} guests<br/>Ocean view · Private balcony<br/>{html.escape(vip_note)}</div></div></div>''', unsafe_allow_html=True)


def receipt_html(booking):
    nights = (date.fromisoformat(booking["check_out"]) - date.fromisoformat(booking["check_in"])).days
    return f'''<!doctype html><html><head><meta charset="utf-8"><title>Hapi Booking #{booking['booking_id']}</title><style>body{{font-family:Arial,sans-serif;background:#f3f6fa;padding:35px;color:#102a43}}.receipt{{max-width:720px;margin:auto;background:white;padding:38px;border-radius:18px}}h1{{letter-spacing:5px}}.muted{{color:#70849a}}.line{{border-top:1px solid #dce5ef;margin:20px 0}}.total{{font-size:25px;font-weight:bold}}</style></head><body><div class="receipt"><h1>ℌ𝔞𝔭𝔦</h1><p class="muted">LUXURY CRUISE · BOOKING CONFIRMATION</p><div class="line"></div><h2>Booking #{booking['booking_id']}</h2><p><b>Status:</b> {html.escape(booking['status'])}</p><p><b>Guest:</b> {html.escape(booking['guest_name'])}</p><p><b>Phone:</b> {html.escape(booking['phone'])}</p><p><b>Passport:</b> {html.escape(booking['passport_no'])}</p><p><b>Cabin:</b> {booking['cabin_no']} · {html.escape(booking['cabin_type'])}</p><p><b>Stay:</b> {booking['check_in']} to {booking['check_out']} ({nights} nights)</p><p><b>Guests:</b> {booking['adults']} adults · {booking['children']} children</p><p><b>Special requests:</b> {html.escape(booking['special_requests'] or 'None')}</p><div class="line"></div><p class="total">Total: {money(booking['total_price'])}</p><p class="muted">Thank you for choosing ℌ𝔞𝔭𝔦.</p><button onclick="window.print()">Print receipt</button></div></body></html>'''


@st.cache_resource
def get_manager():
    return CruiseManager()

manager = get_manager()
add_demo_data(manager)
apply_style()

# Header / top navigation
head_left, head_right = st.columns([1.2, 3.8], vertical_alignment="center")
with head_left:
    st.markdown('<div class="brand">ℌ𝔞𝔭𝔦</div><div class="subbrand">Luxury Cruise Experience</div>', unsafe_allow_html=True)
with head_right:
    pages = ["Home", "Cabins", "New Booking", "Bookings", "Confirmation", "Finance", "Profile"]
    if "page" not in st.session_state:
        st.session_state.page = "Home"
    selected_page = st.radio("Navigation", pages, horizontal=True, label_visibility="collapsed", index=pages.index(st.session_state.page))
    st.session_state.page = selected_page
st.markdown("<hr style='border:none;border-top:1px solid #DFE7EF;margin:.8rem 0 1.2rem'>", unsafe_allow_html=True)

page = st.session_state.page

if page == "Home":
    hero_src = image_data_uri("hero_cruise.webp", "https://www.cruise-stay.com/storage/696961/conversions/luxury-cruise-booking-usa-elevate-your-sea-journeys-with-premium-experiences-og.webp")
    st.markdown(f'''<div class="hero" style="background-image:url('{hero_src}')"><div class="hero-content"><div class="hero-kicker">A new perspective on the sea</div><div class="hero-title">Discover the art<br/>of ocean living.</div><div class="hero-copy">A refined cruise experience shaped around comfort, exceptional service and unforgettable sea views.</div></div></div>''', unsafe_allow_html=True)
    stats = manager.dashboard_stats()
    st.markdown('<div class="section-kicker">At a glance</div><div class="section-title">Your cruise overview</div>', unsafe_allow_html=True)
    cols = st.columns(4)
    for col, label, value in zip(cols, ["Total Bookings", "Available Cabins", "Total Revenue", "Confirmed Bookings"], [stats["bookings"], stats["available"], money(stats["revenue"]), stats["confirmed"]]):
        with col: metric_card(label, value)
    st.write("")
    left, right = st.columns([1.35, 1])
    with left:
        section_heading("The experience", "Designed for your escape", "Explore thoughtfully designed cabins and premium onboard spaces.")
        st.image(image_or_url("pool_deck.jpg", "https://le-de.cdn-website.com/3befc0046fe84a21a2aed512bcd53a09/dms3rep/multi/opt/Pool%2BDeck%2Bon%2BSeabourn%2BEncore-1920w.jpg"), use_container_width=True)
    with right:
        section_heading("On board", "A little more than a stay")
        for service, desc in [("Swimming Pool", "Relax beside open-water views."), ("Restaurant", "Enjoy carefully prepared dining."), ("Gym & Spa", "Make time for wellbeing."), ("Room Service", "Comfort delivered to your cabin.")]:
            st.markdown(f"**{service}**  \n<span style='color:#74899D'>{desc}</span>", unsafe_allow_html=True)
            st.write("")
    if st.button("Explore available cabins", type="primary"):
        st.session_state.page = "Cabins"
        st.rerun()

elif page == "Cabins":
    section_heading("Stay in style", "Explore our cabins", "Each cabin includes an ocean view, private balcony and a carefully selected set of comforts.")
    cabins = manager.get_cabins()
    section_heading("Plan your stay", "Check cabin availability", "Choose your dates to see cabins that are free for the entire stay.")
    av1, av2 = st.columns(2)
    with av1: cabin_check_in = st.date_input("Availability check-in", value=date.today() + timedelta(days=14), min_value=date.today(), key="cabins_checkin")
    with av2: cabin_check_out = st.date_input("Availability check-out", value=date.today() + timedelta(days=17), min_value=date.today() + timedelta(days=1), key="cabins_checkout")
    if cabin_check_out > cabin_check_in:
        free_cabins = manager.available_cabins(cabin_check_in.isoformat(), cabin_check_out.isoformat())
        st.success(f"{len(free_cabins)} of 30 cabins are available for these dates.")
        st.caption("Available cabin numbers: " + (", ".join(str(c.cabin_no) for c in free_cabins) if free_cabins else "None"))
    else:
        st.warning("Check-out must be after check-in.")
    st.markdown("<hr style='border:none;border-top:1px solid #DFE7EF;margin:1.5rem 0'>", unsafe_allow_html=True)
    cabins = manager.get_cabins()
    types = ["Standard", "VIP", "Deluxe", "Suite"]
    for row_start in range(0, len(types), 2):
        cols = st.columns(2)
        for col, cabin_type in zip(cols, types[row_start:row_start+2]):
            cabin = next(c for c in cabins if c.cabin_type == cabin_type)
            with col:
                render_cabin_card(cabin)
                st.caption(f"Includes: {cabin.facilities}")
    st.markdown("<hr style='border:none;border-top:1px solid #DFE7EF;margin:2rem 0'>", unsafe_allow_html=True)
    section_heading("Life on board", "The ship amenities")
    amenity_cols = st.columns(3)
    amenities = [("Swimming Pool", "pool_deck.jpg", "Open-air pool and sun deck."), ("Ocean Dining", "restaurant.jpg", "Relaxed dining with sea views."), ("Suite Living", "suite_cabin.jpg", "Spacious interiors and quiet comfort.")]
    for col, (title, filename, description) in zip(amenity_cols, amenities):
        with col:
            st.image(image_or_url(filename, "https://runway-media-production.global.ssl.fastly.net/us/originals/2021/08/20210809_Silver-Seas-Silver-Moon_MLieberman-23.jpg"), use_container_width=True)
            st.markdown(f"**{title}**")
            st.caption(description)

elif page == "New Booking":
    section_heading("Reservations", "Create a new booking", "Choose travel dates first. Only cabins available for the full stay will be displayed.")
    d1, d2 = st.columns(2)
    with d1: check_in = st.date_input("Check-in", value=date.today() + timedelta(days=7), min_value=date.today(), key="new_checkin")
    with d2: check_out = st.date_input("Check-out", value=date.today() + timedelta(days=10), min_value=date.today() + timedelta(days=1), key="new_checkout")
    nights = (check_out - check_in).days
    if nights <= 0:
        st.error("Check-out must be after check-in.")
        available = []
    else:
        available = manager.available_cabins(check_in.isoformat(), check_out.isoformat())
    if not available:
        st.warning("No cabins are available for these dates. Please choose another date range.")
    else:
        st.caption(f"{len(available)} cabins available · {nights} night(s)")
        with st.form("booking_form"):
            guest_name = st.text_input("Full Name")
            c1, c2 = st.columns(2)
            with c1: phone = st.text_input("Phone Number")
            with c2: passport = st.text_input("Passport Number")
            cabin_options = {f"{c.cabin_no} · {c.cabin_type} · {money(c.price_per_night)}/night": c for c in available}
            selected_label = st.selectbox("Available Cabin", list(cabin_options.keys()))
            selected_cabin = cabin_options[selected_label]
            c3, c4 = st.columns(2)
            with c3: adults = st.number_input("Adults", min_value=1, max_value=selected_cabin.max_guests, value=1, step=1)
            with c4: children = st.number_input("Children", min_value=0, max_value=selected_cabin.max_guests, value=0, step=1)
            special_requests = st.text_area("Special Requests", placeholder="Any preferences or requests...")
            status = st.selectbox("Booking Status", ["Pending", "Confirmed"], index=0)
            total = selected_cabin.get_total(nights)
            st.markdown(f"**Estimated total: {money(total)}**  ·  {nights} night(s)" + (" · Includes EGP 1,000 VIP surcharge" if selected_cabin.cabin_type == "VIP" else ""))
            submitted = st.form_submit_button("Create Booking", use_container_width=True)
        if submitted:
            if not guest_name.strip() or not phone.strip() or not passport.strip():
                st.error("Please complete the guest name, phone number and passport number.")
            elif adults + children > selected_cabin.max_guests:
                st.error(f"This cabin allows up to {selected_cabin.max_guests} guests.")
            else:
                try:
                    booking_id = manager.create_booking({"guest_name":guest_name, "phone":phone, "passport_no":passport,
                        "cabin_no":selected_cabin.cabin_no, "check_in":check_in.isoformat(), "check_out":check_out.isoformat(),
                        "adults":adults, "children":children, "special_requests":special_requests, "status":status})
                    st.session_state.last_booking_id = booking_id
                    st.success(f"Booking #{booking_id} created successfully.")
                    st.session_state.page = "Confirmation"
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))

elif page == "Bookings":
    section_heading("Reservation desk", "Manage bookings", "Search, filter, update and print booking confirmations.")
    search_col, filter_col = st.columns([2, 1])
    with search_col: search = st.text_input("Search by booking ID, guest, phone or cabin number", placeholder="e.g. Omar, 1002, 010...")
    with filter_col: status_filter = st.selectbox("Status", ["All"] + STATUSES)
    bookings = manager.get_bookings(search, status_filter)
    if not bookings:
        st.info("No bookings match your search.")
    else:
        for row in bookings:
            with st.container(border=True):
                top1, top2, top3 = st.columns([2, 1, 1])
                with top1:
                    st.markdown(f"**#{row['booking_id']} · {row['guest_name']}**")
                    st.caption(f"Cabin {row['cabin_no']} · {row['cabin_type']} · {row['check_in']} → {row['check_out']}")
                with top2:
                    st.markdown(f"**{money(row['total_price'])}**")
                    st.caption(f"{row['adults']} adults · {row['children']} children")
                with top3:
                    st.markdown(f"<span class='status-pill'>{html.escape(row['status'])}</span>", unsafe_allow_html=True)
                with st.expander(f"Manage booking #{row['booking_id']}"):
                    current = manager.get_booking(row["booking_id"])
                    with st.form(f"edit_{row['booking_id']}"):
                        e1, e2 = st.columns(2)
                        with e1:
                            edit_name = st.text_input("Full Name", value=current["guest_name"], key=f"name_{row['booking_id']}")
                            edit_phone = st.text_input("Phone Number", value=current["phone"], key=f"phone_{row['booking_id']}")
                            edit_passport = st.text_input("Passport Number", value=current["passport_no"], key=f"passport_{row['booking_id']}")
                            edit_cabin_no = st.selectbox("Cabin", [c.cabin_no for c in manager.get_cabins()], index=[c.cabin_no for c in manager.get_cabins()].index(current["cabin_no"]), key=f"cabin_{row['booking_id']}")
                        with e2:
                            edit_in = st.date_input("Check-in", value=date.fromisoformat(current["check_in"]), key=f"in_{row['booking_id']}")
                            edit_out = st.date_input("Check-out", value=date.fromisoformat(current["check_out"]), key=f"out_{row['booking_id']}")
                            edit_adults = st.number_input("Adults", min_value=1, max_value=8, value=int(current["adults"]), key=f"adults_{row['booking_id']}")
                            edit_children = st.number_input("Children", min_value=0, max_value=8, value=int(current["children"]), key=f"children_{row['booking_id']}")
                        edit_requests = st.text_area("Special Requests", value=current["special_requests"] or "", key=f"requests_{row['booking_id']}")
                        save_edit = st.form_submit_button("Save Changes")
                    if save_edit:
                        try:
                            manager.update_booking(row["booking_id"], {"guest_name":edit_name,"phone":edit_phone,"passport_no":edit_passport,
                                "cabin_no":edit_cabin_no,"check_in":edit_in.isoformat(),"check_out":edit_out.isoformat(),
                                "adults":edit_adults,"children":edit_children,"special_requests":edit_requests})
                            st.success("Booking updated.")
                            st.rerun()
                        except ValueError as error:
                            st.error(str(error))
                    s1, s2, s3 = st.columns([1, 1, 1])
                    with s1:
                        new_status = st.selectbox("Update status", STATUSES, index=STATUSES.index(current["status"]), key=f"status_{row['booking_id']}")
                        if st.button("Save Status", key=f"save_status_{row['booking_id']}"):
                            manager.update_status(row["booking_id"], new_status)
                            st.success("Status updated.")
                            st.rerun()
                    with s2:
                        latest = manager.get_booking(row["booking_id"])
                        receipt = receipt_html(latest)
                        st.download_button("Download receipt", receipt, file_name=f"hapi_booking_{row['booking_id']}.html", mime="text/html", key=f"receipt_{row['booking_id']}")
                    with s3:
                        if st.button("Delete booking", key=f"delete_{row['booking_id']}"):
                            st.session_state.confirm_delete = row["booking_id"]
                    if st.session_state.get("confirm_delete") == row["booking_id"]:
                        st.warning(f"Delete booking #{row['booking_id']} permanently?")
                        yes, no = st.columns(2)
                        with yes:
                            if st.button("Confirm delete", key=f"yes_{row['booking_id']}"):
                                manager.delete_booking(row["booking_id"])
                                st.session_state.confirm_delete = None
                                st.success("Booking deleted.")
                                st.rerun()
                        with no:
                            if st.button("Keep booking", key=f"no_{row['booking_id']}"):
                                st.session_state.confirm_delete = None
                                st.rerun()

elif page == "Confirmation":
    section_heading("Reservation complete", "Booking confirmation", "Review the latest booking and download its printable confirmation.")
    booking_id = st.session_state.get("last_booking_id")
    if booking_id:
        confirmed_booking = manager.get_booking(booking_id)
    else:
        confirmed_booking = None
    if confirmed_booking:
        st.success(f"Booking #{confirmed_booking['booking_id']} has been saved successfully.")
        a, b, c = st.columns(3)
        with a: metric_card("Booking ID", f"#{confirmed_booking['booking_id']}")
        with b: metric_card("Cabin", f"{confirmed_booking['cabin_no']} · {confirmed_booking['cabin_type']}")
        with c: metric_card("Total Price", money(confirmed_booking['total_price']))
        st.write("")
        st.markdown(f"**Guest:** {confirmed_booking['guest_name']}  \n**Stay:** {confirmed_booking['check_in']} → {confirmed_booking['check_out']}  \n**Guests:** {confirmed_booking['adults']} adults · {confirmed_booking['children']} children  \n**Status:** {confirmed_booking['status']}")
        st.download_button("Download printable booking confirmation", receipt_html(confirmed_booking), file_name=f"hapi_booking_{booking_id}.html", mime="text/html")
        if st.button("View all bookings"):
            st.session_state.page = "Bookings"
            st.rerun()
    else:
        st.info("No recent booking confirmation is available yet. Create a booking to see its confirmation here.")
        if st.button("Create a booking"):
            st.session_state.page = "New Booking"
            st.rerun()

elif page == "Finance":
    section_heading("Finance office", "Revenue & expenses", "Revenue includes confirmed bookings only. Net result = confirmed revenue − recorded expenses.")
    revenue, expenses_total, net = manager.finance_totals()
    k1, k2, k3 = st.columns(3)
    with k1: metric_card("Confirmed Revenue", money(revenue))
    with k2: metric_card("Total Expenses", money(expenses_total))
    with k3: metric_card("Net Profit / Loss", money(net))
    st.write("")
    left, right = st.columns([1.2, 1])
    with left:
        section_heading("Income", "Monthly revenue")
        monthly = manager.monthly_revenue()
        if monthly:
            import pandas as pd
            chart_data = pd.DataFrame({"Month": list(monthly.keys()), "Revenue (EGP)": list(monthly.values())}).set_index("Month")
            st.line_chart(chart_data, use_container_width=True)
        else:
            st.info("Confirmed bookings will appear here.")
        section_heading("Cabin performance", "Revenue by cabin type")
        by_type = manager.revenue_by_type()
        st.bar_chart({r["cabin_type"]: r["revenue"] for r in by_type})
    with right:
        section_heading("Record costs", "Add an expense")
        with st.form("expense_form"):
            category = st.selectbox("Expense Category", EXPENSE_CATEGORIES)
            amount = st.number_input("Amount (EGP)", min_value=1.0, value=1000.0, step=100.0)
            expense_date = st.date_input("Expense Date", value=date.today())
            notes = st.text_area("Notes", placeholder="Short description...")
            add_expense = st.form_submit_button("Add Expense", use_container_width=True)
        if add_expense:
            manager.add_expense(category, amount, expense_date.isoformat(), notes)
            st.success("Expense recorded.")
            st.rerun()
    st.markdown("<hr style='border:none;border-top:1px solid #DFE7EF;margin:1.5rem 0'>", unsafe_allow_html=True)
    section_heading("Expense register", "Recent expenses")
    expenses = manager.get_expenses()
    if expenses:
        import pandas as pd
        st.dataframe(pd.DataFrame([dict(r) for r in expenses]), use_container_width=True, hide_index=True)
        with st.expander("Remove an expense"):
            selected_expense = st.selectbox("Expense ID", [r["expense_id"] for r in expenses])
            if st.button("Delete selected expense"):
                manager.delete_expense(selected_expense)
                st.success("Expense deleted.")
                st.rerun()
    else:
        st.info("No expenses have been recorded yet.")
    st.write("")
    report_rows = manager.get_bookings(status="Confirmed")
    report_rows_html = "".join(f"<tr><td>#{r['booking_id']}</td><td>{html.escape(r['guest_name'])}</td><td>{r['cabin_no']}</td><td>{r['check_in']} – {r['check_out']}</td><td>{money(r['total_price'])}</td></tr>" for r in report_rows)
    financial_report = f"""<!doctype html><html><head><meta charset='utf-8'><title>Hapi Financial Report</title><style>body{{font-family:Arial;background:#f3f6fa;color:#102a43;padding:30px}}main{{background:white;max-width:950px;margin:auto;padding:35px;border-radius:16px}}h1{{letter-spacing:4px}}table{{width:100%;border-collapse:collapse;margin-top:25px}}td,th{{padding:12px;border-bottom:1px solid #dce5ef;text-align:left}}th{{background:#eaf0f6}}.totals{{font-size:18px;line-height:1.9}}button{{background:#102a43;color:white;padding:10px 18px;border:0;border-radius:8px}}</style></head><body><main><h1>ℌ𝔞𝔭𝔦</h1><p>FINANCIAL REPORT · {date.today().isoformat()}</p><div class='totals'><b>Confirmed revenue:</b> {money(revenue)}<br><b>Total expenses:</b> {money(expenses_total)}<br><b>Net profit / loss:</b> {money(net)}</div><h2>Confirmed bookings</h2><table><tr><th>Booking</th><th>Guest</th><th>Cabin</th><th>Stay</th><th>Total</th></tr>{report_rows_html}</table><p><button onclick='window.print()'>Print report</button></p></main></body></html>"""
    st.download_button("Download printable financial report", financial_report, file_name="hapi_financial_report.html", mime="text/html")

elif page == "Profile":
    section_heading("Workspace", "Staff profile", "This project opens directly without a login screen, as requested.")
    left, right = st.columns([1, 1.3])
    with left:
        st.markdown('<div class="soft-panel"><div class="brand">ℌ𝔞𝔭𝔦</div><p style="color:#71869A">Luxury Cruise Management</p><h3>Staff workspace</h3><p>Local management dashboard</p></div>', unsafe_allow_html=True)
    with right:
        role = st.selectbox("Current staff profile", ["Admin", "Receptionist"])
        st.info(f"Active profile label: {role}. Authentication is disabled; this selector is for demonstration only and does not enforce permissions.")
        st.markdown("**System details**")
        st.write("- Database: SQLite")
        st.write("- Total cabins: 30")
        st.write("- Currency: EGP")
        st.write("- Booking statuses: Pending, Confirmed, Cancelled")
        st.write("- Revenue calculation: Confirmed bookings only")

st.markdown('<div class="footer">ℌ𝔞𝔭𝔦 · LUXURY CRUISE MANAGEMENT SYSTEM · NAVY / WHITE EDITION</div>', unsafe_allow_html=True)
