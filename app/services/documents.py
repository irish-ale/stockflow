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
