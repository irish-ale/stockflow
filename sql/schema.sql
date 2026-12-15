SET client_encoding = 'UTF8';
BEGIN;

/* Роли юзеров */
CREATE TABLE roles (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    code VARCHAR(30) NOT NULL UNIQUE, /* системное имя роли */
    name VARCHAR(100) NOT NULL UNIQUE
);

/* Пользователи */
CREATE TABLE users (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    login VARCHAR(50) NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name VARCHAR(150) NOT NULL, /* ФИО */
    role_id INT NOT NULL REFERENCES roles(id),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

/* Категории товаров */
CREATE TABLE categories (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    parent_id INT REFERENCES categories(id),

    CHECK (id <> parent_id) /* очевидно что категория не может наследовать саму себя */
);

/* Единицы измерения */
CREATE TABLE units (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    short_name VARCHAR(15) NOT NULL UNIQUE, /* по типу 'кг' 'мг' */
    full_name VARCHAR(50) NOT NULL UNIQUE
);

/* Товары */
CREATE TABLE products (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    article VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(255) NOT NULL,
    category_id INT NOT NULL REFERENCES categories(id),
    unit_id INT NOT NULL REFERENCES units(id),
    barcode VARCHAR(50) UNIQUE,
    purchase_price NUMERIC(14, 2) NOT NULL DEFAULT 0, /* закупочная цена */
    wholesale_price NUMERIC(14, 2) NOT NULL DEFAULT 0, /* оптовая цена продажи */
    vat_rate NUMERIC(5,2) NOT NULL DEFAULT 0, /* НДС */
    min_stock NUMERIC(14, 3) NOT NULL DEFAULT 0, /* минимально допустимый остаток */
    is_archived BOOLEAN NOT NULL DEFAULT FALSE,

    CHECK (purchase_price >= 0), /* закупочная цена не будет отрицательной */
    CHECK (wholesale_price >= 0), /* оптовая цена тож не будет меньше 0 */
    CHECK (vat_rate BETWEEN 0 AND 100),
    CHECK (min_stock >= 0) /* минимальный остаток не должен быть меньше 0 */
);

/* Склады */
CREATE TABLE warehouses (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    address VARCHAR(255) NOT NULL,
    responsible_id INT REFERENCES users(id) /* ссылка на кладовщика */
);

/* Контрагенты */
CREATE TABLE counterparties (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    inn VARCHAR(12) NOT NULL, /* идентификационный номер налогоплательщика */
    kpp VARCHAR(9), /* код причины постановки на учёт */
    address VARCHAR(255),
    phone VARCHAR(25),
    email VARCHAR(255),
    is_supplier BOOLEAN NOT NULL DEFAULT FALSE, /* является ли поставщиком */
    is_customer BOOLEAN NOT NULL DEFAULT FALSE, /* является ли покупателем */

    CHECK (is_supplier OR is_customer),
    CHECK (inn ~ '^([0-9]{10}|[0-9]{12})$'), /* инн либо из 10, либо из 12 цифр */
    CHECK (kpp IS NULL OR kpp ~ '^[0-9]{9}$') /* кпп должен 9 цифр быть если вообще есть */
);

CREATE TABLE documents (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    type VARCHAR(20) NOT NULL,
    number VARCHAR(30) NOT NULL,
    document_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    counterparty_id INT REFERENCES counterparties(id),
    source_warehouse_id INT REFERENCES warehouses(id), /* склад отправитель */
    destination_warehouse_id INT REFERENCES warehouses(id), /* склад получатель */
    status VARCHAR(20) NOT NULL DEFAULT 'draft',
    author_id INT NOT NULL REFERENCES users(id),
    approved_by INT REFERENCES users(id),
    related_document_id INT REFERENCES documents(id), /* документ, на основании которого создано */
    supplier_number VARCHAR(50), /* номер документа поставщика */
    supplier_date DATE, /* дата документа поставщика */
    reason TEXT, /* причина списания */
    comment TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    posted_at TIMESTAMP,

    UNIQUE (type, number),

    CHECK (type IN (
        'receipt', /* приходная накладная */
        'shipment', /* расходная накладная */
        'purchase_order', /* заказ поставщику */
        'order', /* заказ покупателя */
        'transfer', /* акт перемещения */
        'write_off', /* акт списание */
        'inventory', /* инвентаризация */
        'surplus' /* оприходование излишков */
    )),
    CHECK (status IN (
        'draft', /* черновик */
        'approved', /* утвержден */
        'posted', /* проведен */
        'cancelled' /* отменен */
    )),
    CHECK (source_warehouse_id <> destination_warehouse_id),
    CHECK (id <> related_document_id)
);

/* Строки документов */
CREATE TABLE document_items (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    document_id INT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    product_id INT NOT NULL REFERENCES products(id),
    quantity NUMERIC(14, 3) NOT NULL,
    price NUMERIC(14, 2) NOT NULL DEFAULT 0,
    vat_rate NUMERIC(5, 2) NOT NULL DEFAULT 0, /* НДС на момент оформления дока */
    actual_quantity NUMERIC(14, 3), /* фактическое количество товара при инвенте */
    amount NUMERIC(30, 2) GENERATED ALWAYS AS (ROUND(quantity * price, 2)) STORED, /* итоговая стоимость */

    UNIQUE (document_id, product_id),
    
    CHECK (quantity >= 0),
    CHECK (price >= 0),
    CHECK (vat_rate BETWEEN 0 AND 100),
    CHECK (actual_quantity >= 0)
);

/* Остатки товара */
CREATE TABLE stock (
    warehouse_id INT NOT NULL REFERENCES warehouses(id),
    product_id INT NOT NULL REFERENCES products(id),
    quantity NUMERIC(14, 3) NOT NULL DEFAULT 0, /* общее количество на складе */
    reserved NUMERIC(14, 3) NOT NULL DEFAULT 0, /* количество зарезервированного под заказы */
    average_cost NUMERIC(14, 4) NOT NULL DEFAULT 0, /* средний себес единицы */

    PRIMARY KEY (warehouse_id, product_id),

    CHECK (quantity >= 0),
    CHECK (reserved >= 0),
    CHECK (reserved <= quantity),
    CHECK (average_cost >= 0)
);

/* Движения товара */
CREATE TABLE stock_movements (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    document_id INT NOT NULL REFERENCES documents(id),
    warehouse_id INT NOT NULL REFERENCES warehouses(id),
    product_id INT NOT NULL REFERENCES products(id),
    quantity NUMERIC(14, 3) NOT NULL DEFAULT 0, /* изменение количества товара */
    reserved_change NUMERIC(14, 3) NOT NULL DEFAULT 0, /* изменение количества зарезервированного товара */
    previous_cost NUMERIC(14, 4),
    reversed_id INT UNIQUE REFERENCES stock_movements(id),
    unit_cost NUMERIC(14, 4) NOT NULL DEFAULT 0, /* себес на момент движения */
    movement_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CHECK (quantity <> 0 OR reserved_change <> 0), /* либо количество товара либо резерва должны меняться */
    CHECK (unit_cost >= 0)
);

/* Журнал операций */
CREATE TABLE audit_log (
    id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id INT NOT NULL REFERENCES users(id),
    action VARCHAR(30) NOT NULL,
    entity_type VARCHAR(50) NOT NULL, /* тип сущности над которой действие */
    entity_id INT NOT NULL, /* сама сущность над которой действие */
    description TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

/* Категории */
CREATE INDEX idx_categories_parent_id ON categories(parent_id);

/* Товары */
CREATE INDEX idx_products_category_id ON products(category_id);

/* Документы */
CREATE INDEX idx_documents_date ON documents(document_date);

CREATE INDEX idx_documents_counterparty_id ON documents(counterparty_id);

CREATE INDEX idx_documents_source_warehouse_id ON documents(source_warehouse_id);

CREATE INDEX idx_documents_destination_warehouse_id ON documents(destination_warehouse_id);

/* Строки документов */
CREATE INDEX idx_document_items_product_id ON document_items(product_id);

/* Остатки товаров */
CREATE INDEX idx_stock_product_id ON stock(product_id);

/* Движения товаров */
CREATE INDEX idx_stock_movements_document_id ON stock_movements(document_id);

CREATE INDEX idx_stock_movements_warehouse_product_date ON stock_movements(warehouse_id, product_id, movement_date);

CREATE INDEX idx_stock_movements_date ON stock_movements(movement_date);

/* Журнал операций */
CREATE INDEX idx_audit_log_user_id ON audit_log(user_id);

CREATE INDEX idx_audit_log_created_at ON audit_log(created_at);

COMMIT;
