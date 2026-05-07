import streamlit as st
import pandas as pd
from pathlib import Path
from datetime import date
from urllib.parse import quote

# -----------------------------
# PAGE SETUP
# -----------------------------

st.set_page_config(
    page_title="Kid Bank",
    page_icon="🏦",
    layout="wide"
)

st.title("Kid Bank Dashboard")

col1, col2 = st.columns([1, 4])

with col1:
    if st.button("🔄 Refresh Now"):
        st.rerun()

with col2:
    st.caption("Tap to reload the latest updates.")

# -----------------------------
# GOOGLE SHEET SETTINGS
# -----------------------------

MASTER_SHEET_ID = "1WPG6g84j2Yr6RLnFDR62aNs2jbIjdI8AmBIJtO3wyu0"

# Form IDs
DAILY_CHECKLIST_FORM_ID = "1eTgRk0v5CjScloHs1gpfer_M3p3La5tkoC9_7eIL_lc"
COMPLETED_JOB_FORM_ID = "1uAncZNLo9ImS-Bj90FO6ELCr_0vMzzZ7YswouQ6n2d4"
PROPOSED_JOB_FORM_ID = "1b9DXL_pvOA55hFjlDXqGp1VhPV9izMafFFIkf8BBb48"
SPEND_REQUEST_FORM_ID = "1IvB-gXPBVRQUq6zZuG86bn_Tl4qqF0ineiQmG7eNSEU"
SAVE_INVEST_TRANSFER_FORM_ID = "1sGXuDDCoNmWjH7olxuFI0Q6EMzd4nF0E5HiWWbu_-Qg"

# If the viewform links do not open correctly, replace these with your copied public form links.
DAILY_CHECKLIST_FORM_URL = f"https://docs.google.com/forms/d/{DAILY_CHECKLIST_FORM_ID}/viewform"
COMPLETED_JOB_FORM_URL = f"https://docs.google.com/forms/d/{COMPLETED_JOB_FORM_ID}/viewform"
PROPOSED_JOB_FORM_URL = f"https://docs.google.com/forms/d/{PROPOSED_JOB_FORM_ID}/viewform"
SPEND_REQUEST_FORM_URL = f"https://docs.google.com/forms/d/{SPEND_REQUEST_FORM_ID}/viewform"
SAVE_INVEST_TRANSFER_FORM_URL = f"https://docs.google.com/forms/d/{SAVE_INVEST_TRANSFER_FORM_ID}/viewform"

# -----------------------------
# STYLE / BANK LOOK
# -----------------------------

