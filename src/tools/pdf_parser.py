"""
PDF Claim Parser
Extracts structured data from uploaded PDF claim forms.
"""
import fitz  # PyMuPDF
import re
from typing import Dict, Any, Optional

def parse_claim_pdf(pdf_bytes: bytes) -> Optional[Dict[str, Any]]:
    """
    Parses a PDF claim form and extracts structured data.
    Returns a dictionary matching the Claim model structure.
    """
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        
        print(f"[PDF Parser] Extracted {len(text)} characters from PDF")
        
        # Extract fields using regex patterns
        claim_id = extract_field(text, r"Claim ID:\s*([A-Z0-9\-]+)")
        provider_id = extract_field(text, r"Provider ID:\s*([A-Z0-9\-]+)")
        patient_id = extract_field(text, r"Patient ID:\s*([A-Z0-9\-]+)")
        submission_ip = extract_field(text, r"Submission IP:\s*([\d\.]+)")
        
        # Extract amounts (remove $ and commas)
        amount_str = extract_field(text, r"Total Amount Claimed:\s*\$?([\d,\.]+)")
        total_amount = float(amount_str.replace(",", "")) if amount_str else 0.0
        
        # Extract codes
        diagnosis_raw = extract_field(text, r"Diagnosis:\s*(.+?)(?:Procedure:|$)", multiline=True)
        procedure_raw = extract_field(text, r"Procedure:\s*(.+?)(?:CLAIM AMOUNT|$)", multiline=True)
        
        diagnosis_codes = extract_codes(diagnosis_raw)
        procedure_codes = extract_codes(procedure_raw)
        
        # Check for missing documents marker
        has_missing = "MISSING" in text.upper()
        documents = []
        if has_missing:
            documents = [{"id": "doc_partial", "type": "referral", "content": "Partial documents", "verified": True}]
        else:
            documents = [{"id": "doc_1", "type": "receipt", "content": "Documents attached", "verified": True}]
        
        # Construct result
        result = {
            "id": claim_id or f"uploaded_{hash(pdf_bytes) % 10000}",
            "provider_id": provider_id or "unknown",
            "patient_id": patient_id or "unknown",
            "diagnosis_codes": diagnosis_codes,
            "procedure_codes": procedure_codes,
            "total_amount": total_amount,
            "documents": documents,
            "metadata": {
                "submission_ip": submission_ip or "0.0.0.0",
                "source": "pdf_upload"
            }
        }
        
        print(f"[PDF Parser] Extracted Claim: {result['id']}")
        return result
        
    except Exception as e:
        print(f"[PDF Parser] Error: {e}")
        return None


def extract_field(text: str, pattern: str, multiline: bool = False) -> Optional[str]:
    """Extracts a single field using regex."""
    flags = re.IGNORECASE | (re.DOTALL if multiline else 0)
    match = re.search(pattern, text, flags)
    if match:
        return match.group(1).strip()
    return None


def extract_codes(raw_text: Optional[str]) -> list:
    """Extracts code numbers from a string like '99213 - Office Visit'"""
    if not raw_text:
        return []
    # Find all code patterns (digits, possibly with dots)
    codes = re.findall(r"(\d{5}|\d+\.\d+)", raw_text)
    return codes


if __name__ == "__main__":
    # Test with a sample PDF
    import sys
    if len(sys.argv) > 1:
        with open(sys.argv[1], "rb") as f:
            result = parse_claim_pdf(f.read())
            print(result)
