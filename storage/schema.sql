-- ITEMS
CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    cost_price REAL NOT NULL,
    sales_price REAL NOT NULL,
    stock INTEGER NOT NULL,
    gst_percentage REAL NOT NULL
);

-- CUSTOMERS
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    balance REAL NOT NULL DEFAULT 0
);

-- BILLS
CREATE TABLE IF NOT EXISTS bills (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    total REAL NOT NULL,
    gst REAL NOT NULL,
    grand_total REAL NOT NULL,
    created_at TEXT NOT NULL,
    edited_at TEXT,
    FOREIGN KEY(customer_id) REFERENCES customers(id)
);

-- BILL ITEMS
CREATE TABLE IF NOT EXISTS bill_items (
    bill_id INTEGER,
    item_id INTEGER,
    quantity INTEGER,
    unit_price REAL,
    gst_percent REAL,
    total REAL,
    PRIMARY KEY (bill_id, item_id),
    FOREIGN KEY(bill_id) REFERENCES bills(id),
    FOREIGN KEY(item_id) REFERENCES items(id)
);

-- PAYMENTS
CREATE TABLE IF NOT EXISTS payments (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    method TEXT NOT NULL,
    note TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY(customer_id) REFERENCES customers(id)
);

-- SUPPLIERS (VENDORS)
CREATE TABLE IF NOT EXISTS suppliers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    balance REAL NOT NULL DEFAULT 0,
    contact TEXT,
    created_at TEXT NOT NULL
);