st.markdown("""
<style>
.bank-banner {
    background: linear-gradient(90deg, #1e3a5f, #2d5b8a);
    color: white;
    padding: 22px 26px;
    border-radius: 18px;
    margin-bottom: 22px;
    box-shadow: 0 4px 14px rgba(0,0,0,0.14);
}

.bank-banner h1 {
    margin: 0;
    font-size: 2.2rem;
    font-weight: 800;
}

.bank-banner p {
    margin: 8px 0 0 0;
    font-size: 1.05rem;
    opacity: 0.95;
}

.bucket-card {
    padding: 22px;
    border-radius: 18px;
    color: white;
    text-align: center;
    font-weight: 600;
    box-shadow: 0 4px 14px rgba(0,0,0,0.14);
    margin-bottom: 10px;
    min-height: 145px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.bucket-blue {
    background: linear-gradient(135deg, #1d4ed8, #2563eb);
}

.bucket-green {
    background: linear-gradient(135deg, #15803d, #22c55e);
}

.bucket-gold {
    background: linear-gradient(135deg, #b45309, #f59e0b);
}

.bucket-title {
    font-size: 1.05rem;
    margin-bottom: 10px;
    opacity: 0.95;
}

.bucket-value {
    font-size: 2.45rem;
    font-weight: 800;
}

.helper-box {
    background: #f8fafc;
    border: 1px solid #dbe4ee;
    border-radius: 14px;
    padding: 14px 16px;
    margin-bottom: 14px;
    color: #334155;
}

.parent-box {
    background: #f8fafc;
    border: 1px solid #dbe4ee;
    border-radius: 14px;
    padding: 16px;
    margin-bottom: 12px;
}

.job-card {
    background: #ffffff;
    border: 1px solid #dbe4ee;
    border-radius: 14px;
    padding: 14px 18px;
    margin-bottom: 10px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.05);
}

.job-title {
    font-size: 1.08rem;
    font-weight: 700;
    color: #1e293b;
}

.job-details {
    color: #64748b;
    margin-top: 4px;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# CONSTANTS
# -----------------------------

SAVE_RATE = 0.20
SPEND_RATE = 0.80

DATA_DIR = Path("data")

# -----------------------------
# HELPER FUNCTIONS
# -----------------------------

def normalize_header(header):
    return (
        str(header or "")
        .strip()
        .lower()
        .replace("\n", " ")
        .replace("/", " ")
        .replace("-", " ")
        .replace("?", "")
        .replace(":", "")
        .replace("$", "")
        .replace("(", "")
        .replace(")", "")
        .replace(".", "")
        .replace(",", "")
        .replace("  ", " ")
        .replace(" ", "_")
    )


def normalize_columns(df):
    if df.empty:
        return df

    df = df.copy()
    df.columns = [normalize_header(c) for c in df.columns]
    return df


def clean_money(value):
    try:
        if pd.isna(value) or str(value).strip() == "":
            return 0.0
        return float(str(value).replace("$", "").replace(",", "").strip())
    except Exception:
        return 0.0


def clean_hours(value):
    try:
        if pd.isna(value) or str(value).strip() == "":
            return 0.0
        return float(str(value).replace(",", "").strip())
    except Exception:
        return 0.0


def format_money(value):
    try:
        value = max(float(value or 0), 0)
    except Exception:
        value = 0.0
    return f"${value:,.2f}"


def clean_yes(value):
    return str(value or "").strip().lower() == "yes"


def clean_approved(value):
    return str(value or "").strip().lower() == "approved"


def safe_text(value):
    if pd.isna(value):
        return ""
    return str(value).strip()


def parse_date_series(series):
    return pd.to_datetime(series, errors="coerce").dt.date


def split_completed_chores(value):
    if pd.isna(value) or str(value).strip() == "":
        return []

    raw = str(value).replace(";", ",")
    return [x.strip() for x in raw.split(",") if x.strip()]


def extract_custom_job_code(value):
    """
    Example:
    C001 — Clean car cupholders — $2
    returns C001
    """
    text = safe_text(value)

    if not text or text.lower() == "no approved custom jobs yet":
        return ""

    if "—" in text:
        return text.split("—")[0].strip()

    if "-" in text:
        return text.split("-")[0].strip()

    return text.strip()


@st.cache_data(ttl=60)
def read_google_sheet_tab(sheet_name):
    """
    Reads a tab from the Google Sheet using Google Visualization CSV export.
    Sheet must be shared as Anyone with the link -> Viewer.
    """
    encoded_sheet = quote(sheet_name)
    url = f"https://docs.google.com/spreadsheets/d/{MASTER_SHEET_ID}/gviz/tq?tqx=out:csv&sheet={encoded_sheet}"

    try:
        df = pd.read_csv(url)
        df = normalize_columns(df)

        # Drop fully empty rows.
        df = df.dropna(how="all")

        return df

    except Exception as e:
        st.error(
            f"Could not read Google Sheet tab '{sheet_name}'. "
            f"Make sure the master sheet is shared as Anyone with the link -> Viewer. Error: {e}"
        )
        return pd.DataFrame()


def find_first_existing_col(df, possible_cols):
    for col in possible_cols:
        normalized = normalize_header(col)
        if normalized in df.columns:
            return normalized
    return None


def get_value(row, possible_cols, default=""):
    for col in possible_cols:
        normalized = normalize_header(col)
        if normalized in row.index:
            return row.get(normalized, default)
    return default


# -----------------------------
# LOAD DATA FROM GOOGLE SHEET
# -----------------------------

kids = read_google_sheet_tab("kids")
standard_chores = read_google_sheet_tab("standard_chores")
job_catalog = read_google_sheet_tab("job_catalog")
daily = read_google_sheet_tab("daily_checklist_responses")
completed_jobs = read_google_sheet_tab("completed_jobs")
proposed_jobs = read_google_sheet_tab("proposed_jobs")
withdrawals = read_google_sheet_tab("withdrawals")
save_transfers = read_google_sheet_tab("save_invest_transfers")

# -----------------------------
# CLEAN CONTROL TABS
# -----------------------------

if not kids.empty:
    if "active" in kids.columns:
        kids = kids[kids["active"].apply(clean_yes)]
    kids["kid_name"] = kids["kid_name"].astype(str).str.strip()

if not standard_chores.empty:
    if "active" in standard_chores.columns:
        standard_chores = standard_chores[standard_chores["active"].apply(clean_yes)]

    if "display_order" in standard_chores.columns:
        standard_chores["display_order"] = pd.to_numeric(
            standard_chores["display_order"],
            errors="coerce"
        ).fillna(999)
        standard_chores = standard_chores.sort_values("display_order")

    standard_chores["chore_name"] = standard_chores["chore_name"].astype(str).str.strip()

required_chores = standard_chores.copy()

if not standard_chores.empty and "required" in standard_chores.columns:
    required_chores = standard_chores[standard_chores["required"].apply(clean_yes)].copy()

if not job_catalog.empty:
    if "active" in job_catalog.columns:
        job_catalog = job_catalog[job_catalog["active"].apply(clean_yes)]

    job_catalog["job_name"] = job_catalog["job_name"].astype(str).str.strip()
    job_catalog["rate_type"] = job_catalog["rate_type"].astype(str).str.lower().str.strip()
    job_catalog["amount"] = job_catalog["amount"].apply(clean_money)

if not proposed_jobs.empty:
    proposed_jobs["job_code"] = proposed_jobs.get("job_code", "").astype(str).str.strip()
    proposed_jobs["proposed_job"] = proposed_jobs.get("proposed_job", "").astype(str).str.strip()
    proposed_jobs["rate_type"] = proposed_jobs.get("flat_or_hourly", proposed_jobs.get("rate_type", "")).astype(str).str.lower().str.strip()
    proposed_jobs["parent_amount"] = proposed_jobs.get("parent_amount", 0).apply(clean_money)
    proposed_jobs["status"] = proposed_jobs.get("status", "").astype(str).str.strip()

# -----------------------------
# CLEAN RESPONSE TABS
# -----------------------------

if not daily.empty:
    date_col = find_first_existing_col(daily, ["Date"])
    if date_col:
        daily["clean_date"] = parse_date_series(daily[date_col])
    else:
        daily["clean_date"] = pd.NaT

    name_col = find_first_existing_col(daily, ["Name", "Kid Name"])
    daily["clean_name"] = daily[name_col].astype(str).str.strip() if name_col else ""

    chores_col = find_first_existing_col(daily, [
        "Which standard chores did you complete today?",
        "Which standard chores did you complete toc",
        "Completed Chores"
    ])
    daily["clean_completed_chores"] = daily[chores_col] if chores_col else ""

if not completed_jobs.empty:
    date_col = find_first_existing_col(completed_jobs, ["Date Completed", "Date"])
    completed_jobs["clean_date"] = parse_date_series(completed_jobs[date_col]) if date_col else pd.NaT

    name_col = find_first_existing_col(completed_jobs, ["Name", "Kid Name"])
    completed_jobs["clean_name"] = completed_jobs[name_col].astype(str).str.strip() if name_col else ""

    job_type_col = find_first_existing_col(completed_jobs, ["Job Type"])
    completed_jobs["clean_job_type"] = completed_jobs[job_type_col].astype(str).str.strip() if job_type_col else ""

    standard_job_col = find_first_existing_col(completed_jobs, ["Standard Job completed", "Standard Job Completed"])
    completed_jobs["clean_standard_job"] = completed_jobs[standard_job_col].astype(str).str.strip() if standard_job_col else ""

    custom_job_col = find_first_existing_col(completed_jobs, ["Approved Custom Job Code"])
    completed_jobs["clean_custom_job"] = completed_jobs[custom_job_col].astype(str).str.strip() if custom_job_col else ""

    hours_col = find_first_existing_col(completed_jobs, ["Hours Worked"])
    completed_jobs["clean_hours"] = completed_jobs[hours_col].apply(clean_hours) if hours_col else 0.0

    approval_col = find_first_existing_col(completed_jobs, ["parent_approved", "Parent Approved"])
    completed_jobs["clean_parent_approved"] = completed_jobs[approval_col].astype(str).str.strip() if approval_col else ""

    notes_col = find_first_existing_col(completed_jobs, ["Notes"])
    completed_jobs["clean_notes"] = completed_jobs[notes_col].astype(str).str.strip() if notes_col else ""

if not withdrawals.empty:
    date_col = find_first_existing_col(withdrawals, ["Date"])
    withdrawals["clean_date"] = parse_date_series(withdrawals[date_col]) if date_col else pd.NaT

    name_col = find_first_existing_col(withdrawals, ["Name", "Kid Name"])
    withdrawals["clean_name"] = withdrawals[name_col].astype(str).str.strip() if name_col else ""

    item_col = find_first_existing_col(withdrawals, ["What do you want to buy?", "Item", "Item Purchased"])
    withdrawals["clean_item"] = withdrawals[item_col].astype(str).str.strip() if item_col else ""

    amount_col = find_first_existing_col(withdrawals, ["Amount"])
    withdrawals["clean_amount"] = withdrawals[amount_col].apply(clean_money) if amount_col else 0.0

    approval_col = find_first_existing_col(withdrawals, ["parent_approved", "Parent Approved"])
    withdrawals["clean_parent_approved"] = withdrawals[approval_col].astype(str).str.strip() if approval_col else ""

    notes_col = find_first_existing_col(withdrawals, ["Notes"])
    withdrawals["clean_notes"] = withdrawals[notes_col].astype(str).str.strip() if notes_col else ""

if not save_transfers.empty:
    date_col = find_first_existing_col(save_transfers, ["Date"])
    save_transfers["clean_date"] = parse_date_series(save_transfers[date_col]) if date_col else pd.NaT

    name_col = find_first_existing_col(save_transfers, ["Name", "Kid Name"])
    save_transfers["clean_name"] = save_transfers[name_col].astype(str).str.strip() if name_col else ""

    amount_col = find_first_existing_col(save_transfers, ["Amount Transferred", "Amount"])
    save_transfers["clean_amount"] = save_transfers[amount_col].apply(clean_money) if amount_col else 0.0

    destination_col = find_first_existing_col(save_transfers, ["Destination"])
    save_transfers["clean_destination"] = save_transfers[destination_col].astype(str).str.strip() if destination_col else ""

    notes_col = find_first_existing_col(save_transfers, ["Parent Notes", "Notes"])
    save_transfers["clean_notes"] = save_transfers[notes_col].astype(str).str.strip() if notes_col else ""

# -----------------------------
# PAY CALCULATION LOGIC
# -----------------------------

def lookup_standard_job(job_name):
    if job_catalog.empty or not job_name:
        return None

    matches = job_catalog[
        job_catalog["job_name"].astype(str).str.strip().str.lower()
        == str(job_name).strip().lower()
    ]

    if matches.empty:
        return None

    row = matches.iloc[0]

    return {
        "job_name": row.get("job_name", job_name),
        "rate_type": safe_text(row.get("rate_type", "")).lower(),
        "amount": clean_money(row.get("amount", 0)),
        "category": safe_text(row.get("category", ""))
    }


def lookup_custom_job(custom_job_value):
    if proposed_jobs.empty:
        return None

    code = extract_custom_job_code(custom_job_value)

    if not code:
        return None

    matches = proposed_jobs[
        proposed_jobs["job_code"].astype(str).str.strip().str.lower()
        == code.lower()
    ]

    if matches.empty:
        return None

    row = matches.iloc[0]

    return {
        "job_code": code,
        "job_name": safe_text(row.get("proposed_job", "")),
        "rate_type": safe_text(row.get("rate_type", "")).lower(),
        "amount": clean_money(row.get("parent_amount", 0)),
        "status": safe_text(row.get("status", ""))
    }


def calculate_job_amount(row):
    """
    If Standard Job:
        - flat: job_catalog.amount
        - hourly: hours_worked * job_catalog.amount

    If Custom Proposed Job:
        - flat: proposed_jobs.parent_amount
        - hourly: hours_worked * proposed_jobs.parent_amount
    """
    job_type = safe_text(row.get("clean_job_type", "")).lower()
    hours = clean_hours(row.get("clean_hours", 0))

    # Treat anything with "custom" in it as a custom job.
    if "custom" in job_type:
        custom_lookup = lookup_custom_job(row.get("clean_custom_job", ""))

        if not custom_lookup:
            return 0.0, "Custom job not found"

        rate_type = custom_lookup["rate_type"]
        amount = custom_lookup["amount"]

        if rate_type == "hourly":
            return hours * amount, f"{hours:g} hours × {format_money(amount)}/hour"

        return amount, "Flat custom job"

    # Default to standard job.
    standard_lookup = lookup_standard_job(row.get("clean_standard_job", ""))

    if not standard_lookup:
        return 0.0, "Standard job not found"

    rate_type = standard_lookup["rate_type"]
    amount = standard_lookup["amount"]

    if rate_type == "hourly":
        return hours * amount, f"{hours:g} hours × {format_money(amount)}/hour"

    return amount, "Flat standard job"


def add_calculated_job_amounts(df):
    if df.empty:
        return df

    df = df.copy()

    amounts = []
    calc_notes = []

    for _, row in df.iterrows():
        gross, note = calculate_job_amount(row)
        amounts.append(gross)
        calc_notes.append(note)

    df["calculated_gross_amount"] = amounts
    df["calculation"] = calc_notes

    return df


completed_jobs = add_calculated_job_amounts(completed_jobs)

# -----------------------------
# BANK RULES
# -----------------------------

def chores_complete_for_day(kid_name, check_date):
    if daily.empty or required_chores.empty:
        return False, [], []

    records = daily[
        (daily["clean_name"].astype(str).str.strip().str.lower() == str(kid_name).strip().lower())
        & (daily["clean_date"] == check_date)
    ]

    completed = set()

    for _, row in records.iterrows():
        for chore in split_completed_chores(row.get("clean_completed_chores", "")):
            completed.add(chore)

    required = list(required_chores["chore_name"])
    missing = [chore for chore in required if chore not in completed]

    return len(missing) == 0, sorted(list(completed)), missing


def job_bank_status(row):
    approval = safe_text(row.get("clean_parent_approved", "")).lower()

    if approval == "not approved":
        return "Not Approved"

    if approval == "needs fixing":
        return "Needs Fixing"

    if approval != "approved":
        return "Pending Parent Approval"

    chores_done, _, _ = chores_complete_for_day(
        row.get("clean_name", ""),
        row.get("clean_date", None)
    )

    if not chores_done:
        return "Blocked — Standard Chores Not Complete"

    if clean_money(row.get("calculated_gross_amount", 0)) <= 0:
        return "Blocked — Could Not Calculate Pay"

    return "Approved / Added to Bank"


def approved_earning_rows(kid_name):
    if completed_jobs.empty:
        return pd.DataFrame()

    subset = completed_jobs[
        completed_jobs["clean_name"].astype(str).str.strip().str.lower()
        == str(kid_name).strip().lower()
    ].copy()

    if subset.empty:
        return subset

    subset["bank_status"] = subset.apply(job_bank_status, axis=1)

    return subset[subset["bank_status"] == "Approved / Added to Bank"]


def all_job_rows_for_kid(kid_name):
    if completed_jobs.empty:
        return pd.DataFrame()

    subset = completed_jobs[
        completed_jobs["clean_name"].astype(str).str.strip().str.lower()
        == str(kid_name).strip().lower()
    ].copy()

    if subset.empty:
        return subset

    subset["bank_status"] = subset.apply(job_bank_status, axis=1)

    return subset


def approved_withdrawal_rows(kid_name):
    if withdrawals.empty:
        return pd.DataFrame()

    subset = withdrawals[
        withdrawals["clean_name"].astype(str).str.strip().str.lower()
        == str(kid_name).strip().lower()
    ].copy()

    if subset.empty:
        return subset

    return subset[subset["clean_parent_approved"].apply(clean_approved)]


def save_transfer_rows(kid_name):
    if save_transfers.empty:
        return pd.DataFrame()

    return save_transfers[
        save_transfers["clean_name"].astype(str).str.strip().str.lower()
        == str(kid_name).strip().lower()
    ].copy()


def calculate_balances(kid_name):
    approved_jobs = approved_earning_rows(kid_name)
    approved_withdrawals = approved_withdrawal_rows(kid_name)
    transfers = save_transfer_rows(kid_name)

    total_earned = (
        approved_jobs["calculated_gross_amount"].sum()
        if not approved_jobs.empty
        else 0.0
    )

    total_save_earned = total_earned * SAVE_RATE

    moved_to_custodial = (
        transfers["clean_amount"].sum()
        if not transfers.empty
        else 0.0
    )

    saved_visible = max(total_save_earned - moved_to_custodial, 0)

    total_spend_earned = total_earned * SPEND_RATE

    total_spent = (
        approved_withdrawals["clean_amount"].sum()
        if not approved_withdrawals.empty
        else 0.0
    )

    available_to_spend = max(total_spend_earned - total_spent, 0)

    return {
        "total_earned": total_earned,
        "total_save_earned": total_save_earned,
        "moved_to_custodial": moved_to_custodial,
        "saved_visible": saved_visible,
        "total_spend_earned": total_spend_earned,
        "total_spent": total_spent,
        "available_to_spend": available_to_spend,
    }

# -----------------------------
# APP HEADER / SIDEBAR
# -----------------------------

if kids.empty:
    st.error("No active kids found. Check your kids tab.")
    st.stop()

kid_names = list(kids["kid_name"])

selected_kid = st.sidebar.selectbox("Choose Kid", kid_names)
selected_date = st.sidebar.date_input("Checklist Date", value=date.today())

st.sidebar.markdown("---")
st.sidebar.markdown("### Quick Links")
st.sidebar.caption("Use these buttons to check off chores, submit finished jobs, suggest new jobs, or ask to spend money.")

st.sidebar.link_button("✅ Daily Checklist Form", DAILY_CHECKLIST_FORM_URL)
st.sidebar.link_button("💵 Submit Paid Job", COMPLETED_JOB_FORM_URL)
st.sidebar.link_button("💡 Propose a Job", PROPOSED_JOB_FORM_URL)
st.sidebar.link_button("🛒 Spend Request", SPEND_REQUEST_FORM_URL)

st.markdown(f"""
<div class="bank-banner">
    <h1>🏦 {selected_kid}'s Kid Bank</h1>
    <p>Welcome to your bank. Check your chores, earn money, save some, and see what you can spend.</p>
</div>
""", unsafe_allow_html=True)

# -----------------------------
# BANK BUCKETS
# -----------------------------

balances = calculate_balances(selected_kid)

st.subheader("🏦 My Bank")
st.markdown("""
<div class="helper-box">
This shows your money in three simple buckets: everything you earned, what is being saved, and what you can spend.
</div>
""", unsafe_allow_html=True)

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div class="bucket-card bucket-blue">
        <div class="bucket-title">Total Earned</div>
        <div class="bucket-value">{format_money(balances["total_earned"])}</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="bucket-card bucket-gold">
        <div class="bucket-title">Saved / Invested</div>
        <div class="bucket-value">{format_money(balances["saved_visible"])}</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div class="bucket-card bucket-green">
        <div class="bucket-title">Available to Spend</div>
        <div class="bucket-value">{format_money(balances["available_to_spend"])}</div>
    </div>
    """, unsafe_allow_html=True)

