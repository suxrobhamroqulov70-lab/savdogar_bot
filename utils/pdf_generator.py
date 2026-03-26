import os
from reportlab.lib.pagesizes import A5
from reportlab.pdfgen import canvas

def generate_pdf_receipt(order, imei, file_path):
    """
    Generates a PDF receipt for the given order.
    """
    c = canvas.Canvas(file_path, pagesize=A5)
    width, height = A5
    
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, "XARID CHEKI / RECEIPT")
    
    c.setFont("Helvetica", 10)
    c.drawString(50, height - 70, "-" * 70)
    
    y = height - 90
    line_height = 15
    
    def add_line(text, value):
        nonlocal y
        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y, text)
        c.setFont("Helvetica", 10)
        c.drawString(140, y, str(value))
        y -= line_height

    add_line("Do'kon:", "Sotuv Test Bot")
    add_line("Aloqa:", "+998 90 123 45 67")
    add_line("Sana:", str(order['created_at'])[:19])
    add_line("Buyurtma ID:", f"#{order['id']}")
    
    y -= 10
    add_line("Mijoz:", order['user_name'])
    add_line("Tel:", order['user_phone'])
    add_line("Pasport:", order['passport'])
    
    y -= 10
    add_line("Telefon:", f"{order['brand']} {order['model']}")
    add_line("Xotira:", order['memory'])
    add_line("IMEI:", imei)
    add_line("Kafolat:", "30 kun")
    
    y -= 10
    total_price_formatted = f"{order['total_price']:,.0f}".replace(",", " ")
    add_line("Umumiy narx:", f"{total_price_formatted} so'm")
    add_line("To'lov turi:", order['payment_type'])
    
    if order['payment_type'] == "Muddatli to'lov":
        y -= 10
        add_line("Ustama:", f"{order['percent']}%")
        add_line("Muddat:", f"{order['months']} oy")
        initial_formatted = f"{order['initial_payment']:,.0f}".replace(",", " ")
        add_line("Boshlang'ich:", f"{initial_formatted} so'm")
        monthly_formatted = f"{order['monthly_payment']:,.0f}".replace(",", " ")
        add_line("Oylik to'lov:", f"{monthly_formatted} so'm")
        
    y -= 20
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(50, y, "✅ Sotib olingan kundan boshlab 30 kun davomida")
    y -= line_height
    c.drawString(50, y, "dukonimiz tomonidan kafolat beriladi.")
    y -= (line_height + 5)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(50, y, "Xaridingiz uchun rahmat!")
    
    c.save()
    return file_path
