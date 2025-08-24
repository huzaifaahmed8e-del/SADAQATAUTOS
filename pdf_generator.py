from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
import io

def generate_order_pdf(order):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, 
                          rightMargin=72, leftMargin=72, 
                          topMargin=72, bottomMargin=18)
    
    # Container for the 'Flowable' objects
    elements = []
    
    # Define styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Normal'],
        fontSize=12,
        spaceAfter=20,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    # Title
    title = Paragraph("ORDER LIST", title_style)
    elements.append(title)
    
    # Customer and Order Number
    subtitle = Paragraph(f"{order.customer_name} - Order #{order.order_number}", subtitle_style)
    elements.append(subtitle)
    
    # Add some space
    elements.append(Spacer(1, 20))
    
    # Create table data
    table_data = [
        ['CODE', 'DESCRIPTION', 'QTY', 'UNIT PRICE', 'TOTAL']
    ]
    
    for item in order.items:
        code = item.product_code or 'N/A'
        description = item.product_name
        qty = str(item.qty)
        unit_price = f"Rs{item.unit_price:,.2f}"
        total = f"Rs{item.line_total:,.2f}"
        
        table_data.append([code, description, qty, unit_price, total])
    
    # Create table
    table = Table(table_data, colWidths=[1*inch, 3*inch, 0.8*inch, 1.2*inch, 1.2*inch])
    
    # Add style to table
    table.setStyle(TableStyle([
        # Header row
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (2, 0), (2, -1), 'CENTER'),  # QTY column center
        ('ALIGN', (3, 0), (-1, -1), 'RIGHT'),  # Price columns right
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        
        # Data rows
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.beige, colors.white]),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
        ('TOPPADDING', (0, 1), (-1, -1), 8),
    ]))
    
    elements.append(table)
    
    # Add space before total
    elements.append(Spacer(1, 20))
    
    # Total amount
    total_style = ParagraphStyle(
        'Total',
        parent=styles['Normal'],
        fontSize=12,
        alignment=TA_RIGHT,
        fontName='Helvetica-Bold'
    )
    
    total_paragraph = Paragraph(f"Total: Rs{order.total_amount:,.2f}", total_style)
    elements.append(total_paragraph)
    
    # Add space before date/time
    elements.append(Spacer(1, 30))
    
    # Date and time
    date_time_style = ParagraphStyle(
        'DateTime',
        parent=styles['Normal'],
        fontSize=10,
        alignment=TA_LEFT,
        fontName='Helvetica'
    )
    
    formatted_date = order.date_time.strftime("%m / %d / %Y")
    formatted_time = order.date_time.strftime("%I:%M %p")
    date_time_paragraph = Paragraph(f"Date: {formatted_date}    Time: {formatted_time}", date_time_style)
    elements.append(date_time_paragraph)
    
    # Build PDF
    doc.build(elements)
    
    # Get the value of the BytesIO buffer and return it
    pdf = buffer.getvalue()
    buffer.close()
    
    # Return a new BytesIO object for the response
    return io.BytesIO(pdf)
