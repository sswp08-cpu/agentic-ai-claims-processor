from src.agent import app
from src.state import ClaimState

def run_demo(claim_id: str):
    print(f"\n=============================================")
    print(f"       PROCESSING CLAIM: {claim_id}")
    print(f"=============================================")
    
    initial_state = {"claim_id": claim_id}
    
    # Run the graph
    inputs = initial_state
    for output in app.stream(inputs):
        for key, value in output.items():
            print(f"-- Node: {key} --")
            if "status" in value:
                print(f"   Status: {value['status']}")
            if "rejection_reason" in value:
                print(f"   REJECTED: {value['rejection_reason']}")
            if "missing_documents" in value:
                print(f"   MISSING: {value['missing_documents']}")
            if "risk_score" in value:
                print(f"   Fraud Risk: {value['risk_score']}")

if __name__ == "__main__":
    # Scenario 1: The "Happy Path" (Low value, receipt present) -> APPROVED
    run_demo("claim_001")
    
    # Scenario 2: The "Fraudster" (Bad IP, High Value) -> DENIED
    run_demo("claim_fraud_001")
    
    # Scenario 3: The "Incomplete" (Knee surgery, no MRI) -> PAUSED/OUTREACH
    run_demo("claim_missing_001")
