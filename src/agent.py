"""
Claims Processing Agent
Uses LangGraph for workflow orchestration and MCP for tool calls.
"""
from typing import Dict, Any, Literal
from langgraph.graph import StateGraph, END
from src.state import ClaimState, Claim
from src.mcp_client import get_mcp_client

# Get MCP client singleton
mcp = get_mcp_client()

# --- Node Implementations ---

def intake_node(state: ClaimState) -> Dict:
    """Reads the claim data from the system via MCP."""
    claim_id = state["claim_id"]
    
    # Check if we have direct input (from File Upload)
    if state.get("raw_input"):
        print(f"[Intake] Using uploaded data for {claim_id}")
        data = state["raw_input"]
    else:
        # Read from MCP Claims Server
        print(f"[Intake] Reading claim {claim_id} via MCP...")
        data = mcp.read_claim(claim_id)
    
    if not data or "error" in data:
        return {"status": "denied", "rejection_reason": "Claim not found"}
    
    # Parse into Pydantic model
    claim = Claim(**data)
    return {"claim_data": claim, "status": "intake"}


def fraud_check_node(state: ClaimState) -> Dict:
    """Analyzes fraud patterns using MCP tools (rules + LLM)."""
    claim = state["claim_data"]
    claim_dict = claim.model_dump()
    
    # Step 1: Rule-based fraud check via MCP
    print(f"[Fraud Check] Checking patterns via MCP...")
    fraud_result = mcp.check_fraud_patterns(claim_dict)
    
    risk_score = fraud_result.get("risk_score", 0)
    reasons = fraud_result.get("reasons", [])
    
    # Step 2: LLM-enhanced fraud analysis via MCP (uses Groq)
    print(f"[Fraud Check] Getting LLM analysis via MCP...")
    llm_result = mcp.analyze_fraud_with_llm(claim_dict, reasons)
    
    updates = {
        "risk_score": risk_score,
        "reviewer_notes": [llm_result.get("analysis", "No LLM analysis available")]
    }
    
    if risk_score > 0.4:
        updates["status"] = "denied"
        updates["rejection_reason"] = f"HIGH FRAUD RISK ({risk_score}): {', '.join(reasons)}"
    else:
        updates["status"] = "fraud_check_passed"
        
    return updates


def evidence_analyzer_node(state: ClaimState) -> Dict:
    """Uses LLM to intelligently check if required documents are present."""
    claim = state["claim_data"]
    claim_dict = claim.model_dump()
    
    # Use LLM-powered document analysis via MCP
    print(f"[Evidence Analyzer] Checking documents via MCP (LLM-powered)...")
    doc_result = mcp.analyze_missing_documents(claim_dict)
    
    missing = doc_result.get("missing_documents", [])
    explanation = doc_result.get("explanation", "")
    
    print(f"[Evidence Analyzer] LLM says: {explanation}")
    
    if missing:
        # Set status to "awaiting_user_input" to signal frontend to show email form
        return {"missing_documents": missing, "status": "awaiting_user_input", "requires_human_review": True}
    else:
        return {"status": "evidence_complete"}


def outreach_node(state: ClaimState) -> Dict:
    """Sends request to provider via MCP (drafts email with LLM, sends via SMTP)."""
    claim = state["claim_data"]
    missing = state["missing_documents"]
    to_email = state.get("provider_email")
    s_email = state.get("sender_email")
    s_pass = state.get("sender_password")
    
    # Step 1: Draft email via MCP (uses Groq LLM)
    print(f"[Outreach] Drafting email via MCP...")
    draft_result = mcp.draft_email(claim.provider_id, claim.id, missing)
    subject = draft_result.get("subject", "Documentation Required")
    body = draft_result.get("body", "Please provide missing documents.")
    
    # Step 2: Send email via MCP
    print(f"[Outreach] Sending email via MCP...")
    send_result = mcp.send_email(to_email, subject, body, s_email, s_pass)
    
    result_status = send_result.get("status", "UNKNOWN")
    return {"status": "paused_awaiting_provider", "outreach_result": result_status}


def adjudication_node(state: ClaimState) -> Dict:
    """Final decision."""
    # If we got here, it passed fraud and evidence checks
    return {"status": "approved", "reviewer_notes": ["Auto-Approved by Agent"]}


# --- Conditional Logic ---

def route_after_intake(state: ClaimState) -> Literal["fraud_check", "end"]:
    if state["status"] == "denied":
        return "end"
    return "fraud_check"


def route_after_fraud(state: ClaimState) -> Literal["evidence_analyzer", "end"]:
    if state["status"] == "denied":
        return "end"
    return "evidence_analyzer"


def route_after_evidence(state: ClaimState) -> Literal["outreach", "adjudication", "end"]:
    if state["status"] == "awaiting_user_input":
        return "end"  # Pause here, frontend will resume with /resume_agent
    if state["status"] == "waiting_for_evidence":
        return "outreach"  # Legacy/direct flow
    return "adjudication"


# --- Graph Definition ---

workflow = StateGraph(ClaimState)

workflow.add_node("intake", intake_node)
workflow.add_node("fraud_check", fraud_check_node)
workflow.add_node("evidence_analyzer", evidence_analyzer_node)
workflow.add_node("outreach", outreach_node)
workflow.add_node("adjudication", adjudication_node)

workflow.set_entry_point("intake")

workflow.add_conditional_edges("intake", route_after_intake, {"fraud_check": "fraud_check", "end": END})
workflow.add_conditional_edges("fraud_check", route_after_fraud, {"evidence_analyzer": "evidence_analyzer", "end": END})
workflow.add_conditional_edges("evidence_analyzer", route_after_evidence, {"outreach": "outreach", "adjudication": "adjudication", "end": END})
workflow.add_edge("outreach", END)  # In real life, this loops back to intake on resume
workflow.add_edge("adjudication", END)

app = workflow.compile()
