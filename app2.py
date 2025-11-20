import streamlit as st
import pandas as pd

st.set_page_config(page_title="Daily Tractor & Labour Billing", layout="wide")

# --------------------------
# DEFAULT RATES (Editable)
# --------------------------
st.sidebar.header("Editable Default Rates")

full_load_rate = st.sidebar.number_input("Full Load Charge (M-sand, P-sand, Jalli etc)", value=300)
half_load_rate = st.sidebar.number_input("Half Load Charge", value=150)

steel_rate = st.sidebar.number_input("Steel (1 bundle)", value=20)
brick_rate = st.sidebar.number_input("Bricks (per 1000)", value=300)

# --------------------------
# MATERIAL LIST
# --------------------------
materials_list = {
    "M-Sand": full_load_rate,
    "P-Sand": full_load_rate,
    "3/4 Jalli": full_load_rate,
    "1 1/2 Jalli": full_load_rate,
    "Steel Bundle": steel_rate,
    "Bricks (1000)": brick_rate,
}

# --------------------------
# DATA STORAGE
# --------------------------
customer_data = []

st.title("🧾 Daily Tractor Rent & Labour Billing")

st.markdown("Enter details for *10 customers maximum*")

# --------------------------
# CUSTOMER INPUT LOOP
# --------------------------
for sno in range(1, 11):
    with st.expander(f"Customer {sno}", expanded=False):

        name = st.text_input(f"Customer {sno} Name")
        place = st.text_input(f"Customer {sno} Place")

        selected_items = st.multiselect(
            f"Select Materials for Customer {sno}",
            list(materials_list.keys())
        )

        cust_items = []
        cust_total = 0

        for item in selected_items:
            st.write(f"### {item}")

            if item in ["M-Sand", "P-Sand", "3/4 Jalli", "1 1/2 Jalli"]:
                load_type = st.radio(
                    f"Load Type – {item}",
                    ["Full Load", "Half Load"],
                    horizontal=True,
                    key=f"{item}_{sno}"
                )

                amount = full_load_rate if load_type == "Full Load" else half_load_rate

                cust_items.append([item, load_type, amount])
                cust_total += amount

            elif item == "Steel Bundle":
                qty = st.number_input(
                    f"How many bundles?",
                    min_value=1, value=1,
                    key=f"steel_{sno}"
                )
                amount = qty * steel_rate

                cust_items.append([f"{qty} Steel Bundles", "-", amount])
                cust_total += amount

            elif item == "Bricks (1000)":
                qty = st.number_input(
                    f"How many × 1000 bricks?",
                    min_value=1, value=1,
                    key=f"bricks_{sno}"
                )
                amount = qty * brick_rate

                cust_items.append([f"{qty} × 1000 Bricks", "-", amount])
                cust_total += amount

        if st.button(f"Save Customer {sno}", key=f"save_{sno}"):
            customer_data.append({
                "SNo": sno,
                "Name": name,
                "Place": place,
                "Items": cust_items,
                "Total": cust_total
            })
            st.success(f"Customer {sno} Saved")


# --------------------------
# FINAL BILL TABLE
# --------------------------
st.subheader("📄 Final Daily Summary")

if customer_data:
    rows = []
    grand_total = 0

    for c in customer_data:
        for item in c["Items"]:
            rows.append([
                c["SNo"],
                c["Name"],
                c["Place"],
                item[0],
                item[1],
                item[2]
            ])
        grand_total += c["Total"]

    df = pd.DataFrame(rows, columns=[
        "S.No", "Customer Name", "Place", "Material", "Load", "Amount"
    ])

    st.dataframe(df, hide_index=True)

    st.write("### Grand Total:", grand_total)

    split_value = st.number_input("Split Grand Total (e.g., 2, 3, 4)", value=1, min_value=1)
    if split_value > 1:
        st.write("### After Splitting:", grand_total / split_value)

else:
    st.info("Enter customer details to see final summary.")