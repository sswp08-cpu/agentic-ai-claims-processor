from typing import Dict, Any, List, Optional
import random

# Mock Database of Claims
MOCK_CLAIMS_DB = {
    "claim_001": {
        "id": "claim_001",
        "provider_id": "prov_123",
        "patient_id": "pat_abc",
        "diagnosis_codes": ["J01.90"],
        "procedure_codes": ["99213"],
        "total_amount": 150.00,
        "documents": [
            {"id": "doc_1", "type": "receipt", "content": "Receipt for visit...", "verified": True}
        ],
        "metadata": {"submission_ip": "192.168.1.1", "submission_time": "2023-10-27T10:00:00Z"}
    },
    "claim_fraud_001": { # FRAUD SCENARIO: Known bad IP
        "id": "claim_fraud_001",
        "provider_id": "prov_666", 
        "patient_id": "pat_xyz",
        "diagnosis_codes": ["M54.5"],
        "procedure_codes": ["97110", "97140"],
        "total_amount": 1200.00,
        "documents": [
            {"id": "doc_2", "type": "invoice", "content": "Generic Invoice", "verified": False}
        ],
        "metadata": {"submission_ip": "10.0.0.99", "submission_time": "2023-10-27T10:05:00Z"} # Known bad IP
    },
     "claim_missing_001": { # MISSING EVIDENCE SCENARIO
        "id": "claim_missing_001",
        "provider_id": "prov_123",
        "patient_id": "pat_def",
        "diagnosis_codes": ["S83.511A"], # ACL Tear
        "procedure_codes": ["29881"], # Knee Arthroscopy
        "total_amount": 5000.00,
        "documents": [
             # MRI Report is missing!
            {"id": "doc_3", "type": "referral", "content": "Referral to ortho", "verified": True}
        ],
        "metadata": {"submission_ip": "192.168.1.2", "submission_time": "2023-10-28T09:00:00Z"}
    }
}

KNOWN_FRAUD_IPS = ["10.0.0.99"]
SUSPICIOUS_PROVIDERS = ["prov_666"]

def read_claim(claim_id: str) -> Optional[Dict[str, Any]]:
    """
    Simulates reading a claim from a secure backend system.
    """
    print(f"[TCP/IP] Connecting to Claims DB... Reading {claim_id}")
    return MOCK_CLAIMS_DB.get(claim_id)

def check_fraud_patterns(claim_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Simulates a fraud detection ML model running against the claim metadata.
    Returns a dict with 'risk_score' and 'flagged_reasons'.
    """
    print(f"[ML-Model] Running Fraud Detection on {claim_data['id']}...")
    risk_score = 0.1
    reasons = []

    # check IP
    if claim_data.get("metadata", {}).get("submission_ip") in KNOWN_FRAUD_IPS:
        risk_score += 0.8
        reasons.append("Submission from blacklisted IP address")
    
    # check Provider
    if claim_data.get("provider_id") in SUSPICIOUS_PROVIDERS:
        risk_score += 0.5
        reasons.append("Provider is on watch-list")

    # check High Value without Verification
    if claim_data.get("total_amount", 0) > 1000 and not any(d.get("verified") for d in claim_data.get("documents", [])):
         risk_score += 0.3
         reasons.append("High value claim with unverified documents")

    return {
        "risk_score": min(risk_score, 1.0),
        "reasons": reasons
    }
