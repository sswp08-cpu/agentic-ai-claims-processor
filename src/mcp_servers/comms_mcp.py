"""
Communications MCP Server
Exposes email and messaging tools via the Model Context Protocol.
Integrates with Groq LLM for intelligent email drafting.
"""
from mcp.server.fastmcp import FastMCP
import json
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize MCP Server
mcp = FastMCP("Communications Server")

# SMTP Configuration
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 465


# --- Groq LLM Integration ---
def _get_groq_client():
    """Lazy load Groq client to avoid import issues."""
    try:
        from groq import Groq
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            return None
        return Groq(api_key=api_key)
    except ImportError:
        return None


def _draft_email_with_llm(provider_id: str, missing_docs: List[str], claim_id: str) -> str:
    """Use Groq LLM to draft a professional email."""
    client = _get_groq_client()
    if not client:
        # Fallback template if Groq unavailable
        return f"""Dear Healthcare Provider,

We are processing claim {claim_id} and require the following documentation:

{chr(10).join(['- ' + doc for doc in missing_docs])}

Please submit the requested documents at your earliest convenience.

Thank you for your prompt attention to this matter.

Claims Processing Team"""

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
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=250
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"[MCP] LLM error: {e}")
        # Fallback
        return f"""Dear Provider {provider_id},

We require the following documents to process claim {claim_id}:
{chr(10).join(['- ' + doc for doc in missing_docs])}

Please submit these at your earliest convenience.

Claims Processing Team"""


# --- MCP Tools ---

@mcp.tool()
def draft_email(provider_id: str, claim_id: str, missing_documents: str) -> str:
    """
    Drafts a professional email using Groq LLM to request missing documents.
    
    Args:
        provider_id: The provider's ID
        claim_id: The claim ID this email is about
        missing_documents: Comma-separated list of missing documents
    
    Returns:
        JSON containing the drafted email subject and body.
    """
    print(f"[MCP] draft_email called for claim {claim_id}")
    
    docs_list = [d.strip() for d in missing_documents.split(",")]
    
    email_body = _draft_email_with_llm(provider_id, docs_list, claim_id)
    subject = f"Urgent: Documentation Required for Claim #{claim_id}"
    
    return json.dumps({
        "subject": subject,
        "body": email_body,
        "to_placeholder": f"provider_{provider_id}@example.com"
    })


@mcp.tool()
def send_email(
    to_email: str,
    subject: str,
    body: str,
    sender_email: str,
    sender_password: str
) -> str:
    """
    Sends an actual email via SMTP (Gmail).
    
    Args:
        to_email: Recipient email address
        subject: Email subject line
        body: Email body content (plain text)
        sender_email: Sender's Gmail address
        sender_password: Sender's app password
    
    Returns:
        JSON with status: 'SENT', 'SIMULATED', or 'ERROR'
    """
    print(f"[MCP] send_email called to: {to_email}")
    
    if not to_email or not sender_email or not sender_password:
        print("[MCP] Missing credentials, simulating...")
        return json.dumps({"status": "SIMULATED", "message": "Email simulated (missing credentials)"})
    
    # Build HTML email
    html_body = f"""
    <html>
      <body>
        <pre style="font-family: Arial, sans-serif; white-space: pre-wrap;">{body}</pre>
        <br>
        <p><i>Sent by Agentic AI Claims Processor</i></p>
      </body>
    </html>
    """
    
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(html_body, 'html'))
    
    try:
        server = smtplib.SMTP_SSL(SMTP_SERVER, SMTP_PORT)
        final_password = sender_password.replace(" ", "")
        server.login(sender_email, final_password)
        server.send_message(msg)
        server.quit()
        print("[MCP] Email sent successfully!")
        return json.dumps({"status": "SENT", "message": f"Email sent to {to_email}"})
    except Exception as e:
        print(f"[MCP] SMTP Error: {e}")
        return json.dumps({"status": "ERROR", "message": str(e)})


@mcp.tool()
def analyze_fraud_with_llm(claim_json: str, existing_flags: str) -> str:
    """
    Uses Groq LLM to provide intelligent fraud analysis beyond rule-based checks.
    
    Args:
        claim_json: JSON string of claim data
        existing_flags: Comma-separated list of existing fraud flags
    
    Returns:
        JSON with risk_level and analysis text.
    """
    print(f"[MCP] analyze_fraud_with_llm called")
    
    client = _get_groq_client()
    if not client:
        return json.dumps({
            "risk_level": "UNKNOWN",
            "analysis": "LLM unavailable for analysis"
        })
    
    try:
        claim = json.loads(claim_json)
    except:
        claim = {"error": "Invalid JSON"}
    
    flags = [f.strip() for f in existing_flags.split(",") if f.strip()]
    
    prompt = f"""You are a medical claims fraud analyst. Analyze this claim for suspicious patterns.

CLAIM DATA:
- Claim ID: {claim.get('id')}
- Provider ID: {claim.get('provider_id')}
- Patient ID: {claim.get('patient_id')}
- Total Amount: ${claim.get('total_amount', 0)}
- Procedure Codes: {claim.get('procedure_codes', [])}
- Submission IP: {claim.get('metadata', {}).get('submission_ip', 'Unknown')}

RULE-BASED FLAGS ALREADY DETECTED:
{flags if flags else 'None'}

Provide a brief (2-3 sentences) expert analysis. If flags exist, explain WHY they're concerning. If no flags, note if anything else looks suspicious or if it appears legitimate.

Response format:
RISK_LEVEL: [LOW/MEDIUM/HIGH]
ANALYSIS: [Your brief analysis]"""

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=200
        )
        result = response.choices[0].message.content
        return json.dumps({
            "risk_level": "ANALYZED",
            "analysis": result
        })
    except Exception as e:
        return json.dumps({
            "risk_level": "ERROR",
            "analysis": str(e)
        })


# --- Run Server ---
if __name__ == "__main__":
    print("[MCP] Starting Communications Server...")
    mcp.run()
