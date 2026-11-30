import os
import pygame
import sqlite3
from datetime import datetime, date, timedelta
import pandas as pd

pygame.init()

# ---------------- WINDOW ----------------

WIDTH, HEIGHT = 1160, 680
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Smart Shop Management System")

clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BLACK = (28, 34, 46)
BLUE = (37, 99, 235)
LIGHT = (238, 243, 250)
GREEN = (22, 163, 74)
RED = (220, 38, 38)
AMBER = (217, 119, 6)
TEAL = (13, 148, 136)
PURPLE = (124, 58, 237)
GRAY = (100, 116, 139)
DARK_BTN = (51, 65, 85)
STATUS_BG = (226, 234, 244)
ROW_ALT = (232, 239, 248)

CARD_TINTS = [
    (239, 246, 255),
    (240, 253, 244),
    (245, 243, 255),
    (255, 251, 235),
]

font = pygame.font.SysFont("Arial", 20)
small = pygame.font.SysFont("Arial", 15)
heading = pygame.font.SysFont("Arial", 30, bold=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "shop_gui.db")


# ---------------- CATALOG & UNITS ----------------
# Tuple format:
# (name, category, bundle_buy_price, bundle_sell_price, pack_size, unit_label, initial_stock)
# Example: Cake => 20 pieces per bundle; Bundle Buy Rs.160, Bundle Sell Rs.200 => Rs.10 each small piece

