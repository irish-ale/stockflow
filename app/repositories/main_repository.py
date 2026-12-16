from datetime import date

import psycopg


class MainRepository:
    def __init__(self, conn: psycopg.Connection) -> None:
        self.conn = conn

    def check_user(self, user_id: int, role_code: str) -> None:
        with self.conn.cursor() as cursor:
            cursor.execute("""SELECT 1 FROM public.users u
                JOIN public.roles r ON r.id = u.role_id
                WHERE u.id = %s AND r.code = %s AND u.is_active""", (user_id, role_code))

            if cursor.fetchone() is None:
                raise PermissionError("Права пользователя изменились. Войдите в систему заново.")

    def get_warehouses(self) -> list:
        with self.conn.cursor() as cursor:
            cursor.execute("SELECT id, name FROM public.warehouses ORDER BY name")
            return cursor.fetchall()

    def get_categories(self) -> list:
        with self.conn.cursor() as cursor:
            cursor.execute("SELECT id, name FROM public.categories ORDER BY name")
            return cursor.fetchall()

    def get_stock(self, warehouse_id: int | None) -> list:
        with self.conn.cursor() as cursor:
            cursor.execute("""SELECT p.article, p.name, u.short_name, COALESCE(s.quantity, 0.000),
                COALESCE(s.reserved, 0.000), COALESCE(s.quantity - s.reserved, 0.000),
                p.min_stock, p.wholesale_price, p.category_id
                FROM public.products p
                JOIN public.units u ON u.id = p.unit_id
                LEFT JOIN (
                    SELECT product_id, SUM(quantity) AS quantity, SUM(reserved) AS reserved
                    FROM public.stock WHERE warehouse_id = COALESCE(%s, warehouse_id)
                    GROUP BY product_id
                ) s ON s.product_id = p.id
                WHERE NOT p.is_archived OR s.quantity > 0
                ORDER BY p.article""", (warehouse_id,))

            return cursor.fetchall()

    def get_turnover(self, warehouse_id: int | None, start: date, end: date) -> list:
        with self.conn.cursor() as cursor:
            cursor.execute("""SELECT p.article, p.name, u.short_name,
                SUM(CASE WHEN m.movement_date < %s THEN m.quantity ELSE 0.000 END),
                SUM(CASE WHEN m.movement_date >= %s AND m.quantity > 0 THEN m.quantity ELSE 0.000 END),
                SUM(CASE WHEN m.movement_date >= %s AND m.quantity < 0 THEN -m.quantity ELSE 0.000 END),
                SUM(m.quantity), p.category_id
                FROM public.stock_movements m
                JOIN public.products p ON p.id = m.product_id
                JOIN public.units u ON u.id = p.unit_id
                WHERE m.warehouse_id = COALESCE(%s, m.warehouse_id) AND m.movement_date < %s::date + 1
                GROUP BY p.id, u.short_name ORDER BY p.article""", (start, start, start, warehouse_id, end))

            return cursor.fetchall()

    def get_balance(self, warehouse_id: int | None, end: date) -> list:
        with self.conn.cursor() as cursor:
            cursor.execute("""SELECT p.article, p.name, u.short_name, SUM(m.quantity),
                SUM(m.reserved_change), SUM(m.quantity - m.reserved_change), p.category_id
                FROM public.stock_movements m
                JOIN public.products p ON p.id = m.product_id
                JOIN public.units u ON u.id = p.unit_id
                WHERE m.warehouse_id = COALESCE(%s, m.warehouse_id) AND m.movement_date < %s::date + 1
                GROUP BY p.id, u.short_name ORDER BY p.article""", (warehouse_id, end))

            return cursor.fetchall()

    def get_sales(self, warehouse_id: int | None, start: date, end: date) -> list:
        with self.conn.cursor() as cursor:
            cursor.execute("""SELECT c.name, p.article, p.name, u.short_name,
                SUM(i.quantity), SUM(i.amount), p.category_id
                FROM public.documents d JOIN public.document_items i ON i.document_id = d.id
                JOIN public.products p ON p.id = i.product_id
                JOIN public.units u ON u.id = p.unit_id
                JOIN public.counterparties c ON c.id = d.counterparty_id
                WHERE d.type = 'shipment' AND d.status = 'posted' AND d.source_warehouse_id = COALESCE(%s, d.source_warehouse_id)
                AND d.document_date >= %s AND d.document_date < %s::date + 1
                GROUP BY c.id, p.id, u.short_name ORDER BY c.name, p.article""", (warehouse_id, start, end))

            return cursor.fetchall()

    def get_invoice(self, document_type: str, number: str) -> list:
        with self.conn.cursor() as cursor:
            cursor.execute("""SELECT p.article, p.name, u.short_name, i.quantity, i.price, i.vat_rate,
                ROUND(i.amount * i.vat_rate / (100 + i.vat_rate), 2), i.amount
                FROM public.documents d JOIN public.document_items i ON i.document_id = d.id
                JOIN public.products p ON p.id = i.product_id
                JOIN public.units u ON u.id = p.unit_id
                WHERE d.type = %s AND d.number = %s ORDER BY i.id""", (document_type, number))

            return cursor.fetchall()

    def get_documents(self, document_type: str) -> list:
        with self.conn.cursor() as cursor:
            cursor.execute("""SELECT d.number, d.document_date, c.name, src.name, dst.name,
                CASE d.status WHEN 'draft' THEN 'Черновик' WHEN 'approved' THEN 'Утверждён'
                WHEN 'posted' THEN 'Проведён' WHEN 'cancelled' THEN 'Отменён' END, d.id
                FROM public.documents d
                LEFT JOIN public.counterparties c ON c.id = d.counterparty_id
                LEFT JOIN public.warehouses src ON src.id = d.source_warehouse_id
                LEFT JOIN public.warehouses dst ON dst.id = d.destination_warehouse_id
                WHERE d.type = %s ORDER BY d.document_date DESC""", (document_type,))

            return cursor.fetchall()

    def get_directory(self, section: str) -> list:
        with self.conn.cursor() as cursor:
            if section == "users":
                cursor.execute("""SELECT u.login, u.full_name, r.name, u.is_active, u.created_at, u.id
                    FROM public.users u JOIN public.roles r ON r.id = u.role_id ORDER BY u.login""")

            elif section == "warehouses":
                cursor.execute("""SELECT w.name, w.address, u.full_name, w.id FROM public.warehouses w
                    LEFT JOIN public.users u ON u.id = w.responsible_id ORDER BY w.name""")

            elif section == "units":
                cursor.execute("SELECT short_name, full_name, id FROM public.units ORDER BY full_name")

            elif section == "categories":
                cursor.execute("""SELECT c.name, parent.name, c.id FROM public.categories c
                    LEFT JOIN public.categories parent ON parent.id = c.parent_id ORDER BY c.name""")

            elif section == "products":
                cursor.execute("""SELECT p.article, p.name, c.name, u.short_name, p.purchase_price,
                    p.wholesale_price, p.vat_rate, p.min_stock, p.is_archived, p.id
                    FROM public.products p JOIN public.categories c ON c.id = p.category_id
                    JOIN public.units u ON u.id = p.unit_id ORDER BY p.article""")

            elif section in ("suppliers", "customers"):
                cursor.execute("""SELECT name, inn, kpp, address, phone, email, id FROM public.counterparties
                    WHERE (is_supplier AND %s) OR (is_customer AND %s) ORDER BY name""",
                    (section == "suppliers", section == "customers"))

            elif section == "audit_log":
                cursor.execute("""SELECT a.created_at, u.full_name, a.action, a.entity_type, a.entity_id, a.description
                    FROM public.audit_log a JOIN public.users u ON u.id = a.user_id ORDER BY a.created_at DESC""")

            else:
                raise ValueError("Неизвестный раздел")

            return cursor.fetchall()
