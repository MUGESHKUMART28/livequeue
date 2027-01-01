import sqlite3
import streamlit as st

MENU = {"Tea": 12, "Coffee": 20, "Samosa": 15, "Vada": 10}

def run(sql, values=()):
    con = sqlite3.connect("shop.db")
    with con:
        rows = con.execute(sql, values).fetchall()
    con.close()
    return rows

run("""CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY, name TEXT, items TEXT,
    total INTEGER, status TEXT DEFAULT 'New',
    day TEXT DEFAULT (date('now','localtime')))""")

@st.fragment(run_every=3)
def shop_screen():
    orders = run("SELECT id, name, items, total FROM orders WHERE status='New'")
    if not orders:
        st.info("No pending orders")
    for oid, name, items, total in orders:
        st.write(f"**#{oid} {name}**: {items} (₹{total})")
        if st.button("Ready", key=oid):
            run("UPDATE orders SET status='Ready' WHERE id=?", (oid,))
            st.rerun()

@st.fragment(run_every=3)
def order_status(oid):
    rows = run("SELECT status FROM orders WHERE id=?", (oid,))
    if rows and rows[0][0] == "Ready":
        st.success(f"Order #{oid} is ready! Collect it at the counter.")
    elif rows:
        st.info(f"Order #{oid} is being prepared...")

@st.fragment(run_every=3)
def sales_report():
    st.subheader("Today's sales")
    orders = run("""SELECT items, total FROM orders
        WHERE status='Ready' AND day=date('now','localtime')""")
    st.metric("Total", f"₹{sum(total for _, total in orders)}")
    sold = {}
    for items, _ in orders:
        for part in items.split(", "):
            qty, item = part.split(" x ")
            sold[item] = sold.get(item, 0) + int(qty)
    if sold:
        st.write(f"Best seller: **{max(sold, key=sold.get)}**")
        st.bar_chart({"Item": list(sold), "Sold": list(sold.values())},
                     x="Item", y="Sold")
st.title("LiveQueue")
page = st.sidebar.radio("View", ["Customer", "Shop"])

if page == "Customer":
    with st.form("order", clear_on_submit=True):
        name = st.text_input("Your name")
        qty = {item: st.number_input(f"{item} (₹{price})", 0, 10)
               for item, price in MENU.items()}
        sent = st.form_submit_button("Place order")
    if sent:
        chosen = {i: q for i, q in qty.items() if q > 0}
        if name and chosen:
            items = ", ".join(f"{q} x {i}" for i, q in chosen.items())
            total = sum(MENU[i] * q for i, q in chosen.items())
            rows = run("INSERT INTO orders (name, items, total) VALUES (?, ?, ?) RETURNING id",
                       (name, items, total))
            st.session_state["order_id"] = rows[0][0]
            st.success(f"Order placed. Total ₹{total}")
        else:
            st.warning("Enter your name and pick at least one item")
    if "order_id" in st.session_state:
        order_status(st.session_state["order_id"])
else:
    typed = st.sidebar.text_input("Shop password", type="password")
    if typed == st.secrets["password"]:
        shop_screen()
        sales_report()
    elif typed:
        st.error("Wrong password")
    else:
        st.info("Enter the shop password in the sidebar")