CATALOG = [
    ("Sugar", "Grocery", 136, 152, 1, "kg", 25),
    ("Rice", "Grocery", 215, 238, 1, "kg", 20),
    ("Flour", "Grocery", 118, 132, 1, "kg", 25),
    ("Cooking Oil", "Grocery", 445, 472, 1, "Bottle", 15),
    ("Ghee", "Grocery", 460, 488, 1, "kg", 15),
    ("Salt", "Grocery", 42, 50, 1, "kg", 30),
    ("Tea", "Beverages", 680, 725, 1, "Box", 12),
    ("Green Tea", "Beverages", 310, 335, 1, "Box", 12),
    ("Milk", "Dairy", 120, 134, 1, "kg", 20),
    ("Yogurt", "Dairy", 145, 162, 1, "kg", 15),
    ("Butter", "Dairy", 240, 262, 1, "Pack", 12),
    ("Cheese", "Dairy", 320, 348, 1, "Pack", 10),
    ("Eggs", "Dairy", 300, 360, 30, "Piece", 60),
    ("Cream", "Dairy", 165, 182, 1, "Pack", 12),
    ("Milk Powder", "Dairy", 540, 575, 1, "Pack", 10),
    ("Cola Drink", "Beverages", 960, 1200, 12, "Bottle", 24),
    ("Mineral Water", "Beverages", 480, 600, 12, "Bottle", 36),
    ("Mango Juice", "Beverages", 720, 960, 24, "Pack", 24),
    ("Apple Juice", "Beverages", 720, 960, 24, "Pack", 24),
    ("Energy Drink", "Beverages", 1440, 1800, 24, "Can", 24),
    ("Biscuits", "Bakery", 240, 300, 12, "Packet", 24),
    ("Oreo", "Bakery", 300, 360, 12, "Packet", 24),
    ("Chips", "Snacks", 360, 480, 24, "Packet", 24),
    ("Chocolate", "Confectionery", 400, 500, 20, "Piece", 40),
    ("Candies", "Confectionery", 200, 250, 50, "Piece", 50),
    ("Popcorn", "Snacks", 300, 400, 20, "Packet", 20),
    ("Nimko", "Snacks", 300, 400, 20, "Packet", 20),
    ("Cake", "Bakery", 160, 200, 20, "Piece", 20),
    ("Cup Cakes", "Bakery", 240, 300, 12, "Piece", 24),
    ("Soap", "Personal Care", 720, 840, 12, "Piece", 24),
    ("Shampoo", "Personal Care", 420, 455, 1, "Bottle", 12),
    ("Toothpaste", "Personal Care", 210, 232, 1, "Tube", 15),
    ("Toothbrush", "Personal Care", 360, 480, 12, "Piece", 24),
    ("Hair Oil", "Personal Care", 260, 285, 1, "Bottle", 12),
    ("Face Wash", "Personal Care", 390, 425, 1, "Tube", 10),
    ("Hand Wash", "Personal Care", 290, 318, 1, "Bottle", 12),
    ("Body Lotion", "Personal Care", 460, 495, 1, "Bottle", 10),
    ("Deodorant", "Personal Care", 580, 625, 1, "Can", 10),
    ("Comb", "Personal Care", 240, 300, 12, "Piece", 24),
    ("Tissue Box", "Household", 180, 205, 1, "Box", 15),
    ("Washing Powder", "Household", 340, 370, 1, "kg", 15),
    ("Dishwashing Liquid", "Household", 230, 252, 1, "Bottle", 15),
    ("Floor Cleaner", "Household", 275, 300, 1, "Bottle", 10),
    ("Toilet Cleaner", "Household", 265, 290, 1, "Bottle", 10),
    ("Bleach", "Household", 175, 195, 1, "Bottle", 12),
    ("Laundry Soap", "Household", 600, 720, 12, "Piece", 24),
    ("Garbage Bags", "Household", 160, 185, 1, "Roll", 15),
    ("Kitchen Tissue", "Household", 190, 215, 1, "Roll", 15),
    ("Aluminium Foil", "Household", 380, 415, 1, "Roll", 10),
    ("Matchbox", "Household", 200, 250, 50, "Piece", 50),
    ("Candles", "Household", 200, 240, 20, "Piece", 20),
    ("Plastic Cups", "Household", 200, 240, 20, "Piece", 40),
    ("Paper Plates", "Household", 200, 240, 20, "Piece", 40),
    ("Sponge", "Household", 240, 300, 12, "Piece", 24),
    ("Mosquito Repellent", "Household", 310, 340, 1, "Bottle", 12),
    ("Ballpoint Pen", "Stationery", 300, 400, 20, "Piece", 40),
    ("Pencil", "Stationery", 180, 240, 12, "Piece", 24),
    ("Notebook", "Stationery", 140, 160, 1, "Piece", 20),
    ("Eraser", "Stationery", 160, 200, 20, "Piece", 20),
    ("Sharpener", "Stationery", 160, 200, 20, "Piece", 20),
    ("Marker", "Stationery", 480, 600, 12, "Piece", 24),
    ("Glue Stick", "Stationery", 360, 480, 12, "Piece", 24),
    ("Ruler", "Stationery", 240, 300, 12, "Piece", 24),
    ("Scissors", "Stationery", 150, 175, 1, "Piece", 10),
    ("Register", "Stationery", 260, 295, 1, "Piece", 15),
    ("Batteries", "Electronics", 600, 800, 20, "Piece", 20),
    ("Mobile Charger", "Electronics", 650, 710, 1, "Piece", 10),
    ("Shopping Bags", "Household", 200, 260, 20, "Piece", 40),
    ("Umbrella", "Accessories", 550, 610, 1, "Piece", 10),
    ("Water Bottle", "Accessories", 220, 250, 1, "Piece", 12),
    ("Red Chili", "Spices", 520, 558, 1, "kg", 15),
    ("Turmeric", "Spices", 410, 442, 1, "kg", 15),
    ("Black Pepper", "Spices", 1150, 1220, 1, "kg", 10),
    ("Coriander", "Spices", 430, 464, 1, "kg", 15),
    ("Gram Flour", "Grocery", 185, 205, 1, "kg", 20),
    ("Masoor Lentils", "Grocery", 230, 252, 1, "kg", 15),
    ("Moong Lentils", "Grocery", 245, 268, 1, "kg", 15),
    ("Chana Lentils", "Grocery", 210, 230, 1, "kg", 20),
    ("Chickpeas", "Grocery", 225, 246, 1, "kg", 15),
    ("Kidney Beans", "Grocery", 260, 285, 1, "kg", 15),
    ("Vermicelli", "Grocery", 90, 105, 1, "Packet", 20),
    ("Pickle", "Grocery", 240, 268, 1, "Jar", 12),
    ("Orange Drink", "Beverages", 180, 200, 1, "Bottle", 15),
    ("Lemon Drink", "Beverages", 180, 200, 1, "Bottle", 15),
    ("Soda Water", "Beverages", 600, 720, 12, "Bottle", 24),
    ("Crackers", "Snacks", 360, 420, 12, "Packet", 24),
    ("Wafer Biscuits", "Snacks", 480, 600, 24, "Packet", 24),
    ("Chewing Gum", "Confectionery", 240, 300, 30, "Piece", 30),
    ("Hair Gel", "Personal Care", 230, 255, 1, "Jar", 12),
    ("Nail Cutter", "Personal Care", 240, 300, 12, "Piece", 24),
    ("Shaving Cream", "Personal Care", 240, 265, 1, "Tube", 12),
    ("Toilet Paper", "Household", 480, 540, 6, "Roll", 18),
    ("Condensed Milk", "Dairy", 290, 318, 1, "Tin", 12),
    ("Flavoured Milk", "Dairy", 600, 720, 12, "Pack", 24),
    ("Desi Ghee", "Dairy", 1450, 1540, 1, "kg", 10),
    ("Potato Chips", "Snacks", 360, 480, 24, "Packet", 24),
    ("Chocolate Bar", "Confectionery", 600, 800, 20, "Piece", 20),
    ("Register File", "Stationery", 130, 150, 1, "Piece", 15),
    ("Dish Sponge", "Household", 240, 300, 12, "Piece", 24),
    ("Black Tea", "Beverages", 640, 682, 1, "Box", 12)
]

META_BY_NAME = {
    name.lower(): (cat, b_buy, b_sell, pack_size, unit, init_stock)
    for name, cat, b_buy, b_sell, pack_size, unit, init_stock in CATALOG
}


