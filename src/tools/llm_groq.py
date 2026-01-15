"""
Groq LLM Integration
Provides LLM-powered intelligence for claim processing.
"""
import os
from groq import Groq
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize Groq client
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Model configuration - Updated to current supported model
MODEL = "llama-3.3-70b-versatile"  # Latest Llama 3.3 model on Groq


def analyze_claim_for_fraud(claim_data: dict, existing_reasons: list) -> dict:
    """
    Uses LLM to provide intelligent fraud analysis beyond rule-based checks.
    Returns enhanced reasoning and risk assessment.
    """
    prompt = f"""You are a medical claims fraud analyst. Analyze this claim for suspicious patterns.

CLAIM DATA:
- Claim ID: {claim_data.get('id')}
- Provider ID: {claim_data.get('provider_id')}
- Patient ID: {claim_data.get('patient_id')}
- Total Amount: ${claim_data.get('total_amount', 0)}
- Diagnosis Codes: {claim_data.get('diagnosis_codes', [])}
- Procedure Codes: {claim_data.get('procedure_codes', [])}
- Submission IP: {claim_data.get('metadata', {}).get('submission_ip', 'Unknown')}
- Documents: {[d.get('type') for d in claim_data.get('documents', [])]}

RULE-BASED FLAGS ALREADY DETECTED:
{existing_reasons if existing_reasons else 'None'}

Provide a brief (2-3 sentences) expert analysis. If flags exist, explain WHY they're concerning. If no flags, note if anything else looks suspicious or if it appears legitimate.

Response format:
RISK_LEVEL: [LOW/MEDIUM/HIGH]
ANALYSIS: [Your brief analysis]"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=200
        )
        
        result_text = response.choices[0].message.content
        print(f"[LLM Fraud Analysis] {result_text[:100]}...")
        
        return {
            "llm_analysis": result_text,
            "model_used": MODEL
        }
    except Exception as e:
        print(f"[LLM Error] Fraud analysis failed: {e}")
        return {
            "llm_analysis": f"LLM analysis unavailable: {str(e)}",
            "model_used": None
        }


def draft_outreach_email(provider_id: str, missing_docs: list, claim_id: str) -> str:
    """
    Uses LLM to draft a professional outreach email requesting missing documents.
    """
    prompt = f"""Draft a professional, concise email to a healthcare provider requesting missing documentation for a medical claim.

DETAILS:
- Claim ID: {claim_id}
- Provider ID: {provider_id}
- Missing Documents: {', '.join(missing_docs)}

REQUIREMENTS:
1. Start with "Dear Healthcare Provider" or "Dear Provider {provider_id}"
2. Be polite but emphasize urgency for claim processing
3. Clearly list the specific documents needed
4. Keep it under 100 words
5. End with: "Thank you for your prompt attention to this matter."
6. Sign off as: "Claims Processing Team" (NOT "[Your Name]" or any placeholder)

Write ONLY the email body. Do not include a subject line. Do not use any placeholders like [Your Name]."""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=250
        )
        
        email_body = response.choices[0].message.content
        print(f"[LLM Email Draft] Generated {len(email_body)} chars")
        return email_body
        
    except Exception as e:
        print(f"[LLM Error] Email drafting failed: {e}")
        # Fallback to template
        return f"""Dear Provider,

We are processing claim {claim_id} and require the following documentation to proceed:

{chr(10).join(['- ' + doc for doc in missing_docs])}

Please submit the requested documents at your earliest convenience.

Thank you,
Claims Processing Team"""


if __name__ == "__main__":
    # Test the integration
    test_claim = {
        "id": "TEST-001",
        "provider_id": "PROV-123",
        "patient_id": "PAT-XYZ",
        "total_amount": 5000,
        "diagnosis_codes": ["S83.511A"],
        "procedure_codes": ["29881"],
        "metadata": {"submission_ip": "192.168.1.1"},
        "documents": [{"type": "referral"}]
    }
    
    print("Testing Fraud Analysis...")
    result = analyze_claim_for_fraud(test_claim, ["High value claim"])
    print(result)
    
    print("\nTesting Email Drafting...")
    email = draft_outreach_email("PROV-123", ["MRI Report"], "TEST-001")
    print(email)
