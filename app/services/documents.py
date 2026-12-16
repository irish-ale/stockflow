from datetime import datetime

from app.services.main_service import DOCUMENTS
from app.services.operations import Operations


class Documents(Operations):
    def inventory(self, cur, warehouse):
        cur.execute("""SELECT p.id AS product_id, COALESCE(s.quantity,0) AS quantity,
            COALESCE(s.average_cost,p.purchase_price) AS price, p.vat_rate
            FROM products p LEFT JOIN stock s ON p.id=s.product_id AND s.warehouse_id=%s
            WHERE NOT p.is_archived OR s.quantity>0 ORDER BY p.article""", (warehouse,))
        return cur.fetchall()

    def items(self, cur, key):
        cur.execute("""SELECT product_id, quantity, price, vat_rate, actual_quantity
            FROM document_items WHERE document_id=%s ORDER BY id""", (key,))
        return cur.fetchall()

    def remaining_items(self, cur, key):
        cur.execute("""SELECT i.product_id, i.price, i.vat_rate, i.quantity - COALESCE((
            SELECT SUM(x.quantity) FROM document_items x JOIN documents d ON d.id=x.document_id
            WHERE d.related_document_id=%s AND d.status='posted' AND x.product_id=i.product_id
            ),0) AS quantity FROM document_items i WHERE i.document_id=%s ORDER BY i.id""", (key, key))
        rows = []
        for row in cur.fetchall():
            if row["quantity"] > 0:
                rows.append(row)
        return rows

    def add_items(self, cur, key, rows):
        for row in rows:
            cur.execute("""INSERT INTO document_items(document_id, product_id, quantity, price, vat_rate, actual_quantity)
                VALUES (%s,%s,%s,%s,%s,%s)""", (key, row["product_id"], row["quantity"], row["price"],
                row["vat_rate"], row.get("actual_quantity")))

    def validate(self, cur, data, rows):
        kind = self.section
        if not data["number"].strip() or not rows:
            raise ValueError("Введите номер документа и добавьте товары.")
        source = data.get("source_warehouse_id")
        dest = data.get("destination_warehouse_id")
        if kind in ("receipt", "purchase_order", "transfer", "surplus") and not dest:
            raise ValueError("Укажите склад-получатель.")
        if kind not in ("receipt", "purchase_order", "surplus") and not source:
            raise ValueError("Укажите склад.")
        if kind == "transfer" and source == dest:
            raise ValueError("Склады должны различаться.")
        if kind == "write_off" and not data.get("reason"):
            raise ValueError("Введите причину списания.")
        if kind == "receipt" and not (data.get("supplier_number") and data.get("supplier_date")):
            raise ValueError("Укажите номер и дату документа поставщика.")
        if kind in ("receipt", "purchase_order", "shipment", "order"):
            cur.execute("SELECT is_supplier, is_customer FROM counterparties WHERE id=%s", (data.get("counterparty_id"),))
            company = cur.fetchone()
            field = "is_supplier" if kind in ("receipt", "purchase_order") else "is_customer"
            if not company or not company[field]:
                raise ValueError("Выберите соответствующего контрагента.")

        seen = set()
        for row in rows:
            product = row["product_id"]
            if not product or product in seen:
                raise ValueError("Выберите товар. Повторяющиеся позиции не допускаются.")
            seen.add(product)
            if row["price"] < 0 or not 0 <= row["vat_rate"] <= 100:
                raise ValueError("Проверьте цену и ставку НДС.")
            if kind == "inventory":
                if row.get("actual_quantity") is None or row["actual_quantity"] < 0:
                    raise ValueError("Укажите фактическое количество.")
            elif row["quantity"] <= 0:
                raise ValueError("Количество должно быть положительным.")

        if kind == "inventory":
            current = self.inventory(cur, source)
            amounts = {}
            for item in current:
                amounts[item["product_id"]] = item["quantity"]
            if set(amounts) != seen:
                raise ValueError("Состав описи изменился. Заполните её заново.")
            for row in rows:
                if amounts[row["product_id"]] != row["quantity"]:
                    raise ValueError("Остатки изменились. Обновите опись.")

        related = data.get("related_document_id")
        if related:
            expected = "order" if kind == "shipment" else "purchase_order"
            cur.execute("""SELECT * FROM documents WHERE id=%s AND type=%s AND status='posted'""", (related, expected))
            order = cur.fetchone()
            if not order or order["counterparty_id"] != data.get("counterparty_id"):
                raise ValueError("Проверьте заказ и контрагента.")
            if order["source_warehouse_id"] != source or order["destination_warehouse_id"] != dest:
                raise ValueError("Склад должен соответствовать заказу.")
            remaining = {}
            for item in self.remaining_items(cur, related):
                remaining[item["product_id"]] = item["quantity"]
            for row in rows:
                if row["quantity"] > remaining.get(row["product_id"], 0):
                    raise ValueError("Количество превышает остаток по заказу.")

    def save_document(self, data, rows, key=None, version=None):
        if not self.can_edit() or self.section not in DOCUMENTS:
            raise PermissionError("Нет прав на оформление документа.")
        with self.session(True) as cur:
            if key:
                old = self.record(cur, key)
                if old["status"] != "draft" or version != old["version"]:
                    raise ValueError("Документ изменён или уже проведён.")
            self.validate(cur, data, rows)
            values: dict = {"type": self.section}
            if not key:
                values["author_id"] = self.user.id
            for field in ("number", "document_date", "counterparty_id", "source_warehouse_id",
                          "destination_warehouse_id", "supplier_number", "supplier_date",
                          "reason", "comment", "related_document_id"):
                values[field] = data.get(field)

            result = self.save(cur, values, key)
            cur.execute("DELETE FROM document_items WHERE document_id=%s", (result,))
            self.add_items(cur, result, rows)
            self.log(cur, "Изменение" if key else "Создание", result, data["number"])
            return result, self.record(cur, result)["version"]

    def move(self, cur, key, warehouse, product, quantity, reserved=0, price=0):
        cur.execute("""SELECT quantity, reserved, average_cost FROM stock
            WHERE warehouse_id=%s AND product_id=%s""", (warehouse, product))
        stock = cur.fetchone() or {"quantity": 0, "reserved": 0, "average_cost": 0}
        total = stock["quantity"] + quantity
        booked = stock["reserved"] + reserved
        if booked < 0 or total < booked:
            raise ValueError(f"Недостаточно свободного остатка или резерва. Код товара: {product}.")

        old_cost = stock["average_cost"]
        cost = old_cost
        average = old_cost if total else 0
        if quantity > 0:
            cost = price
            average = (stock["quantity"] * old_cost + quantity * price) / total

        cur.execute("""INSERT INTO stock (warehouse_id, product_id, quantity, reserved, average_cost)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (warehouse_id, product_id) DO UPDATE SET
            quantity=excluded.quantity, reserved=excluded.reserved, average_cost=excluded.average_cost""",
            (warehouse, product, total, booked, average))
        cur.execute("""INSERT INTO stock_movements
            (document_id, warehouse_id, product_id, quantity, reserved_change, unit_cost, previous_cost)
            VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (key, warehouse, product, quantity, reserved, cost, old_cost))
        return cost

    def undo_movements(self, cur, key):
        cur.execute("""SELECT * FROM stock_movements WHERE document_id=%s
            AND reversed_id IS NULL ORDER BY id DESC""", (key,))
        for row in cur.fetchall():
            warehouse = row["warehouse_id"]
            product = row["product_id"]
            cur.execute("SELECT 1 FROM stock_movements WHERE reversed_id=%s", (row["id"],))
            if cur.fetchone():
                continue

            cur.execute("""SELECT id FROM stock_movements
                WHERE warehouse_id=%s AND product_id=%s AND reversed_id IS NULL
                AND id NOT IN (SELECT reversed_id FROM stock_movements WHERE reversed_id IS NOT NULL)
                ORDER BY id DESC LIMIT 1""", (warehouse, product))
            if cur.fetchone()["id"] != row["id"]:
                raise ValueError("Сначала отмените более поздние движения этого товара.")
            if row["previous_cost"] is None:
                raise ValueError("В истории нет прежней себестоимости товара.")

            cur.execute("""UPDATE stock SET quantity=quantity-%s, reserved=reserved-%s, average_cost=%s
                WHERE warehouse_id=%s AND product_id=%s""",
                (row["quantity"], row["reserved_change"], row["previous_cost"], warehouse, product))
            cur.execute("""INSERT INTO stock_movements
                (document_id, warehouse_id, product_id, quantity, reserved_change, unit_cost, reversed_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (key, warehouse, product, -row["quantity"], -row["reserved_change"], row["unit_cost"], row["id"]))

    def adjust(self, cur, doc, rows):
        warehouse = doc["source_warehouse_id"]
        for kind in ("surplus", "write_off"):
            changes = []
            for row in rows:
                diff = row["actual_quantity"] - row["quantity"]
                if (kind == "surplus" and diff > 0) or (kind == "write_off" and diff < 0):
                    change = row.copy()
                    change["quantity"] = abs(diff)
                    change["actual_quantity"] = None
                    changes.append(change)

            if not changes:
                continue
            number = f"ИНВ-{datetime.now():%y%m%d%H%M%S%f}"
            data = {"type": kind, "number": number, "author_id": self.user.id, "related_document_id": doc["id"],
                    "reason": "По результатам инвентаризации " + doc["number"]}
            if kind == "surplus":
                data["destination_warehouse_id"] = warehouse
            else:
                data["source_warehouse_id"] = warehouse

            key = self.save(cur, data)
            self.add_items(cur, key, changes)
            self.log(cur, "Создание", key, number)
            for row in changes:
                amount = row["quantity"] if kind == "surplus" else -row["quantity"]
                self.move(cur, key, warehouse, row["product_id"], amount, 0, row["price"])
            self.finish(cur, key, number, self.user.id)

    def finish(self, cur, key, number, approved_by=None):
        cur.execute("""UPDATE documents SET status='posted', approved_by=%s, posted_at=LOCALTIMESTAMP
            WHERE id=%s""", (approved_by, key))
        if approved_by:
            self.log(cur, "Утверждение", key, number)
        self.log(cur, "Проведение", key, number)

    def post(self, key, version):
        if not self.can_post():
            raise PermissionError("Нет прав на проведение этого документа.")
        with self.session(True) as cur:
            doc = self.record(cur, key)
            if doc["status"] != "draft" or doc["version"] != version:
                raise ValueError("Документ изменён или уже проведён.")
            rows = self.items(cur, key)
            self.validate(cur, doc, rows)
            source = doc["source_warehouse_id"]
            dest = doc["destination_warehouse_id"]
            approved_by = None

            if self.section in ("inventory", "write_off"):
                approved_by = self.user.id

            if self.section == "inventory":
                self.adjust(cur, doc, rows)
            else:
                for row in rows:
                    product = row["product_id"]
                    amount = row["quantity"]
                    if self.section == "order":
                        self.move(cur, key, source, product, 0, amount)
                    elif self.section in ("receipt", "surplus"):
                        self.move(cur, key, dest, product, amount, 0, row["price"])
                    elif self.section == "shipment":
                        reserve = -amount if doc["related_document_id"] else 0
                        self.move(cur, key, source, product, -amount, reserve)
                    elif self.section == "transfer":
                        cost = self.move(cur, key, source, product, -amount)
                        self.move(cur, key, dest, product, amount, 0, cost)
                    elif self.section == "write_off":
                        self.move(cur, key, source, product, -amount)

            self.finish(cur, key, doc["number"], approved_by)

    def undo(self, key, version):
        if self.user.role_code not in ("admin", "director"):
            raise PermissionError("Недостаточно прав для отмены проведения.")
        with self.session(True) as cur:
            doc = self.record(cur, key)
            if doc["status"] != "posted" or doc["version"] != version:
                raise ValueError("Обновите документ.")
            if self.section in ("write_off", "surplus") and doc["related_document_id"]:
                raise ValueError("Отмените проведение исходной инвентаризации.")

            cur.execute("SELECT id, number FROM documents WHERE related_document_id=%s AND status='posted'", (key,))
            children = cur.fetchall()
            if children and self.section != "inventory":
                raise ValueError("Сначала отмените связанные накладные.")
            for child in children:
                self.undo_movements(cur, child["id"])
                cur.execute("UPDATE documents SET status='cancelled',posted_at=NULL WHERE id=%s", (child["id"],))
                self.log(cur, "Отмена проведения", child["id"], child["number"])

            self.undo_movements(cur, key)
            cur.execute("UPDATE documents SET status='draft',approved_by=NULL,posted_at=NULL WHERE id=%s", (key,))
            self.log(cur, "Отмена проведения", key, doc["number"])
