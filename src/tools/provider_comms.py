from typing import List
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

# CONFIGURATION
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

def send_request(provider_id: str, missing_items: List[str], claim_id: str, to_email: str = None, sender_email: str = None, sender_password: str = None) -> str:
    """
    Sends an ACTUAL email notification to a provider using SMTP.
    Requires valid sender_email and sender_password.
    """
    
    if not to_email:
        print(f"[{claim_id}] No recipient email provided. simulating...")
        return "SIMULATED_SENT"

    # Validation Rule Removed to allow any sender
    # if sender_email != ALLOWED_EMAIL: ...
    
    # Use LLM to draft professional email content
    try:
        from src.tools import llm_groq
        email_body_text = llm_groq.draft_outreach_email(provider_id, missing_items, claim_id)
    except Exception as e:
        print(f"[LLM] Email drafting failed, using template: {e}")
        email_body_text = f"Dear Provider {provider_id},\n\nWe require the following documents to process claim {claim_id}:\n- " + "\n- ".join(missing_items) + "\n\nPlease reply with the attached documents.\n\nSent by Agentic AI Claims Processor"

    subject = f"Urgent: Documentation Required for Claim #{claim_id}"
    
    body = f"""
    <html>
      <body>
        <pre style="font-family: Arial, sans-serif; white-space: pre-wrap;">{email_body_text}</pre>
        <br>
        <p><i>Sent by Agentic AI Claims Processor</i></p>
      </body>
    </html>
    """
    
    # MIME Setup
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'html'))

    print(f"\n--- [SMTP] SENDING REAL EMAIL ---")
    print(f"From: {sender_email}")
    print(f"To:   {to_email}")
    
    try:
        # Switching to SMTP_SSL (Port 465) as it is often more reliable than STARTTLS
        server = smtplib.SMTP_SSL(SMTP_SERVER, 465)
        # server.starttls() # Not needed for SMTP_SSL
        
        # Sanitize password (remove spaces often included in App Password display)
        final_password = sender_password.replace(" ", "")
        
        server.login(sender_email, final_password)
        server.send_message(msg)
        server.quit()
        print(">> Email sent successfully!")
        return "SENT"
    except Exception as e:
        print(f">> SMTP Error: {e}")
        return f"ERROR: {e}"