# -----------------------------
# PARENT SAVE/INVEST SECTION
# -----------------------------

with st.expander("👩‍💼 Parent Only: Transfer Saved Money to Custodial Account"):
    st.markdown("""
    <div class="parent-box">
    This section is only for parents. Use it to track when saved money is moved from Kid Bank into a real investment or custodial account.
    </div>
    """, unsafe_allow_html=True)

    st.link_button("➕ Record Save/Invest Transfer", SAVE_INVEST_TRANSFER_FORM_URL)

    parent_col1, parent_col2, parent_col3 = st.columns(3)

    parent_col1.metric(
        "Total Save/Invest Earned",
        format_money(balances["total_save_earned"])
    )

    parent_col2.metric(
        "Moved to Custodial Account",
        format_money(balances["moved_to_custodial"])
    )

    parent_col3.metric(
        "Still Waiting to Transfer",
        format_money(balances["saved_visible"])
    )

    kid_transfers = save_transfer_rows(selected_kid)

    if kid_transfers.empty:
        st.info("No save/invest transfers recorded for this kid yet.")
    else:
        display_transfers = kid_transfers.copy()
        display_transfers["Amount Moved"] = display_transfers["clean_amount"].apply(format_money)

        st.dataframe(
            display_transfers[[
                "clean_date",
                "Amount Moved",
                "clean_destination",
                "clean_notes"
            ]].rename(columns={
                "clean_date": "Date",
                "clean_destination": "Destination",
                "clean_notes": "Notes"
            }),
            use_container_width=True,
            hide_index=True
        )

