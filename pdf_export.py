from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.units import inch
import os

def create_pdf(schedule, filename="study_schedule.pdf"):
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Title
    title = Paragraph("Smart Study Schedule", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 0.3*inch))
    
    # Create table data
    data = [["Day", "Time", "Subject", "Duration"]]
    
    for day, sessions in schedule.items():
        if sessions:
            for session in sessions:
                data.append([
                    day,
                    f"{session['start'].strftime('%H:%M')} - {session['end'].strftime('%H:%M')}",
                    session['subject'],
                    f"{session['duration']} min"
                ])
        else:
            data.append([day, "No sessions", "-", "-"])
    
    # Create table
    table = Table(data, colWidths=[1.5*inch, 2*inch, 2*inch, 1*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    
    story.append(table)
    
    # Build PDF
    doc.build(story)
    return filename