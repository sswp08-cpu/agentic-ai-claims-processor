"""
PDF Claim Form Generator
Generates 3 pre-filled sample claim forms for demo purposes.
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.units import inch
import os

# Ensure output directory exists
OUTPUT_DIR = "data/sample_forms"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Sample Data matching the Mock DB
CLAIMS = [
    {
        "filename": "claim_standard.pdf",
        "id": "CLM-2024-001",
        "provider_id": "PROV-123",
        "provider_name": "City Medical Center",
        "patient_id": "PAT-ABC",
        "patient_name": "John Smith",
        "diagnosis_codes": ["J01.90 - Acute Sinusitis"],
        "procedure_codes": ["99213 - Office Visit"],
        "total_amount": "$150.00",
        "documents": ["Receipt for visit (Verified)"],
        "submission_ip": "192.168.1.1",
        "submission_date": "2024-01-15"
    },
    {
        "filename": "claim_fraud.pdf",
        "id": "CLM-2024-FRAUD-001",
        "provider_id": "PROV-666",
        "provider_name": "Shady Clinic LLC",
        "patient_id": "PAT-XYZ",
        "patient_name": "Jane Doe",
        "diagnosis_codes": ["M54.5 - Low Back Pain"],
        "procedure_codes": ["97110 - Therapeutic Exercise", "97140 - Manual Therapy"],
        "total_amount": "$1,200.00",
        "documents": ["Generic Invoice (Unverified)"],
        "submission_ip": "10.0.0.99",  # Known bad IP
        "submission_date": "2024-01-16"
    },
    {
        "filename": "claim_missing.pdf",
        "id": "CLM-2024-MISSING-001",
        "provider_id": "PROV-123",
        "provider_name": "City Medical Center",
        "patient_id": "PAT-DEF",
        "patient_name": "Robert Johnson",
        "diagnosis_codes": ["S83.511A - ACL Sprain"],
        "procedure_codes": ["29881 - Knee Arthroscopy"],
        "total_amount": "$5,000.00",
        "documents": ["Referral Letter (Verified)", "** MRI Report MISSING **"],
        "submission_ip": "192.168.1.2",
        "submission_date": "2024-01-17"
    },
]

def create_claim_pdf(claim_data, output_path):
    doc = SimpleDocTemplate(output_path, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=18, textColor=colors.HexColor("#E65100"), spaceAfter=12)
    elements.append(Paragraph("MEDICAL CLAIM SUBMISSION FORM", title_style))
    elements.append(Spacer(1, 0.2*inch))
    
    # Claim Info Table
    data = [
        ["Claim ID:", claim_data["id"], "Submission Date:", claim_data["submission_date"]],
        ["Submission IP:", claim_data["submission_ip"], "", ""],
    ]
    t = Table(data, colWidths=[1.5*inch, 2.5*inch, 1.5*inch, 2*inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#FFF3E0")),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor("#E65100")),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 0.3*inch))
    
    # Provider Section
    elements.append(Paragraph("PROVIDER INFORMATION", styles['Heading2']))
    provider_data = [
        ["Provider ID:", claim_data["provider_id"]],
        ["Provider Name:", claim_data["provider_name"]],
    ]
    pt = Table(provider_data, colWidths=[1.5*inch, 5*inch])
    pt.setStyle(TableStyle([
        ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(pt)
    elements.append(Spacer(1, 0.2*inch))
    
    # Patient Section
    elements.append(Paragraph("PATIENT INFORMATION", styles['Heading2']))
    patient_data = [
        ["Patient ID:", claim_data["patient_id"]],
        ["Patient Name:", claim_data["patient_name"]],
    ]
    pat = Table(patient_data, colWidths=[1.5*inch, 5*inch])
    pat.setStyle(TableStyle([
        ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(pat)
    elements.append(Spacer(1, 0.2*inch))
    
    # Diagnosis & Procedure
    elements.append(Paragraph("DIAGNOSIS & PROCEDURE CODES", styles['Heading2']))
    codes_data = [
        ["Diagnosis:", ", ".join(claim_data["diagnosis_codes"])],
        ["Procedure:", ", ".join(claim_data["procedure_codes"])],
    ]
    ct = Table(codes_data, colWidths=[1.5*inch, 5*inch])
    ct.setStyle(TableStyle([
        ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(ct)
    elements.append(Spacer(1, 0.2*inch))
    
    # Amount
    elements.append(Paragraph("CLAIM AMOUNT", styles['Heading2']))
    amt_data = [["Total Amount Claimed:", claim_data["total_amount"]]]
    at = Table(amt_data, colWidths=[2*inch, 4.5*inch])
    at.setStyle(TableStyle([
        ('TEXTCOLOR', (0, 0), (0, -1), colors.grey),
        ('FONTNAME', (1, 0), (1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(at)
    elements.append(Spacer(1, 0.2*inch))
    
    # Documents
    elements.append(Paragraph("ATTACHED DOCUMENTS", styles['Heading2']))
    for doc_item in claim_data["documents"]:
        elements.append(Paragraph(f"• {doc_item}", styles['Normal']))
    elements.append(Spacer(1, 0.3*inch))
    
    # Footer
    elements.append(Paragraph("_" * 80, styles['Normal']))
    elements.append(Paragraph("This form is for demonstration purposes only.", ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8, textColor=colors.grey)))
    
    doc.build(elements)
    print(f"Created: {output_path}")


if __name__ == "__main__":
    for claim in CLAIMS:
        output_path = os.path.join(OUTPUT_DIR, claim["filename"])
        create_claim_pdf(claim, output_path)
    print("\nAll PDFs generated successfully!")