st.markdown("---")

# -----------------------------
# STANDARD CHORES
# -----------------------------

st.subheader(f"✅ Standard Chores — {selected_kid}")
st.markdown("""
<div class="helper-box">
These are your everyday responsibilities. Paid jobs only count when these standard chores are complete for the day.
</div>
""", unsafe_allow_html=True)

chores_done, completed, missing = chores_complete_for_day(selected_kid, selected_date)

if chores_done:
    st.success("Standard chores complete. Paid jobs are unlocked for this date.")
else:
    st.warning("Paid jobs are locked until the standard chores are complete for this date.")

if not required_chores.empty:
    checklist_rows = []

    for _, row in required_chores.iterrows():
        chore = row["chore_name"]

        checklist_rows.append({
            "Chore": chore,
            "Status": "✅ Complete" if chore in completed else "❌ Missing"
        })

    st.dataframe(
        pd.DataFrame(checklist_rows),
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No active standard chores found.")

st.markdown("---")

# -----------------------------
# AVAILABLE PAID JOBS
# -----------------------------

st.subheader("💵 Available Paid Jobs")
st.markdown("""
<div class="helper-box">
These are extra jobs you can do to earn money. Inside jobs usually pay a set amount. Outside jobs may pay by the hour.
</div>
""", unsafe_allow_html=True)

if job_catalog.empty:
    st.info("No active paid jobs found.")
else:
    display_jobs = job_catalog.copy()

    display_jobs["Pay"] = display_jobs.apply(
        lambda r: f"{format_money(r['amount'])}/hour"
        if str(r["rate_type"]).lower() == "hourly"
        else format_money(r["amount"]),
        axis=1
    )

    inside_jobs = display_jobs[
        display_jobs["category"].astype(str).str.lower().str.strip() == "inside"
    ]

    outside_jobs = display_jobs[
        display_jobs["category"].astype(str).str.lower().str.strip() == "outside"
    ]

    def show_job_card(row):
        st.markdown(f"""
        <div class="job-card">
            <div class="job-title">{row["job_name"]}</div>
            <div class="job-details">
                {safe_text(row.get("category", ""))} · {safe_text(row.get("rate_type", "")).title()} · <strong>{row["Pay"]}</strong>
            </div>
        </div>
        """, unsafe_allow_html=True)

    col_inside, col_outside = st.columns(2)

    with col_inside:
        st.markdown("### 🏠 Inside Jobs")
        if inside_jobs.empty:
            st.info("No inside jobs listed.")
        else:
            for _, row in inside_jobs.iterrows():
                show_job_card(row)

    with col_outside:
        st.markdown("### 🌳 Outside Jobs")
        if outside_jobs.empty:
            st.info("No outside jobs listed.")
        else:
            for _, row in outside_jobs.iterrows():
                show_job_card(row)

    other_jobs = display_jobs[
        ~display_jobs["category"].astype(str).str.lower().str.strip().isin(["inside", "outside"])
    ]

    if not other_jobs.empty:
        st.markdown("### ⭐ Other Jobs")
        for _, row in other_jobs.iterrows():
            show_job_card(row)

st.markdown("---")

# -----------------------------
# PAID JOB SUBMISSIONS
# -----------------------------

st.subheader("📋 Paid Job Submissions")
st.markdown("""
<div class="helper-box">
This shows jobs that were submitted. A job only gets added to your bank after a parent approves it and your standard chores are complete for that day.
</div>
""", unsafe_allow_html=True)

kid_jobs = all_job_rows_for_kid(selected_kid)

if kid_jobs.empty:
    st.info("No paid job submissions for this kid yet.")
else:
    display = kid_jobs.copy()

    display["Amount"] = display["calculated_gross_amount"].apply(format_money)

    display["Job"] = display.apply(
        lambda r: r["clean_custom_job"] if "custom" in safe_text(r["clean_job_type"]).lower()
        else r["clean_standard_job"],
        axis=1
    )

    st.dataframe(
        display[[
            "clean_date",
            "Job",
            "clean_hours",
            "Amount",
            "calculation",
            "clean_parent_approved",
            "bank_status",
            "clean_notes"
        ]].rename(columns={
            "clean_date": "Date",
            "clean_hours": "Hours",
            "calculation": "Calculation",
            "clean_parent_approved": "Parent Approval",
            "bank_status": "Bank Status",
            "clean_notes": "Notes"
        }),
        use_container_width=True,
        hide_index=True
    )

st.markdown("---")

# -----------------------------
# SPENDING HISTORY
# -----------------------------

st.subheader("🛒 Spending History")
st.markdown("""
<div class="helper-box">
This shows money spent from Available to Spend. Spending money does not come out of Save/Invest.
</div>
""", unsafe_allow_html=True)

if withdrawals.empty:
    st.info("No spending recorded yet.")
else:
    kid_w = withdrawals[
        withdrawals["clean_name"].astype(str).str.strip().str.lower()
        == str(selected_kid).strip().lower()
    ].copy()

    if kid_w.empty:
        st.info("No spending recorded for this kid yet.")
    else:
        kid_w["Amount"] = kid_w["clean_amount"].apply(format_money)

        st.dataframe(
            kid_w[[
                "clean_date",
                "clean_item",
                "Amount",
                "clean_parent_approved",
                "clean_notes"
            ]].rename(columns={
                "clean_date": "Date",
                "clean_item": "Item Purchased",
                "clean_parent_approved": "Parent Approval",
                "clean_notes": "Notes"
            }),
            use_container_width=True,
            hide_index=True
        )

st.markdown("---")

# -----------------------------
# PROPOSED JOBS
# -----------------------------

st.subheader("💡 Proposed Jobs")
st.markdown("""
<div class="helper-box">
Have an idea for a job that is not on the regular list? Propose it here first. A parent decides if it is approved and how much it is worth before you do the work.
</div>
""", unsafe_allow_html=True)

if proposed_jobs.empty:
    st.info("No proposed jobs yet.")
else:
    name_col = find_first_existing_col(proposed_jobs, ["Name", "Kid Name"])
    proposed_jobs["clean_name"] = proposed_jobs[name_col].astype(str).str.strip() if name_col else ""

    kid_p = proposed_jobs[
        proposed_jobs["clean_name"].astype(str).str.strip().str.lower()
        == str(selected_kid).strip().lower()
    ].copy()

    if kid_p.empty:
        st.info("No proposed jobs for this kid yet.")
    else:
        date_col = find_first_existing_col(kid_p, ["Date"])
        kid_p["clean_date"] = parse_date_series(kid_p[date_col]) if date_col else pd.NaT

        kid_p["Kid Suggested Amount"] = kid_p.get("suggested_amount", 0).apply(format_money)
        kid_p["Parent Amount"] = kid_p.get("parent_amount", 0).apply(format_money)

        st.dataframe(
            kid_p[[
                "clean_date",
                "job_code",
                "proposed_job",
                "rate_type",
                "Kid Suggested Amount",
                "Parent Amount",
                "status",
            ]].rename(columns={
                "clean_date": "Date",
                "job_code": "Job Code",
                "proposed_job": "Proposed Job",
                "rate_type": "Flat or Hourly",
                "status": "Status",
            }),
            use_container_width=True,
            hide_index=True
        )

st.caption("Money only moves into the bank when Parent Approval = Approved and that date's standard chores are complete.")
