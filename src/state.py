from typing import TypedDict, List, Optional, Dict, Any
from pydantic import BaseModel, Field

class ClaimDocument(BaseModel):
    id: str
    type: str # e.g., "receipt", "referral", "lab_report"
    content: str
    verified: bool = False

class Claim(BaseModel):
    id: str
    provider_id: str
    patient_id: str
    diagnosis_codes: List[str]
    procedure_codes: List[str]
    total_amount: float
    documents: List[ClaimDocument]
    metadata: Dict[str, Any] = Field(default_factory=dict)

class ClaimState(TypedDict):
    """
    Represents the state of a claim as it moves through the graph.
    """
    claim_id: str
    raw_input: Optional[Dict[str, Any]] # For file uploads
    claim_data: Optional[Claim]
    provider_email: Optional[str] # Recipient
    sender_email: Optional[str]
    sender_password: Optional[str]
    outreach_result: Optional[str] # Result of the email tool: SENT, FAILED, etc.
    
    # Adjudication Status
    status: str # "intake", "fraud_check", "policy_check", "waiting_for_evidence", "approved", "denied"
    risk_score: float # 0.0 to 1.0 (1.0 = High Fraud Risk)
    
    # Decisions / Notes
    missing_documents: List[str]
    rejection_reason: Optional[str]
    reviewer_notes: List[str]
    
    # Human-in-the-loop flags
    requires_human_review: bool
