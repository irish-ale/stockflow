from decimal import Decimal
from html import escape

from PySide6.QtGui import QPageSize, QTextDocument
from PySide6.QtPrintSupport import QPrinter, QPrintDialog
from PySide6.QtWidgets import QDialog, QWidget

from app.ui.table_model import format_value


def print_invoice(parent: QWidget, section: str, document: tuple, rows: list) -> None:
    number, date, company, source, destination, status = document
    title = "Приходная накладная"
    warehouse = destination
    if section == "shipment":
        title = "Расходная накладная"
        warehouse = source

    html = f"<h2>{title} № {escape(number)} от {format_value(date)}</h2>"
    html += f"<p>Контрагент: {escape(company or '')}<br>Склад: {escape(warehouse or '')}<br>Статус: {escape(status)}</p>"
    html += '<table width="100%" border="1" cellspacing="0" cellpadding="3"><thead><tr>'
    for name in ("Артикул", "Наименование", "Ед.", "Кол-во", "Цена", "НДС, %", "НДС, руб.", "Сумма"):
        html += f"<th>{name}</th>"

    html += "</tr></thead>"
    total = Decimal("0.00")
    vat = Decimal("0.00")
    for row in rows:
        html += "<tr>"
        for value in row:
            html += f"<td>{escape(format_value(value))}</td>"
        html += "</tr>"
        total += row[7]
        vat += row[6]

    html += f"</table><p>Итого: {format_value(total)} руб.<br>В том числе НДС: {format_value(vat)} руб.</p>"

    printer = QPrinter(QPrinter.PrinterMode.HighResolution)
    printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    printer.setDocName(f"{title} № {number}")

    dialog = QPrintDialog(printer, parent)
    if dialog.exec() == QDialog.DialogCode.Accepted:
        page = QTextDocument()
        page.setDefaultStyleSheet("body { font: 9pt Arial; } table { font-size: 8pt; }")
        page.setHtml(html)
        page.print_(printer)
