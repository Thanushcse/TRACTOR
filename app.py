import streamlit as st
import pandas as pd
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont
import os

# CSV Storage File
CSV_FILE = "all_bills.csv"

# Ensure CSV exists
if not os.path.exists(CSV_FILE):
    df = pd.DataFrame(columns=[
        "Bill No", "Date", "Customer Name", "Phone", "HSN", "Item", "Qty", 
        "Rate", "GST%", "Amount", "GST Amount", "Total Amount"
    ])
    df.to_csv(CSV_FILE, index=False)

st.title("🧾 GST BILL GENERATOR")

# --- Business Details ---
st.header("Shop Details")
shop_name = st.text_input("Shop Name", "DINESH TRADERS")
shop_addr = st.text_area("Address", "Near Bus Stand, Dharapuram")
shop_phone = st.text_input("Phone", "+91 9876543210")
shop_gstin = st.text_input("GSTIN", "33ABCDE1234F1Z5")

# --- Customer Details ---
st.header("Customer Details")
bill_no = st.text_input("Bill Number", "001")
customer = st.text_input("Customer Name")
phone = st.text_input("Customer Phone")
date = st.date_input("Date", datetime.today())

# --- Items Table ---
st.header("Add Items")

num_items = st.number_input("How many items?", 1, 100, 5)

items = []
for i in range(num_items):
    st.subheader(f"Item {i+1}")
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        item = st.text_input(f"Item Name {i+1}", key=f"item{i}")
    with col2:
        hsn = st.text_input(f"HSN {i+1}", key=f"hsn{i}")
    with col3:
        qty = st.number_input(f"Qty {i+1}", 0, 9999, 1, key=f"qty{i}")
    with col4:
        rate = st.number_input(f"Rate {i+1}", 0.0, 999999.0, 1.0, key=f"rate{i}")
    with col5:
        gst = st.number_input(f"GST% {i+1}", 0, 28, 18, key=f"gst{i}")

    amount = qty * rate
    gst_amount = amount * (gst / 100)
    total = amount + gst_amount

    items.append([item, hsn, qty, rate, gst, amount, gst_amount, total])

# --- BILL SUMMARY ---
st.header("Bill Summary")

df = pd.DataFrame(items, columns=[
    "Item", "HSN", "Qty", "Rate", "GST%", "Amount", "GST Amount", "Total"
])

st.dataframe(df)

grand_total = df["Total"].sum()
st.subheader(f"GRAND TOTAL: ₹ {grand_total:.2f}")

# --- SAVE BILL ---
if st.button("Save Bill"):
    data = []
    for row in items:
        data.append([
            bill_no, date, customer, phone, row[1], row[0], row[2],
            row[3], row[4], row[5], row[6], row[7]
        ])

    old = pd.read_csv(CSV_FILE)
    new = pd.DataFrame(data, columns=old.columns)

    final = pd.concat([old, new], ignore_index=True)
    final.to_csv(CSV_FILE, index=False)

    st.success("Bill Saved Successfully!")

# --- Generate Bill Image ---
if st.button("Generate Printable Image"):

    width, height = 800, 1000
    img = Image.new("RGB", (width, height), "white")
    d = ImageDraw.Draw(img)

    y = 20

    # Header
    d.text((20, y), shop_name, fill="black")
    y += 30
    d.text((20, y), shop_addr, fill="black")
    y += 25
    d.text((20, y), f"Phone: {shop_phone} | GSTIN: {shop_gstin}", fill="black")

    y += 40
    d.text((20, y), f"Bill No: {bill_no}     Date: {date}", fill="black")
    y += 30
    d.text((20, y), f"Customer: {customer} | Phone: {phone}", fill="black")

    y += 40
    d.text((20, y), "ITEM | HSN | QTY | RATE | GST% | TOTAL", fill="black")
    y += 20

    # Items
    for _, row in df.iterrows():
        line = f"{row['Item']} | {row['HSN']} | {row['Qty']} | {row['Rate']} | {row['GST%']} | {row['Total']}"
        d.text((20, y), line, fill="black")
        y += 20

    y += 30
    d.text((20, y), f"Grand Total: ₹ {grand_total:.2f}", fill="black")

    # Save file
    filename = f"bill_{bill_no}.png"
    img.save(filename)

    st.success("Bill Image Created!")
    st.image(filename)