import streamlit as st
import pandas as pd

# ---------------------------------------------------
# PAGE SETTINGS + CLEAN WHITE THEME CSS
# ---------------------------------------------------
st.set_page_config(page_title="Daily Tractor & Labour Billing", layout="wide")

st.markdown("""
    <style>
        body, .stApp {
            background-color: white !important;
            color: black !important;
        }
        .section-total {
            color: #008000 !important;  /* green */
            font-size: 20px;
            font-weight: bold;
        }
        .grand-total {
            color: #CC0000 !important;  /* red */
            font-size: 26px;
            font-weight: bold;
        }
        table, th, td {
            color: black !important;
        }
    </style>
""", unsafe_allow_html=True)

# ---------------------------------------------------
# SESSION STATE
# ---------------------------------------------------
if "customer_data" not in st.session_state:
    st.session_state.customer_data = []

# ---------------------------------------------------
# SIDEBAR
# ---------------------------------------------------
st.sidebar.header("Editable Default Rates")

full_load_rate = st.sidebar.number_input("Full Load Charge", value=300)
half_load_rate = st.sidebar.number_input("Half Load Charge", value=150)
steel_rate = st.sidebar.number_input("Steel Bundle Rate", value=20)
brick_rate = st.sidebar.number_input("Bricks Rate (per 1000)", value=300)
cement_rate = st.sidebar.number_input("Cement Pack Rate", value=10)

materials_list = {
    "M-Sand": full_load_rate,
    "P-Sand": full_load_rate,
    "3/4 Jalli": full_load_rate,
    "1 1/2 Jalli": full_load_rate,
    "Steel Bundle": steel_rate,
    "Bricks (1000)": brick_rate,
    "Cement Pack": cement_rate,
}

# ---------------------------------------------------
# TITLE
# ---------------------------------------------------
st.title("🧾 Daily Tractor Rent & Labour Billing System")

# ---------------------------------------------------
# CUSTOMER ENTRY
# ---------------------------------------------------
for sno in range(1, 10+1):
    with st.expander(f"Customer {sno}", expanded=False):

        name = st.text_input(f"Customer {sno} Name", key=f"name_{sno}")
        place = st.text_input(f"Customer {sno} Place", key=f"place_{sno}")

        selected_items = st.multiselect(
            f"Select Materials",
            list(materials_list.keys()),
            key=f"items_{sno}"
        )

        cust_items = []
        cust_total = 0

        for item in selected_items:

            # Sand & Jalli
            if item in ["M-Sand", "P-Sand", "3/4 Jalli", "1 1/2 Jalli"]:
                load_type = st.radio(
                    f"{item} Load",
                    ["Full Load", "Half Load"],
                    horizontal=True,
                    key=f"{item}_{sno}"
                )
                amount = full_load_rate if load_type == "Full Load" else half_load_rate
                cust_items.append([item, load_type, amount])
                cust_total += amount

            # Steel
            elif item == "Steel Bundle":
                qty = st.number_input("Steel Bundles?", min_value=1, value=1, key=f"steel_{sno}")
                amount = qty * steel_rate
                cust_items.append([f"{qty} Steel Bundles", "-", amount])
                cust_total += amount

            # Bricks
            elif item == "Bricks (1000)":
                qty = st.number_input("Bricks ×1000?", min_value=1, value=1, key=f"bricks_{sno}")
                amount = qty * brick_rate
                cust_items.append([f"{qty} ×1000 Bricks", "-", amount])
                cust_total += amount

            # Cement Packs
            elif item == "Cement Pack":
                qty = st.number_input("Cement Packs?", min_value=1, value=1, key=f"cement_{sno}")
                amount = qty * cement_rate
                cust_items.append([f"{qty} Cement Packs", "-", amount])
                cust_total += amount

        # Save button
        if st.button(f"Save Customer {sno}", key=f"save_{sno}"):
            st.session_state.customer_data.append({
                "SNo": sno,
                "Name": name,
                "Place": place,
                "Items": cust_items,
                "Total": cust_total
            })
            st.success(f"Saved Customer {sno}")

# ---------------------------------------------------
# RESET DATA
# ---------------------------------------------------
if st.button("🔄 Reset All Data"):
    st.session_state.customer_data = []
    st.success("All data cleared!")

# ---------------------------------------------------
# FINAL SUMMARY DISPLAY
# ---------------------------------------------------
st.subheader("📄 Final Daily Summary")

if st.session_state.customer_data:

    rows = []
    grand_total = 0

    for c in st.session_state.customer_data:
        first_row = True
        for item in c["Items"]:
            rows.append([
                c["SNo"] if first_row else "",
                c["Name"] if first_row else "",
                c["Place"] if first_row else "",
                item[0], item[1], item[2]
            ])
            first_row = False
        grand_total += c["Total"]

    df = pd.DataFrame(rows, columns=[
        "S.No", "Customer Name", "Place", "Material", "Load", "Amount"
    ])

    st.dataframe(df, hide_index=True)

    # Grand Total
    st.markdown(
        f"<p class='grand-total'>Grand Total : ₹ {grand_total:.2f}</p>",
        unsafe_allow_html=True
    )

    # Split option
    split_value = st.number_input("Split Grand Total (2, 3, etc)", min_value=1, value=1)

    if split_value > 1:
        st.markdown(
            f"<p class='section-total'>After Split: ₹ {grand_total/split_value:.2f}</p>",
            unsafe_allow_html=True
        )

else:
    st.info("No customer data saved yet.")
