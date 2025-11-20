import streamlit as st
import pandas as pd

st.set_page_config(page_title="Daily Tractor & Labour Billing", layout="wide")

# ---------------------------------------------------
# INITIALIZE SESSION STATE
# ---------------------------------------------------
if "customer_data" not in st.session_state:
    st.session_state.customer_data = []

# ---------------------------------------------------
# SIDEBAR SETTINGS
# ---------------------------------------------------
st.sidebar.header("Editable Default Rates")

full_load_rate = st.sidebar.number_input("Full Load Charge", value=300)
half_load_rate = st.sidebar.number_input("Half Load Charge", value=150)
steel_rate = st.sidebar.number_input("Steel Bundle Rate", value=20)
brick_rate = st.sidebar.number_input("Bricks Rate (per 1000)", value=300)

materials_list = {
    "M-Sand": full_load_rate,
    "P-Sand": full_load_rate,
    "3/4 Jalli": full_load_rate,
    "1 1/2 Jalli": full_load_rate,
    "Steel Bundle": steel_rate,
    "Bricks (1000)": brick_rate,
}

# ---------------------------------------------------
# TITLE
# ---------------------------------------------------
st.title("🧾 Daily Tractor Rent & Labour Billing System")

# ---------------------------------------------------
# CUSTOMER ENTRY
# ---------------------------------------------------
for sno in range(1, 11):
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

            elif item == "Steel Bundle":
                qty = st.number_input("Steel Bundles?", min_value=1, value=1, key=f"steel_{sno}")
                amount = qty * steel_rate
                cust_items.append([f"{qty} Steel Bundles", "-", amount])
                cust_total += amount

            elif item == "Bricks (1000)":
                qty = st.number_input("Bricks ×1000?", min_value=1, value=1, key=f"bricks_{sno}")
                amount = qty * brick_rate
                cust_items.append([f"{qty} ×1000 Bricks", "-", amount])
                cust_total += amount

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
# RESET BUTTON
# ---------------------------------------------------
if st.button("🔄 Reset All Data"):
    st.session_state.customer_data = []
    st.success("All data cleared!")

# ---------------------------------------------------
# FINAL TABLE DISPLAY
# ---------------------------------------------------
st.subheader("📄 Final Daily Summary")

if st.session_state.customer_data:

    rows = []
    grand_total = 0

    for c in st.session_state.customer_data:
        for item in c["Items"]:
            rows.append([
                c["SNo"], c["Name"], c["Place"], item[0], item[1], item[2]
            ])
        grand_total += c["Total"]

    df = pd.DataFrame(rows, columns=[
        "S.No", "Customer Name", "Place", "Material", "Load", "Amount"
    ])

    st.dataframe(df, hide_index=True)

    st.write("### Grand Total: ₹", grand_total)

    split_value = st.number_input("Split Grand Total (2, 3, etc)", min_value=1, value=1)

    if split_value > 1:
        st.write("### After Splitting: ₹", round(grand_total / split_value, 2))

else:
    st.info("No customer data saved yet.")