def get_meta(name):
    return META_BY_NAME.get(name.lower(), ("General", 100.0, 114.0, 1, "Piece", 10))


def get_unit(name):
    return get_meta(name)[4]


def get_pack_size(name):
    return max(1, int(get_meta(name)[3]))


def fmt_qty(qty, name):
    return f"{qty} {get_unit(name)}"


# ---------------- DATABASE ----------------

def db():
    return sqlite3.connect(DB_PATH)


def setup_database():
    con = db()
    cur = con.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS products(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE,
        category TEXT,
        buy REAL,
        sell REAL,
        stock INTEGER DEFAULT 0
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS purchases(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INTEGER,
        quantity INTEGER,
        cost REAL,
        total REAL,
        purchase_date TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS sales(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        invoice TEXT,
        customer TEXT,
        total REAL,
        sale_date TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS sale_items(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sale_id INTEGER,
        product_id INTEGER,
        name TEXT,
        quantity INTEGER,
        buy REAL,
        sell REAL,
        total REAL
    )
    """)

    # If the database only has that old test sale of Rs. 220 with no purchases, clear test sales
    purchase_count = cur.execute("SELECT COUNT(*) FROM purchases").fetchone()[0]
    old_220 = cur.execute(
        "SELECT COUNT(*) FROM sales WHERE total = 220.0"
    ).fetchone()[0]
    if purchase_count == 0 and old_220 > 0:
        cur.execute("DELETE FROM sale_items")
        cur.execute("DELETE FROM sales")

    # Seed any missing products with realistic prices and initial stock without overwriting existing stock
    for name, cat, b_buy, b_sell, pack, _unit, init_stock in CATALOG:
        u_buy = round(b_buy / pack, 2)
        u_sell = round(b_sell / pack, 2)
        cur.execute("""
        INSERT OR IGNORE INTO products (name, category, buy, sell, stock)
        VALUES (?, ?, ?, ?, ?)
        """, (name, cat, u_buy, u_sell, init_stock))

    # If products exist and every single one has 0 stock and no purchases/sales have occurred, populate initial stock
    total_stock = cur.execute("SELECT COALESCE(SUM(stock), 0) FROM products").fetchone()[0]
    sales_count = cur.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    if total_stock == 0 and purchase_count == 0 and sales_count == 0:
        for name, _cat, _b_buy, _b_sell, _pack, _unit, init_stock in CATALOG:
            cur.execute("UPDATE products SET stock=? WHERE name=?", (init_stock, name))

    con.commit()
    con.close()


def find_product_by_name(name_input):
    cleaned = name_input.strip()
    if not cleaned:
        return None
    con = db()
    row = con.execute(
        "SELECT * FROM products WHERE LOWER(name) = LOWER(?) ORDER BY LOWER(name) LIMIT 1",
        (cleaned,)
    ).fetchone()
    if not row:
        row = con.execute(
            "SELECT * FROM products WHERE LOWER(name) LIKE LOWER(?) ORDER BY LOWER(name) LIMIT 1",
            (cleaned + "%",)
        ).fetchone()
    con.close()
    return row


def get_products():
    con = db()
    rows = con.execute(
        "SELECT * FROM products ORDER BY LOWER(name) ASC"
    ).fetchall()
    con.close()
    return rows


# ---------------- DRAW FUNCTIONS ----------------

def draw_text(text, x, y, color=BLACK, f=font):
    image = f.render(str(text), True, color)
    screen.blit(image, (x, y))


def button(text, x, y, w, h, color=BLUE):
    rect = pygame.Rect(x, y, w, h)
    pygame.draw.rect(screen, color, rect, border_radius=8)
    draw_text(text, x + 14, y + 12, WHITE, small)
    return rect


def input_box(label, value, x, y, w=260, is_active=False):
    draw_text(label, x, y)
    rect = pygame.Rect(x, y + 30, w, 38)
    pygame.draw.rect(screen, WHITE, rect)
    pygame.draw.rect(screen, BLUE if is_active else GRAY, rect, 2 if is_active else 1)
    draw_text(value, x + 8, y + 8 + 30, BLACK, small)
    return rect


def draw_status_bar(msg, win_w, win_h):
    box_w = max(400, win_w - 280)
    y_pos = max(120, win_h - 62)
    pygame.draw.rect(screen, STATUS_BG, (250, y_pos, box_w, 38), border_radius=8)
    is_err = any(word in msg.lower() for word in [
        "not found", "empty", "valid", "insufficient", "select", "already empty", "no invoice"
    ])
    color = RED if is_err else GREEN
    draw_text(f"Status: {msg}", 265, y_pos + 10, color, small)


# ---------------- APPLICATION STATE ----------------

page = "Dashboard"

fields = {
    "purchase_product": "",
    "quantity": "",
    "cost": "",
    "sale_product": "",
    "sale_qty": ""
}

purchase_mode = "Bundle"
active_field = None
cart = []
message = "Welcome to Smart Shop Management System"
scroll = 0
last_invoice = []
selected_report = None


# ---------------- SALES FUNCTIONS ----------------

def add_to_cart():
    try:
        prod_name = fields["sale_product"].strip()
        qty_text = fields["sale_qty"].strip()
        if not prod_name or not qty_text:
            return "Enter Product Name and Quantity!"

        qty = int(qty_text)
        if qty <= 0:
            return "Quantity must be greater than 0!"

        p = find_product_by_name(prod_name)
        if not p:
            return f"Product '{prod_name}' not found!"

        already = sum(item["qty"] for item in cart if item["id"] == p[0])

        if already + qty > p[5]:
            return f"Only {fmt_qty(p[5] - already, p[1])} in shop! Buy stock first."

        existing = next((item for item in cart if item["id"] == p[0]), None)

        if existing:
            existing["qty"] += qty
        else:
            cart.append({
                "id": p[0],
                "name": p[1],
                "buy": p[3],
                "sell": p[4],
                "qty": qty
            })

        fields["sale_product"] = ""
        fields["sale_qty"] = ""
        return f"Added {fmt_qty(qty, p[1])} @ Rs.{p[4]:.2f} each to cart!"

    except ValueError:
        return "Quantity must be a valid whole number!"


def checkout():
    if not cart:
        return "Cart is empty! Add products first."

    total = sum(item["qty"] * item["sell"] for item in cart)

    con = db()
    cur = con.cursor()

    try:
        for item in cart:
            p = cur.execute("SELECT stock FROM products WHERE id=?", (item["id"],)).fetchone()
            if not p or p[0] < item["qty"]:
                raise ValueError(f"Insufficient stock for {item['name']}")

        now = datetime.now().isoformat(timespec="seconds")

        cur.execute("""
        INSERT INTO sales(invoice, customer, total, sale_date)
        VALUES(?, ?, ?, ?)
        """, ("PENDING", "Counter Sale", total, now))

        sale_id = cur.lastrowid
        invoice = f"INV-{sale_id:06d}"

        cur.execute("UPDATE sales SET invoice=? WHERE id=?", (invoice, sale_id))

        for item in cart:
            line_total = item["qty"] * item["sell"]
            cur.execute("""
            INSERT INTO sale_items(sale_id, product_id, name, quantity, buy, sell, total)
            VALUES(?, ?, ?, ?, ?, ?, ?)
            """, (sale_id, item["id"], item["name"], item["qty"], item["buy"], item["sell"], line_total))

            cur.execute("UPDATE products SET stock=stock-? WHERE id=?", (item["qty"], item["id"]))

        con.commit()

    except (ValueError, sqlite3.Error) as error:
        con.rollback()
        con.close()
        return str(error)

    con.close()

    invoice_text = [
        "===========================================================",
        "                    SMART SHOP FINAL BILL",
        "===========================================================",
        f"Bill No : {invoice}",
        f"Date    : {now}",
        "-----------------------------------------------------------",
        "Product               Qty           Each Price     Total",
        "-----------------------------------------------------------"
    ]

    for item in cart:
        line_total = item["qty"] * item["sell"]
        q_str = fmt_qty(item["qty"], item["name"])
        invoice_text.append(
            f"{item['name']:<21} {q_str:<13} Rs.{item['sell']:<10.2f} Rs.{line_total:.2f}"
        )

    invoice_text.append("-----------------------------------------------------------")
    invoice_text.append(f"GRAND TOTAL: Rs. {total:.2f}")
    invoice_text.append("===========================================================")
    invoice_text.append("               Thank you! Visit again.")

    global last_invoice
    last_invoice = invoice_text

    cart.clear()
    return "Bill generated successfully!"


def clear_cart():
    if not cart:
        return "Cart is already empty!"
    cart.clear()
    return "Cart cleared!"


def save_invoice_txt():
    if not last_invoice:
        return "No invoice to save!"
    filename = os.path.join(BASE_DIR, "latest_invoice.txt")
    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(last_invoice))
    return "Saved final bill to latest_invoice.txt"


# ---------------- PURCHASE FUNCTION ----------------

def purchase_stock():
    try:
        prod_name = fields["purchase_product"].strip()
        qty_text = fields["quantity"].strip()
        cost_text = fields["cost"].strip()

        if not prod_name or not qty_text or not cost_text:
            return "Fill Product Name, Quantity, and Cost!"

        entered_qty = int(qty_text)
        entered_cost = float(cost_text)

        if entered_qty <= 0 or entered_cost < 0:
            return "Quantity must be > 0 and Cost must be >= 0!"

        con = db()
        cur = con.cursor()

        p = find_product_by_name(prod_name)
        now = datetime.now().isoformat(timespec="seconds")

        if not p:
            actual_name = prod_name.title()
            total_units = entered_qty
            unit_cost = entered_cost
            unit_sell = round(entered_cost * 1.12, 2)
            cur.execute("""
            INSERT INTO products (name, category, buy, sell, stock)
            VALUES (?, ?, ?, ?, 0)
            """, (actual_name, "General", unit_cost, unit_sell))
            pid = cur.lastrowid
        else:
            pid = p[0]
            actual_name = p[1]
            pack = get_pack_size(actual_name)
            if purchase_mode == "Bundle" and pack > 1:
                total_units = entered_qty * pack
                unit_cost = entered_cost / pack
            else:
                total_units = entered_qty
                unit_cost = entered_cost

        total_spend = entered_qty * entered_cost

        cur.execute("""
        INSERT INTO purchases(product_id, quantity, cost, total, purchase_date)
        VALUES(?, ?, ?, ?, ?)
        """, (pid, total_units, unit_cost, total_spend, now))

        cur.execute("""
        UPDATE products SET stock=stock+?, buy=? WHERE id=?
        """, (total_units, unit_cost, pid))

        con.commit()
        con.close()

        fields["purchase_product"] = ""
        fields["quantity"] = ""
        fields["cost"] = ""

        return f"Added {fmt_qty(total_units, actual_name)} to shop! Spend: Rs. {total_spend:.2f}"

    except ValueError:
        return "Enter valid numbers for Quantity and Cost!"


# ---------------- REPORT FUNCTION ----------------

def get_report(period):
    now = datetime.now()

    if period == "Daily":
        start = datetime.combine(date.today(), datetime.min.time())
        end = start + timedelta(days=1)

    elif period == "Weekly":
        end = now + timedelta(seconds=1)
        start = end - timedelta(days=7)

    else:
        start_date = date.today().replace(day=1)
        if start_date.month == 12:
            next_month = start_date.replace(year=start_date.year + 1, month=1)
        else:
            next_month = start_date.replace(month=start_date.month + 1)

        start = datetime.combine(start_date, datetime.min.time())
        end = datetime.combine(next_month, datetime.min.time())

    con = db()
    cur = con.cursor()

    a, b = start.isoformat(), end.isoformat()

    revenue = cur.execute("""
    SELECT COALESCE(SUM(total), 0)
    FROM sales WHERE sale_date>=? AND sale_date<?
    """, (a, b)).fetchone()[0]

    sold = cur.execute("""
    SELECT COALESCE(SUM(si.quantity), 0),
           COALESCE(SUM(si.quantity * si.buy), 0)
    FROM sale_items si
    JOIN sales s ON s.id=si.sale_id
    WHERE s.sale_date>=? AND s.sale_date<?
    """, (a, b)).fetchone()

    purchased = cur.execute("""
    SELECT COALESCE(SUM(quantity), 0),
           COALESCE(SUM(total), 0)
    FROM purchases
    WHERE purchase_date>=? AND purchase_date<?
    """, (a, b)).fetchone()

    bills = cur.execute("""
    SELECT COUNT(*) FROM sales
    WHERE sale_date>=? AND sale_date<?
    """, (a, b)).fetchone()[0]

    comparison = cur.execute("""
    SELECT p.name,
       COALESCE((
           SELECT SUM(quantity) FROM purchases
           WHERE product_id=p.id AND purchase_date>=? AND purchase_date<?
       ), 0),
       COALESCE((
           SELECT SUM(si.quantity)
           FROM sale_items si
           JOIN sales s ON s.id=si.sale_id
           WHERE si.product_id=p.id AND s.sale_date>=? AND s.sale_date<?
       ), 0),
       p.stock
    FROM products p
    WHERE EXISTS(
        SELECT 1 FROM purchases
        WHERE product_id=p.id AND purchase_date>=? AND purchase_date<?
    )
    OR EXISTS(
        SELECT 1 FROM sale_items si
        JOIN sales s ON s.id=si.sale_id
        WHERE si.product_id=p.id AND s.sale_date>=? AND s.sale_date<?
    )
    ORDER BY LOWER(p.name) ASC
    """, (a, b, a, b, a, b, a, b)).fetchall()

    con.close()

    return {
        "revenue": revenue,
        "sold": sold[0],
        "cost": sold[1],
        "profit": revenue - sold[1],
        "purchased": purchased[0],
        "purchase_amount": purchased[1],
        "bills": bills,
        "comparison": comparison
    }


def export_report_csv(period):
    r = get_report(period)
    rows_out = [
        {
            "Product": name,
            "Unit": get_unit(name),
            "Pack_Size": get_pack_size(name),
            "Purchased": bought,
            "Sold": sold,
            "Difference": bought - sold,
            "Shop_Stock": shop_stock
        }
        for name, bought, sold, shop_stock in r["comparison"]
    ]
    df = pd.DataFrame(rows_out)
    filename = os.path.join(BASE_DIR, f"{period.lower()}_report.csv")
    df.to_csv(filename, index=False)
    return f"Exported {period.lower()}_report.csv"


# ---------------- DRAW SIDEBAR ----------------

buttons = {}

def draw_sidebar(win_h):
    pygame.draw.rect(screen, BLACK, (0, 0, 220, win_h))
    draw_text("SMART SHOP", 25, 30, WHITE, heading)

    options = [
        "Dashboard",
        "Products",
        "Purchase Stock",
        "Sell Products",
        "Reports",
        "Invoice"
    ]

    for i, option in enumerate(options):
        rect = button(
            option, 15, 110 + i * 65, 190, 48,
            BLUE if page == option else DARK_BTN
        )
        buttons[option] = rect


# ---------------- SCREENS ----------------

def dashboard():
    draw_text("Dashboard", 250, 28, BLACK, heading)
    draw_text("Live Shop Overview — Stock, Sales & Profit", 250, 66, GRAY, small)

    con = db()
    products_count = con.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    stock = con.execute("SELECT COALESCE(SUM(stock), 0) FROM products").fetchone()[0]

    today = date.today().isoformat()
    sales = con.execute("""
    SELECT COALESCE(SUM(total), 0)
    FROM sales WHERE sale_date LIKE ?
    """, (today + "%",)).fetchone()[0]

    profit = con.execute("""
    SELECT COALESCE(SUM(si.total - si.quantity * si.buy), 0)
    FROM sale_items si
    JOIN sales s ON s.id=si.sale_id
    WHERE s.sale_date LIKE ?
    """, (today + "%",)).fetchone()[0]
    con.close()

    cards = [
        ("Total Products", f"{products_count} Items", BLUE, CARD_TINTS[0], "Catalog Ready"),
        ("In Shop Stock", f"{stock} Units", GREEN, CARD_TINTS[1], "Available"),
        ("Today's Sales", f"Rs. {sales:.0f}", PURPLE, CARD_TINTS[2], "Counter Total"),
        ("Today's Profit", f"Rs. {profit:.0f}", AMBER, CARD_TINTS[3], "Net Margin"),
    ]

    for i, (label, value, accent, tint, badge) in enumerate(cards):
        x = 250 + (i % 2) * 395
        y = 110 + (i // 2) * 165

        pygame.draw.rect(screen, tint, (x, y, 360, 132), border_radius=14)
        pygame.draw.rect(screen, accent, (x, y, 10, 132), border_radius=6)
        pygame.draw.rect(screen, accent, (x + 235, y + 16, 108, 24), border_radius=12)
        draw_text(badge, x + 247, y + 20, WHITE, small)

        draw_text(label, x + 24, y + 18, GRAY, small)
        draw_text(str(value), x + 24, y + 58, BLACK, heading)


def products_page():
    rows = get_products()
    draw_text(f"Product Inventory (A-Z, {len(rows)} items)", 250, 28, BLACK, heading)

    cols = [
        ("Product Name", 250),
        ("Bundle Buy", 415),
        ("Bundle Sell", 500),
        ("Pack Size", 590),
        ("Each Price", 670),
        ("In Shop", 755),
        ("Unit", 825),
    ]

    pygame.draw.rect(screen, (215, 225, 238), (245, 76, 650, 26), border_radius=4)
    for title, x_pos in cols:
        draw_text(title, x_pos, 80, BLUE, small)

    visible = rows[scroll:scroll + 18]
    for i, p in enumerate(visible):
        y = 108 + i * 23
        if i % 2 == 1:
            pygame.draw.rect(screen, ROW_ALT, (245, y - 2, 650, 21))

        pack = get_pack_size(p[1])
        unit_str = get_unit(p[1])
        b_buy = p[3] * pack
        b_sell = p[4] * pack
        each_sell = p[4]

        draw_text(p[1], 250, y, BLACK, small)
        draw_text(f"Rs.{b_buy:.0f}", 415, y, BLACK, small)
        draw_text(f"Rs.{b_sell:.0f}", 500, y, BLACK, small)
        draw_text(f"{pack} pcs" if pack > 1 else "1", 590, y, BLACK, small)
        draw_text(f"Rs.{each_sell:.0f}" if each_sell.is_integer() else f"Rs.{each_sell:.2f}", 670, y, GREEN, small)
        draw_text(str(p[5]), 755, y, BLUE if p[5] > 0 else GRAY, small)
        draw_text(unit_str, 825, y, BLACK, small)

    draw_text(
        f"Showing {scroll + 1}-{min(scroll + len(visible), len(rows))} of {len(rows)} | Use UP/DOWN or scroll wheel.",
        250, 532, GRAY, small
    )


def purchase_page():
    draw_text("Purchase New Stock", 250, 30, BLACK, heading)

    bundle_btn = button(
        "Mode: Bundle / Pack", 280, 78, 175, 38,
        BLUE if purchase_mode == "Bundle" else DARK_BTN
    )
    single_btn = button(
        "Mode: Single Unit", 470, 78, 165, 38,
        TEAL if purchase_mode == "Single" else DARK_BTN
    )

    b1 = input_box("Product Name (e.g. Cake, Milk, Biscuits)", fields["purchase_product"], 280, 128, 355, active_field == "purchase_product")
    b2 = input_box(
        f"Quantity ({'Bundles' if purchase_mode == 'Bundle' else 'Single Units'})",
        fields["quantity"], 280, 218, 355, active_field == "quantity"
    )
    b3 = input_box(
        f"Purchase Cost Per {'Bundle' if purchase_mode == 'Bundle' else 'Unit'} (Rs.)",
        fields["cost"], 280, 308, 355, active_field == "cost"
    )

    matched = find_product_by_name(fields["purchase_product"])
    if matched:
        pack = get_pack_size(matched[1])
        u_prof = matched[4] - matched[3]
        draw_text(
            f"{matched[1]}: In Shop = {fmt_qty(matched[5], matched[1])} | Bundle = {pack} pcs | Each Sell = Rs.{matched[4]:.2f} | Profit/unit = Rs.{u_prof:.2f}",
            280, 392, BLUE, small
        )

    btn = button("Confirm Purchase", 280, 435, 220, 48, GREEN)
    return btn, bundle_btn, single_btn, {"purchase_product": b1, "quantity": b2, "cost": b3}


def sales_page():
    draw_text("Shop Counter Billing (Sell Single Units or Any Quantity)", 250, 30, BLACK, heading)

    b1 = input_box("Product Name (e.g. Cake, Milk, Biscuits)", fields["sale_product"], 260, 95, 340, active_field == "sale_product")
    b2 = input_box("Quantity to Sell (e.g. 1)", fields["sale_qty"], 630, 95, 190, active_field == "sale_qty")

    matched = find_product_by_name(fields["sale_product"])
    if matched:
        pack = get_pack_size(matched[1])
        bundle_info = f"  |  (Bundle = {pack} pcs @ Rs.{matched[4] * pack:.0f})" if pack > 1 else ""
        draw_text(
            f"{matched[1]}  |  Price per {get_unit(matched[1])}: Rs.{matched[4]:.2f}  |  In Shop: {fmt_qty(matched[5], matched[1])}{bundle_info}",
            260, 175, BLUE, small
        )
    else:
        draw_text(
            "Type a product name (e.g. Cake -> Rs.10 each, Milk -> Rs.134/kg) to see price & stock.",
            260, 175, GRAY, small
        )

    add_btn = button("Add to Cart", 260, 215, 150, 45, BLUE)
    clear_btn = button("Clear Cart", 430, 215, 140, 45, RED)
    bill_btn = button("Generate Bill", 590, 215, 180, 45, GREEN)

    draw_text("Cart Items", 260, 285, BLUE)

    total = 0
    for i, item in enumerate(cart[:8]):
        amount = item["qty"] * item["sell"]
        total += amount
        q_str = fmt_qty(item["qty"], item["name"])
        draw_text(
            f"{item['name']:<18} {q_str:<12} @ Rs.{item['sell']:.2f} = Rs. {amount:.2f}",
            260, 320 + i * 26, BLACK, small
        )

    draw_text(f"TOTAL: Rs. {total:.2f}", 670, 330, GREEN, heading)

    return add_btn, clear_btn, bill_btn, {"sale_product": b1, "sale_qty": b2}


def reports_page():
    draw_text("Business Reports", 250, 30, BLACK, heading)

    daily_btn = button("Daily Report", 260, 95, 150, 45)
    weekly_btn = button("Weekly Report", 430, 95, 170, 45)
    monthly_btn = button("Monthly Report", 620, 95, 180, 45)
    export_btn = button("Export CSV", 820, 95, 150, 45, GREEN)

    return daily_btn, weekly_btn, monthly_btn, export_btn


def show_report():
    if not selected_report:
        draw_text("Select a report above.", 260, 185)
        return

    r = get_report(selected_report)

    summary = [
        (f"{selected_report} Report", 155, BLACK),
        (f"Total Bills: {r['bills']}   |   Sales Revenue: Rs. {r['revenue']:.2f}   |   Gross Profit: Rs. {r['profit']:.2f}", 180, GREEN),
        (f"Purchase Spending: Rs. {r['purchase_amount']:.2f}   |   Cost of Sold: Rs. {r['cost']:.2f}", 204, BLACK),
    ]
    for text, y_pos, col in summary:
        draw_text(text, 260, y_pos, col, small)

    pygame.draw.rect(screen, (215, 225, 238), (255, 236, 720, 24), border_radius=4)
    draw_text("Product", 260, 240, BLUE, small)
    draw_text("Purchased", 430, 240, BLUE, small)
    draw_text("Sold", 560, 240, BLUE, small)
    draw_text("Diff", 660, 240, BLUE, small)
    draw_text("In Shop", 750, 240, BLUE, small)

    for i, (name, bought, sold, shop_stock) in enumerate(r["comparison"][:11]):
        y = 266 + i * 23
        if i % 2 == 1:
            pygame.draw.rect(screen, ROW_ALT, (255, y - 2, 720, 21))

        draw_text(name, 260, y, BLACK, small)
        draw_text(fmt_qty(bought, name), 430, y, BLACK, small)
        draw_text(fmt_qty(sold, name), 560, y, BLACK, small)
        draw_text(fmt_qty(bought - sold, name), 660, y, BLACK, small)
        draw_text(fmt_qty(shop_stock, name), 750, y, GREEN if shop_stock > 0 else GRAY, small)


def invoice_page():
    draw_text("Final Customer Bill", 250, 30, BLACK, heading)

    if not last_invoice:
        draw_text("No bill generated yet. Go to Sell Products and click Generate Bill.", 270, 120, GRAY, small)
        return None

    for i, line in enumerate(last_invoice):
        draw_text(line, 270, 95 + i * 25, BLACK, small)

    return button("Save Bill (.txt)", 270, 520, 190, 45, GREEN)


# ---------------- MAIN LOOP ----------------

setup_database()

purchase_button = None
bundle_mode_btn = None
single_mode_btn = None
add_button = None
clear_button = None
bill_button = None
daily_button = None
weekly_button = None
monthly_button = None
export_button = None
save_inv_button = None
input_rects = {}

running = True

while running:
    win_w, win_h = screen.get_size()
    screen.fill(LIGHT)
    draw_sidebar(win_h)
    input_rects = {}

    if page == "Dashboard":
        dashboard()
    elif page == "Products":
        products_page()
    elif page == "Purchase Stock":
        purchase_button, bundle_mode_btn, single_mode_btn, input_rects = purchase_page()
    elif page == "Sell Products":
        add_button, clear_button, bill_button, input_rects = sales_page()
    elif page == "Reports":
        daily_button, weekly_button, monthly_button, export_button = reports_page()
        show_report()
    elif page == "Invoice":
        save_inv_button = invoice_page()

    draw_status_bar(message, win_w, win_h)
    pygame.display.flip()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.VIDEORESIZE:
            screen = pygame.display.set_mode((max(940, event.w), max(640, event.h)), pygame.RESIZABLE)

        elif event.type == pygame.MOUSEWHEEL and page == "Products":
            max_scroll = max(0, len(get_products()) - 18)
            scroll = max(0, min(scroll - event.y * 3, max_scroll))

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            clicked_sidebar = False

            for name, rect in buttons.items():
                if rect.collidepoint(pos):
                    page = name
                    active_field = None
                    message = f"Switched to {name}"
                    clicked_sidebar = True
                    break

            if not clicked_sidebar:
                if page == "Purchase Stock":
                    if bundle_mode_btn and bundle_mode_btn.collidepoint(pos):
                        purchase_mode = "Bundle"
                        message = "Purchase mode set to Bundle/Pack"
                    elif single_mode_btn and single_mode_btn.collidepoint(pos):
                        purchase_mode = "Single"
                        message = "Purchase mode set to Single Unit"
                    elif purchase_button and purchase_button.collidepoint(pos):
                        message = purchase_stock()
                    else:
                        active_field = None
                        for fname, rect in input_rects.items():
                            if rect.collidepoint(pos):
                                active_field = fname
                                break

                elif page == "Sell Products":
                    if add_button and add_button.collidepoint(pos):
                        message = add_to_cart()
                    elif clear_button and clear_button.collidepoint(pos):
                        message = clear_cart()
                    elif bill_button and bill_button.collidepoint(pos):
                        if not cart and fields["sale_product"].strip() and fields["sale_qty"].strip():
                            add_msg = add_to_cart()
                            if not cart:
                                message = add_msg
                            else:
                                message = checkout()
                        else:
                            message = checkout()

                        if message == "Bill generated successfully!":
                            page = "Invoice"
                    else:
                        active_field = None
                        for fname, rect in input_rects.items():
                            if rect.collidepoint(pos):
                                active_field = fname
                                break

                elif page == "Reports":
                    if daily_button and daily_button.collidepoint(pos):
                        selected_report = "Daily"
                        message = "Showing Daily Report"
                    elif weekly_button and weekly_button.collidepoint(pos):
                        selected_report = "Weekly"
                        message = "Showing Weekly Report"
                    elif monthly_button and monthly_button.collidepoint(pos):
                        selected_report = "Monthly"
                        message = "Showing Monthly Report"
                    elif export_button and export_button.collidepoint(pos):
                        if selected_report:
                            message = export_report_csv(selected_report)
                        else:
                            message = "Select a report first!"

                elif page == "Invoice":
                    if save_inv_button and save_inv_button.collidepoint(pos):
                        message = save_invoice_txt()

        elif event.type == pygame.KEYDOWN:
            if page == "Products":
                max_scroll = max(0, len(get_products()) - 18)
                if event.key == pygame.K_DOWN:
                    scroll = min(scroll + 1, max_scroll)
                elif event.key == pygame.K_UP:
                    scroll = max(scroll - 1, 0)

            if active_field:
                if event.key == pygame.K_BACKSPACE:
                    fields[active_field] = fields[active_field][:-1]
                elif event.key == pygame.K_RETURN:
                    if page == "Sell Products":
                        message = add_to_cart()
                    elif page == "Purchase Stock":
                        message = purchase_stock()
                    active_field = None
                elif event.unicode.isprintable():
                    fields[active_field] += event.unicode

    clock.tick(60)

pygame.quit()
