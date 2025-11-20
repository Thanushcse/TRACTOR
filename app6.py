import streamlit as st
import pandas as pd
from datetime import datetime
from io import BytesIO

# ---------------------------
# Page config
# ---------------------------
st.set_page_config(page_title="Daily Tractor & Labour Billing", layout="wide")

# ---------------------------
# CSS: White page, light grey boxes for print, simple cards
# ---------------------------
st.markdown(
    """
    <style>
    /* Page background & default text */
    body, .stApp {
        background-color: #ffffff;
        color: #000000;
    }

    /* Simple white card with border (customer box style X) */
    .customer-card {
        background: #ffffff;
        border: 1px solid #d0d7df;
        border-radius: 8px;
        padding: 14px;
        margin-bottom: 12px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
    }

    /* Light grey print container (for print page only visuals) */
    .print-box {
        background: #f6f7f9;
        padding: 12px;
        border-radius: 6px;
        border: 1px solid #e3e6ea;
        margin-bottom: 12px;
    }

    /* Grand total (red) and section totals (green) */
    .grand-total { color: #CC0000; font-size:24px; font-weight:800; margin-top:8px; }
    .section-total { color: #008000; font-size:18px; font-weight:700; }

    /* Table styling */
    table.summary { width:100%; border-collapse:collapse; margin-top:8px; }
    table.summary th, table.summary td { border:1px solid #e6eef8; padding:8px; text-align:left; vertical-align:top; }
    table.summary th { background:#f0f7ff; color:#0b3d91; font-weight:700; }

    /* Print settings for A4 */
    @media print {
      @page { size: A4; margin: 12mm; }
      body { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
      .no-print { display: none !important; }
    }

    /* Responsive tweaks */
    @media (max-width:600px) {
        .customer-card { padding:10px; }
        .grand-total { font-size:20px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------
# Session storage
# ---------------------------
if "customer_data" not in st.session_state:
    st.session_state.customer_data = []

# ---------------------------
# Sidebar: editable rates
# ---------------------------
st.sidebar.header("Editable Default Rates")
full_load_rate = st.sidebar.number_input("Full Load Charge (₹)", value=300, min_value=0)
half_load_rate = st.sidebar.number_input("Half Load Charge (₹)", value=150, min_value=0)
steel_rate = st.sidebar.number_input("Steel Bundle Rate (₹)", value=20, min_value=0)
brick_rate = st.sidebar.number_input("Bricks Rate (per 1000 pcs ₹)", value=300, min_value=0)
cement_rate = st.sidebar.number_input("Cement Pack Rate (₹)", value=10, min_value=0)

# ---------------------------
# Helper: today's date in "20 Nov 2025"
# ---------------------------
today_str = datetime.now().strftime("%d %b %Y")

# ---------------------------
# Title + date
# ---------------------------
st.markdown(f"## 🧾 Daily Tractor & Labour Billing   ·   Date: **{today_str}**")
st.markdown("Light, printable layout with simple customer cards. Save customers one-by-one. Use Reset to clear.")

# ---------------------------
# Material types
# ---------------------------
materials_options = [
    "M-Sand",
    "P-Sand",
    "3/4 Jalli",
    "1 1/2 Jalli",
    "Steel Bundle",
    "Bricks (1000)",
    "Cement Pack",
]

# ---------------------------
# Customer entry (1..10) — simple white card
# ---------------------------
for sno in range(1, 11):
    with st.expander(f"Customer {sno}", expanded=False):
        st.markdown('<div class="customer-card">', unsafe_allow_html=True)

        name = st.text_input(f"Customer {sno} Name", key=f"name_{sno}")
        place = st.text_input(f"Customer {sno} Place", key=f"place_{sno}")

        selected_items = st.multiselect(f"Select Materials (Customer {sno})", materials_options, key=f"items_{sno}")

        cust_items = []
        cust_total = 0.0

        for item in selected_items:

            # Loads (Full/Half)
            if item in ["M-Sand", "P-Sand", "3/4 Jalli", "1 1/2 Jalli"]:
                load_type = st.radio(f"{item} Load", ["Full Load", "Half Load"], horizontal=True, key=f"{item}_{sno}")
                amount = full_load_rate if load_type == "Full Load" else half_load_rate
                cust_items.append({"desc": f"{item} ({load_type})", "amount": amount})
                cust_total += amount

            # Steel bundles (qty * rate)
            elif item == "Steel Bundle":
                qty = st.number_input(f"Steel Bundles (qty) for Customer {sno}", min_value=1, value=1, key=f"steel_{sno}")
                amount = qty * steel_rate
                cust_items.append({"desc": f"{qty} × Steel Bundle", "amount": amount})
                cust_total += amount

            # Bricks (qty * rate)
            elif item == "Bricks (1000)":
                qty = st.number_input(f"Bricks ×1000 (qty) for Customer {sno}", min_value=1, value=1, key=f"bricks_{sno}")
                amount = qty * brick_rate
                cust_items.append({"desc": f"{qty} × 1000 Bricks", "amount": amount})
                cust_total += amount

            # Cement bags
            elif item == "Cement Pack":
                qty = st.number_input(f"Cement Packs (qty) for Customer {sno}", min_value=1, value=1, key=f"cement_{sno}")
                amount = qty * cement_rate
                cust_items.append({"desc": f"{qty} × Cement Pack", "amount": amount})
                cust_total += amount

        st.markdown(f"**Customer Total:** ₹ {cust_total:.2f}")

        # Save button
        if st.button(f"Save Customer {sno}", key=f"save_{sno}"):
            # Build stored items as desc + amount
            stored_items = [{"desc": it["desc"], "amount": it["amount"]} for it in cust_items]
            st.session_state.customer_data.append({
                "SNo": sno,
                "Name": name.strip(),
                "Place": place.strip(),
                "Items": stored_items,
                "Total": round(cust_total, 2),
                "Date": today_str
            })
            st.success(f"Saved Customer {sno}")

        st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------
# Reset all
# ---------------------------
if st.button("🔄 Reset All Data"):
    st.session_state.customer_data = []
    st.success("All data cleared!")

# ---------------------------
# Final combined summary (one row per customer materials multiline)
# ---------------------------
st.markdown("---")
st.markdown("## 📄 Final Daily Summary")

if st.session_state.customer_data:
    # Build summary rows with multiline materials
    summary_rows = []
    grand_total = 0.0
    for rec in st.session_state.customer_data:
        materials_lines = "\n".join([f"- {it['desc']} : ₹ {it['amount']:.2f}" for it in rec["Items"]]) if rec["Items"] else "-"
        summary_rows.append({
            "S.No": rec["SNo"],
            "Customer Name": rec["Name"],
            "Place": rec["Place"],
            "Materials": materials_lines,
            "Total (₹)": rec["Total"]
        })
        grand_total += rec["Total"]

    summary_df = pd.DataFrame(summary_rows).sort_values("S.No")

    # Render HTML table so Materials multiline shows as line breaks
    def render_table_html(df: pd.DataFrame) -> str:
        html = "<table class='summary'>"
        # header
        html += "<thead><tr>"
        for col in df.columns:
            html += f"<th>{col}</th>"
        html += "</tr></thead><tbody>"
        # rows
        for _, row in df.iterrows():
            html += "<tr>"
            html += f"<td>{row['S.No']}</td>"
            html += f"<td>{row['Customer Name']}</td>"
            html += f"<td>{row['Place']}</td>"
            # replace newline with <br>
            materials_html = str(row["Materials"]).replace("\n", "<br>")
            html += f"<td>{materials_html}</td>"
            html += f"<td>₹ {row['Total (₹)']:.2f}</td>"
            html += "</tr>"
        html += "</tbody></table>"
        return html

    st.markdown(render_table_html(summary_df), unsafe_allow_html=True)

    # Grand & split totals
    st.markdown(f"<div class='grand-total'>Grand Total : ₹ {grand_total:.2f}</div>", unsafe_allow_html=True)

    parts = st.number_input("Split Grand Total by how many workers?", min_value=1, value=1, step=1)
    if parts > 1:
        per = grand_total / parts
        st.markdown(f"<div class='section-total'>Each part : ₹ {per:.2f}</div>", unsafe_allow_html=True)

    # CSV download (safe, no openpyxl)
    csv_bytes = summary_df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download Summary CSV", data=csv_bytes, file_name="daily_summary.csv", mime="text/csv")

    # ---------------------------
    # Print-friendly page (A4, light grey boxes)
    # ---------------------------
    st.markdown("---")
    st.markdown("### 🖨️ Print-Friendly Summary (A4) — open below and use browser Print (Ctrl+P)")

    if st.button("Open Print-Friendly Summary"):
        # Construct printable HTML (white background with light-grey boxes)
        printable_html = f"""
        <!doctype html>
        <html>
        <head>
        <meta charset="utf-8"/>
        <title>Print - Daily Summary</title>
        <style>
            body {{ font-family: Arial, sans-serif; color:#000; background:#fff; margin:20px; }}
            .header {{ margin-bottom:8px; }}
            .meta {{ color:#333; margin-bottom:12px; }}
            .box {{ background:#f6f7f9; border:1px solid #e3e6ea; padding:12px; border-radius:6px; margin-bottom:10px; }}
            table {{ width:100%; border-collapse: collapse; margin-top:8px; }}
            th, td {{ border:1px solid #ccc; padding:8px; text-align:left; vertical-align:top; }}
            th {{ background:#f0f0f0; font-weight:700; }}
            .grand {{ color:#CC0000; font-size:20px; font-weight:800; margin-top:10px; }}
            .section {{ color:#008000; font-weight:700; }}
            .print-btn {{ margin-top:12px; padding:8px 12px; font-weight:700; }}
            @media print {{ @page {{ size: A4; margin:12mm; }} button {{ display:none; }} }}
        </style>
        </head>
        <body>
            <div class="header">
                <h2>Daily Tractor & Labour — Summary</h2>
                <div class="meta">Date: {today_str}</div>
            </div>
            <div class="box">
                <table>
                    <thead>
                        <tr><th>S.No</th><th>Customer Name</th><th>Place</th><th>Materials</th><th>Total (₹)</th></tr>
                    </thead>
                    <tbody>
        """

        # rows
        for rec in summary_rows:
            mats = rec["Materials"].replace("\n", "<br>")
            printable_html += f"<tr><td>{rec['S.No']}</td><td>{rec['Customer Name']}</td><td>{rec['Place']}</td><td>{mats}</td><td>₹ {rec['Total (₹)']:.2f}</td></tr>"

        printable_html += f"""
                    </tbody>
                </table>
                <div class="grand">Grand Total : ₹ {grand_total:.2f}</div>
            </div>
            <div style="margin-top:12px;">
                <button class="print-btn" onclick="window.print();">Print Now</button>
            </div>
        </body>
        </html>
        """

        st.components.v1.html(printable_html, height=760, scrolling=True)

else:
    st.info("No customer data saved yet. Use the expanders above to add customers.")
