import streamlit as st

st.set_page_config(page_title="Daily Tractor & Labour", layout="wide")

st.title("🚜 Daily Tractor Rent & Labour App")

# --------------------------
#  RATE CONFIGURATION (Editable)
# --------------------------
st.sidebar.header("🛠 Rate Settings")

FULL_LOAD_RATE = st.sidebar.number_input("Full Load Labour (₹)", value=300)
HALF_LOAD_RATE = st.sidebar.number_input("Half Load Labour (₹)", value=150)
STEEL_RATE = st.sidebar.number_input("Steel (per bundle ₹)", value=20)
BRICKS_RATE = st.sidebar.number_input("Bricks (per 1000 ₹)", value=300)

# --------------------------
#  SESSION STATE STORAGE
# --------------------------
if "customers" not in st.session_state:
    st.session_state.customers = []

# --------------------------
#  INPUT FORM
# --------------------------
st.subheader("Add Customer")

with st.form("customer_form"):
    sno = len(st.session_state.customers) + 1
    name = st.text_input("Customer Name")
    place = st.text_input("Place")

    st.write("### Select Materials:")

    m_sand = st.radio("M-Sand Load", ["None", "Full Load", "Half Load"], index=0)
    p_sand = st.radio("P-Sand Load", ["None", "Full Load", "Half Load"], index=0)
    jalli_34 = st.radio("3/4 Jalli Load", ["None", "Full Load", "Half Load"], index=0)
    jalli_112 = st.radio("1½ Jalli Load", ["None", "Full Load", "Half Load"], index=0)

    steel_qty = st.number_input("Steel (Bundle Qty)", min_value=0)
    bricks_qty = st.number_input("Bricks (Qty of 1000)", min_value=0)

    submitted = st.form_submit_button("Add Customer")

# --------------------------
#  PROCESS & SAVE CUSTOMER
# --------------------------
def convert_load(value):
    if value == "Full Load":
        return 1
    elif value == "Half Load":
        return 0.5
    return 0

if submitted:

    # Calculate labour for each material
    loads = {
        "M-sand": convert_load(m_sand),
        "P-sand": convert_load(p_sand),
        "3/4 Jalli": convert_load(jalli_34),
        "1½ Jalli": convert_load(jalli_112),
    }

    labour_total = 0
    for l in loads.values():
        if l == 1:
            labour_total += FULL_LOAD_RATE
        elif l == 0.5:
            labour_total += HALF_LOAD_RATE

    # Calculate material costs
    steel_total = steel_qty * STEEL_RATE
    bricks_total = bricks_qty * BRICKS_RATE

    customer_data = {
        "sno": sno,
        "name": name,
        "place": place,
        "loads": loads,
        "steel": steel_qty,
        "steel_total": steel_total,
        "bricks": bricks_qty,
        "bricks_total": bricks_total,
        "labour_total": labour_total,
        "grand_total": labour_total + steel_total + bricks_total
    }

    st.session_state.customers.append(customer_data)
    st.success("Customer Added!")

# --------------------------
#  DISPLAY OUTPUT
# --------------------------
st.subheader("📄 Daily Output")

grand_total_day = 0

for c in st.session_state.customers:
    st.markdown(f"### {c['sno']}. {c['name']} - {c['place']}")

    # Show only selected materials
    for m, v in c["loads"].items():
        if v > 0:
            st.write(f"- *{m}* : {v}")

    if c["steel"] > 0:
        st.write(f"- *Steel* : {c['steel']} bundles → ₹{c['steel_total']}")

    if c["bricks"] > 0:
        st.write(f"- *Bricks* : {c['bricks']*1000} pcs → ₹{c['bricks_total']}")

    st.markdown(f"*Labour Total: ₹{c['labour_total']}*")
    st.markdown(f"*Customer Total: ₹{c['grand_total']}*")
    st.write("---")

    grand_total_day += c["grand_total"]

# --------------------------
#  GRAND TOTAL OF DAY
# --------------------------
st.subheader(f"💰 Grand Total of Day : ₹{grand_total_day}")

workers = st.number_input("Split Grand Total by how many workers?", min_value=1, value=1)
st.write(f"Each Worker Gets: *₹{grand_total_day / workers:.2f}*")