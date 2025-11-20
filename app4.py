# app.py
import streamlit as st
import pandas as pd
from io import BytesIO

st.set_page_config(page_title="Daily Tractor & Labour (Premium Dark Theme)", layout="wide")

# ---------------------------
# Dark theme CSS (cards + table)
# ---------------------------
PAGE_STYLE = """
<style>
/* background */
[data-testid="stAppViewContainer"] {
  background: linear-gradient(180deg, #0b1b2b 0%, #071226 100%);
  color: #E6EEF3;
}

/* main card */
.card {
  background: linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.01));
  border-radius: 12px;
  padding: 18px;
  box-shadow: 0 6px 18px rgba(3,8,23,0.6);
  margin-bottom: 18px;
}

/* titles */
.h1 {
  font-size: 28px;
  font-weight: 700;
  color: #ffffff;
}
.h2 {
  font-size: 20px;
  font-weight: 600;
  color: #BEE7FF;
}

/* label small */
.small-muted {
  color: #94a9bd;
  font-size: 13px;
}

/* large highlighted numbers */
.big-number {
  font-size: 28px;
  font-weight: 700;
  color: #A8F0C6;
}

/* table override for dark theme */
.stDataFrame table {
  background: transparent;
  color: #E6EEF3;
}
.stDataFrame th {
  background: rgba(255,255,255,0.03) !important;
  color: #D6F2FF !important;
}
.stDataFrame td {
  background: rgba(255,255,255,0.01) !important;
  color: #E6EEF3 !important;
}

/* buttons styling fallback */
div.stButton > button:first-child {
  background-color: #0e9bd4;
  color: white;
  border-radius: 8px;
  padding: 8px 14px;
  font-weight: 600;
}
</style>
"""
st.markdown("""
    <style>
    /* Make all selectbox and multiselect labels white */
    .stSelectbox label, .stMultiSelect label, .stNumberInput label {
        color: white !important;
        font-weight: 600 !important;
    }

    /* Make selected text inside dropdown white */
    .stSelectbox div[data-baseweb="select"] * {
        color: white !important;
    }

    .stMultiSelect div[data-baseweb="select"] * {
        color: white !important;
    }

    /* Make dropdown menu items white */
    .stSelectbox div[role="listbox"] * {
        color: white !important;
    }
    .stMultiSelect div[role="listbox"] * {
        color: white !important;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown(PAGE_STYLE, unsafe_allow_html=True)

# ---------------------------
# Initialize session state
# ---------------------------
if "customer_data" not in st.session_state:
    st.session_state.customer_data = []  # list of dicts

# ---------------------------
# Sidebar: Rates & actions
# ---------------------------
with st.sidebar:
    st.markdown("### ⚙ Editable Default Rates", unsafe_allow_html=True)
    full_load_rate = st.number_input("Full Load Charge (₹)", min_value=0, value=300, step=50)
    half_load_rate = st.number_input("Half Load Charge (₹)", min_value=0, value=150, step=50)
    steel_rate = st.number_input("Steel Bundle Rate (₹)", min_value=0, value=20, step=1)
    brick_rate = st.number_input("Bricks Rate (per 1000 pcs ₹)", min_value=0, value=300, step=10)
    st.markdown("---")
    if st.button("🔄 Reset All Data"):
        st.session_state.customer_data = []
        st.experimental_rerun()

# ---------------------------
# Top header card
# ---------------------------
st.markdown('<div class="card"><div style="display:flex;justify-content:space-between;align-items:center">'
            '<div><div class="h1">🚜 Daily Tractor Rent & Labour — Premium (Dark)</div>'
            '<div class="small-muted">Add customers, edit, delete, export and print — dark print view included</div></div>'
            '<div style="text-align:right"><div class="small-muted">Grand Total</div>'
            '<div id="grand" class="big-number">--</div></div>'
            '</div></div>', unsafe_allow_html=True)

# ---------------------------
# Helper functions
# ---------------------------
def calc_customer_total(items):
    """items is list of tuples (label, load_or_qty, amount_value)"""
    return sum([itm[2] for itm in items])

def make_download_excel(df: pd.DataFrame, filename="daily_summary.xlsx"):
    towrite = BytesIO()
    df.to_excel(towrite, index=False, sheet_name="Summary")
    towrite.seek(0)
    return towrite

# ---------------------------
# Input area: Add or Edit customer
# ---------------------------
st.markdown('<div class="card"><div class="h2">Add / Edit Customer</div></div>', unsafe_allow_html=True)

col1, col2 = st.columns([2, 1])
with col1:
    mode = st.radio("Mode", ["Add New", "Edit Existing"], horizontal=True)
    if mode == "Edit Existing":
        if st.session_state.customer_data:
            sno_list = [c["SNo"] for c in st.session_state.customer_data]
            edit_sno = st.selectbox("Select S.No to edit", sno_list, index=0)
            # find record
            record = next((c for c in st.session_state.customer_data if c["SNo"] == edit_sno), None)
            if record:
                name_val = st.text_input("Customer Name", value=record["Name"], key="edit_name")
                place_val = st.text_input("Place", value=record["Place"], key="edit_place")
            else:
                st.info("Selected record not found.")
        else:
            st.info("No saved customers yet to edit.")
            mode = "Add New"
    if mode == "Add New":
        name_val = st.text_input("Customer Name", key="add_name")
        place_val = st.text_input("Place", key="add_place")

with col2:
    st.markdown("<div class='small-muted'>Quick tips:</div>", unsafe_allow_html=True)
    st.markdown("<div class='small-muted'>✔ Selected items show only in summary.<br>✔ Labour auto-calculated from loads.<br>✔ Print using 'Print View' below.</div>", unsafe_allow_html=True)

# Materials selection area (always visible, but keyed per add/edit to avoid overwrite)
st.markdown('<div class="card"><div class="h2">Materials / Loads</div>', unsafe_allow_html=True)
mat_col1, mat_col2, mat_col3 = st.columns([1.2, 1, 1])

with mat_col1:
    msand_choice = st.selectbox("M-Sand", ["None", "Full Load", "Half Load"], index=0, key="msand")
    psand_choice = st.selectbox("P-Sand", ["None", "Full Load", "Half Load"], index=0, key="psand")
with mat_col2:
    j34_choice = st.selectbox("3/4 Jalli", ["None", "Full Load", "Half Load"], index=0, key="j34")
    j112_choice = st.selectbox("1 1/2 Jalli", ["None", "Full Load", "Half Load"], index=0, key="j112")
with mat_col3:
    steel_qty = st.number_input("Steel Bundles (qty)", min_value=0, step=1, key="steel_qty")
    bricks_qty = st.number_input("Bricks (×1000 pcs)", min_value=0, step=1, key="bricks_qty")

# Save or Update buttons
save_col1, save_col2 = st.columns([1, 1])
with save_col1:
    if st.button("💾 Save New Customer") and mode == "Add New":
        # build items list
        items = []
        def add_load_item(label, choice):
            if choice == "Full Load":
                items.append((label, "Full Load", full_load_rate))
            elif choice == "Half Load":
                items.append((label, "Half Load", half_load_rate))
        add_load_item("M-Sand", msand_choice)
        add_load_item("P-Sand", psand_choice)
        add_load_item("3/4 Jalli", j34_choice)
        add_load_item("1 1/2 Jalli", j112_choice)
        if steel_qty > 0:
            items.append(("Steel Bundle", f"{steel_qty} bundle(s)", steel_qty * steel_rate))
        if bricks_qty > 0:
            items.append(("Bricks (1000 pcs)", f"{bricks_qty} ×1000", bricks_qty * brick_rate))

        if not name_val:
            st.error("Please enter customer name.")
        else:
            sno_new = (max([c["SNo"] for c in st.session_state.customer_data]) + 1) if st.session_state.customer_data else 1
            rec = {"SNo": sno_new, "Name": name_val, "Place": place_val, "Items": items, "Total": calc_customer_total(items)}
            st.session_state.customer_data.append(rec)
            st.success(f"Saved customer #{sno_new}")

with save_col2:
    if st.button("✏ Update Selected") and mode == "Edit Existing" and st.session_state.customer_data:
        # update record
        rec = next((c for c in st.session_state.customer_data if c["SNo"] == edit_sno), None)
        if rec:
            items = []
            def add_load_item(label, choice):
                if choice == "Full Load":
                    items.append((label, "Full Load", full_load_rate))
                elif choice == "Half Load":
                    items.append((label, "Half Load", half_load_rate))
            add_load_item("M-Sand", msand_choice)
            add_load_item("P-Sand", psand_choice)
            add_load_item("3/4 Jalli", j34_choice)
            add_load_item("1 1/2 Jalli", j112_choice)
            if steel_qty > 0:
                items.append(("Steel Bundle", f"{steel_qty} bundle(s)", steel_qty * steel_rate))
            if bricks_qty > 0:
                items.append(("Bricks (1000 pcs)", f"{bricks_qty} ×1000", bricks_qty * brick_rate))

            rec["Name"] = name_val
            rec["Place"] = place_val
            rec["Items"] = items
            rec["Total"] = calc_customer_total(items)
            st.success(f"Updated customer #{edit_sno}")
        else:
            st.error("Record not found to update.")

# ---------------------------
# Summary Table card
# ---------------------------
st.markdown('<div class="card"><div class="h2">Final Daily Summary</div>', unsafe_allow_html=True)

if not st.session_state.customer_data:
    st.info("No customers saved yet. Use the Add form above.")
else:
    # build DataFrame rows
    rows = []
    for c in st.session_state.customer_data:
        if c["Items"]:
            for itm in c["Items"]:
                rows.append({
                    "S.No": c["SNo"],
                    "Customer Name": c["Name"],
                    "Place": c["Place"],
                    "Material": itm[0],
                    "Load / Qty": itm[1],
                    "Amount (₹)": itm[2]
                })
        else:
            rows.append({
                "S.No": c["SNo"],
                "Customer Name": c["Name"],
                "Place": c["Place"],
                "Material": "-",
                "Load / Qty": "-",
                "Amount (₹)": 0
            })

    df = pd.DataFrame(rows)
    # show dataframe
    st.dataframe(df, use_container_width=True)

    # per record totals (unique customers)
    totals_df = pd.DataFrame([{"S.No": c["SNo"], "Customer Name": c["Name"], "Place": c["Place"], "Total (₹)": c["Total"]} for c in st.session_state.customer_data])
    grand_total = totals_df["Total (₹)"].sum()
    # show totals nicely
    left, right = st.columns([2, 1])
    with left:
        st.table(totals_df.set_index("S.No"))
    with right:
        st.markdown("<div style='text-align:center;padding:8px'>"
                    f"<div class='small-muted'>Grand Total of Day</div>"
                    f"<div class='big-number'>₹{grand_total:.2f}</div>"
                    "</div>", unsafe_allow_html=True)

    # delete buttons per customer (row)
    st.markdown("### Manage Rows")
    manage_cols = st.columns([1,1,1,1,1])
    # Show delete for each SNo
    for c in st.session_state.customer_data:
        key_del = f"del_{c['SNo']}"
        if st.button(f"Delete SNo {c['SNo']}", key=key_del):
            st.session_state.customer_data = [x for x in st.session_state.customer_data if x["SNo"] != c["SNo"]]
            st.success(f"Deleted SNo {c['SNo']}")
            st.rerun()

    # ---------------------------
    # Export and split
    # ---------------------------
    st.markdown("---")
    export_col1, export_col2 = st.columns([1,1])
    with export_col1:
        parts = st.number_input("Split Grand Total by how many workers?", min_value=1, value=1, step=1)
        if parts > 1:
            per = grand_total / parts
            st.markdown(f"*Each worker receives:* ₹{per:.2f}")
        else:
            st.markdown("Enter number > 1 to split grand total.")

    with export_col2:
        # Excel download
        towrite = make_download_excel(df, filename="daily_summary.xlsx")
        st.download_button(label="⬇ Download Excel (Summary)", data=towrite, file_name="daily_summary.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

    # ---------------------------
    # Print-friendly view (dark theme)
    # ---------------------------
    st.markdown('<div class="card"><div class="h2">Print Friendly View (Dark Theme)</div>'
                '<div class="small-muted">Use your browser Print (Ctrl+P) to print this view.</div></div>', unsafe_allow_html=True)

    # Construct print layout
    pr_cols = st.columns(1)
    with pr_cols[0]:
        st.markdown("<div style='padding:12px;border-radius:8px;background:#041223;'>", unsafe_allow_html=True)
        st.markdown(f"<h2 style='color:#EAFBF0'>Grand Total : ₹{grand_total:.2f}</h2>", unsafe_allow_html=True)
        for c in st.session_state.customer_data:
            st.markdown(f"<div style='padding:8px;margin:6px;border-radius:6px;background:rgba(255,255,255,0.01)'>"
                        f"<strong style='color:#BEE7FF'>{c['SNo']}. {c['Name']} — {c['Place']}</strong><br>", unsafe_allow_html=True)
            if c["Items"]:
                for itm in c["Items"]:
                    st.markdown(f"<div style='padding-left:10px;color:#E6EEF3'>• {itm[0]} — <span style='color:#A8F0C6'>{itm[1]}</span></div>", unsafe_allow_html=True)
            st.markdown(f"<div style='padding-left:10px;margin-top:6px;color:#FFD59E'><em>Labour & Material Total: ₹{c['Total']:.2f}</em></div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

# -------------
# Footer small note
# -------------
st.markdown("<div style='padding:8px;text-align:center;color:#89AEB9'>Design: Dark Premium · Data stored locally in session (use Reset to clear)</div>", unsafe_allow_html=True)