CREATE TABLE roles (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code VARCHAR(30) NOT NULL UNIQUE,
    name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE users (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    login VARCHAR(50) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    role_id INT NOT NULL REFERENCES roles(id),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE categories (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    parent_id INT REFERENCES categories(id),

    CHECK (id <> parent_id)
);

CREATE TABLE units (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    short_name VARCHAR(15) NOT NULL UNIQUE,
    full_name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE products (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    article VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    category_id INT NOT NULL REFERENCES categories(id),
    unit_id INT NOT NULL REFERENCES units(id),
    barcode VARCHAR(50) UNIQUE,
    purchase_price NUMERIC(14, 2) NOT NULL DEFAULT 0,
    wholesale_price NUMERIC(14, 2) NOT NULL DEFAULT 0,
    vat_rate NUMERIC(5,2) NOT NULL DEFAULT 0,
    is_archived BOOLEAN NOT NULL DEFAULT FALSE,

    CHECK (purchase_price >= 0),
    CHECK (wholesale_price >= 0),
    CHECK (vat_rate BETWEEN 0 AND 100),
    CHECK (min_stock >= 0)
);

CREATE TABLE warehouses (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    address VARCHAR(255) NOT NULL,
    responsible_id INT REFERENCES users(id)
);

CREATE TABLE counterparties (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    inn VARCHAR(12) NOT NULL,
    kpp VARCHAR(9),
    address VARCHAR(255),
    phone VARCHAR(25),
    email VARCHAR(255),
    is_supplier BOOLEAN NOT NULL DEFAULT FALSE,
    is_customer BOOLEAN NOT NULL DEFAULT FALSE,

    CHECK (is_supplier OR is_customer),
    CHECK (inn ~ "^([0-9]{10}|[0-9]{12})$"),
    CHECK (kpp IS NULL OR kpp ~ "^[0-9]{9}$")
)

CREATE TABLE documents (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    type VARCHAR(20) NOT NULL UNIQUE,
    number VARCHAR(30) NOT NULL UNIQUE,
    document_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    counterparty_id INTEGER REFERENCES counterparties(id),
    source_warehouse_id INTEGER REFERENCES warehouses(id),
    destination_warehouse_id INTEGER REFERENCES warehouses(id),
    status VARCHAR(20) NOT NULL DEFAULT "draft",
    author_id INTEGER NOT NULL REFERENCES users(id),
    approved_by INTEGER REFERENCES users(id),
    related_document_id INTEGER REFERENCES documents(id),
    supplier_number VARCHAR(50),
    supplier_date DATE,
    reason TEXT,
    comment TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    posted_at TIMESTAMP,

    CHECK (type IN (
        "receipt",
        "shipment",
        "order",
        "transfer",
        "write_off",
        "inventory",
        "surplus"
    )),
    CHECK (status IN (
        "draft",
        "approved",
        "posted",
        "cancelled"
    )),
    CHECK (source_warehouse_id <> destination_warehouse_id),
    CHECK (id <> related_document_id)
);

CREATE TABLE document_items (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    document_id INT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity NUMERIC(14, 3) NOT NULL,
    price NUMERIC(14, 2) NOT NULL DEFAULT 0,
    vat_rate NUMERIC(5, 2) NOT NULL DEFAULT 0,
    actual_quantity NUMERIC(14, 3),
    amount NUMERIC(26, 2) GENERATED ALWAYS AS (ROUND(quantity * price, 2)) STORED,

    UNIQUE (document_id, product_id),
    
    CHECK (quantity >= 0),
    CHECK (price >= 0),
    CHECK (vat_rate BETWEEN 0 AND 100),
    CHECK (actual_quantity >= 0)
);

CREATE TABLE stock (
    warehouse_id INT NOT NULL REFERENCES warehouses(id),
    product_id INT NOT NULL REFERENCES products(id),
    quantity NUMERIC(14, 3) NOT NULL DEFAULT 0,
    reserved NUMERIC(14, 3) NOT NULL DEFAULT 0,
    average_cost NUMERIC(14, 4) NOT NULL DEFAULT 0,

    PRIMARY KEY (warehouse_id, product_id),

    CHECK (quantity >= 0),
    CHECK (reserved >= 0),
    CHECK (reserved <= quantity),
    CHECK (average_cost >= 0)
);

CREATE TABLE stock_movements (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    document_id INT NOT NULL REFERENCES documents(id),
    warehouse_id INT NOT NULL REFERENCES warehouses(id),
    product_id INT NULL REFERENCES products(id),
    quantity NUMERIC(14, 3) NOT NULL DEFAULT 0,
    reserved_change NUMERIC(14, 3) NOT NULL DEFAULT 0,
    unit_cost NUMERIC(14, 4) NOT NULL DEFAULT 0,
    movement_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CHECK (quantity <> 0 OR reserved_change <> 0),
    CHECK (unit_cost >= 0)
);

CREATE TABLE audit_log (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id),
    action VARCHAR(30), NOT NULL,
    entity_type VARCHAR(50) NOT NULL,
    entity_id INT NOT NULL,
    description TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);