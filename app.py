import streamlit as st
import time
import sys
import os
import json

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.agent import app
from src.state import ClaimState
from src.tools.claims_io import MOCK_CLAIMS_DB

# Page Config
st.set_page_config(
    page_title="Agentic Claims Processor",
    page_icon="🤖",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    /* Main Background adjustments if possible, but mainly components */
    
    .step-card {
        border-left: 6px solid #8b5cf6; /* Violet-500 */
        background-color: #2e1065; /* Deep Purple (Violet-950) */
        padding: 1.2rem;
        margin-bottom: 1rem;
        border-radius: 8px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    
    .tool-call-box {
        background-color: #4c1d95; /* Violet-900 */
        border: 1px solid #7c3aed; /* Violet-600 */
        border-radius: 6px;
        padding: 12px;
        margin-top: 10px;
        font-family: 'Consolas', 'Courier New', monospace;
        color: #ffffff; /* Pure White text */
        font-size: 0.95em;
    }
    
    .tool-key {
        color: #ddd6fe; /* Violet-100 (Very light purple) */
        font-weight: bold;
        text-transform: uppercase;
        font-size: 0.85em;
    }
    
    .tool-val {
        color: #ffffff; /* White */
        font-weight: bold;
    }
    
    .status-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 16px;
        font-size: 0.85em;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* High Visibility Badges */
    .badge-success { background-color: #ffffff; color: #15803d; border: 2px solid #16a34a; } /* White bg, Green text */
    .badge-warning { background-color: #ffffff; color: #b45309; border: 2px solid #d97706; } /* White bg, Orange text */
    .badge-error { background-color: #ffffff; color: #b91c1c; border: 2px solid #dc2626; } /* White bg, Red text */
    
</style>
""", unsafe_allow_html=True)

st.title("🤖 Agentic Claims Processor")
st.markdown("### 👁️ Live Agent Execution Trace")

# Sidebar
with st.sidebar:
    st.header("1. Select Scenario")
    scenario = st.selectbox(
        "Choose a claim to process:",
        options=["claim_001", "claim_fraud_001", "claim_missing_001"],
        format_func=lambda x: {
            "claim_001": "✅ Happy Path (Standard)",
            "claim_fraud_001": "⛔ Fraud Scenario (Bad IP)",
            "claim_missing_001": "✋ Missing Evidence (Needs Info)"
        }[x]
    )
    
    st.markdown("---")
    st.subheader("📄 Claim Payload")
    st.json(MOCK_CLAIMS_DB[scenario])

# Main Layout - CHANGED: Top Graph, Bottom Feed to avoid cutoff
st.subheader("1. Workflow State")
# Using an expander for the graph ensures it uses full width and doesn't get cut off
with st.expander("📊 View Agent Flow Diagram", expanded=True):
    st.markdown(
        """
        <div style="text-align: center;">
        
        ```mermaid
        graph LR
            %% Changed to LR (Left-Right) to fit better horizontally if wide
            A[Intake]:::blue --> B{Fraud Check}:::purple
            B -->|Fail| F[End: Denied]:::red
            B -->|Pass| C[Evidence Analyzer]:::green
            C -->|Missing| D[Outreach]:::orange
            C -->|Complete| E[Adjudication]:::green
            D --> G[End: Paused]:::grey
            E --> H[End: Approved]:::green
            
            classDef blue fill:#1e3a8a,stroke:#3b82f6,stroke-width:2px,color:white
            classDef purple fill:#5b21b6,stroke:#8b5cf6,stroke-width:2px,color:white
            classDef green fill:#064e3b,stroke:#059669,stroke-width:2px,color:white
            classDef orange fill:#78350f,stroke:#d97706,stroke-width:2px,color:white
            classDef red fill:#7f1d1d,stroke:#dc2626,stroke-width:2px,color:white
            classDef grey fill:#374151,stroke:#6b7280,stroke-width:2px,color:white
        ```
        </div>
        """,
        unsafe_allow_html=True
    )

st.subheader("2. 🛠️ Activity Feed & Tool Calls")
feed_container = st.container()

# Remove old columns logic since we are stacking them
# col_graph, col_feed = st.columns([1, 2]) -> Removed

# Main Layout
st.subheader("2. 🛠️ Activity Feed & Tool Calls")
feed_container = st.container()

def render_step(node_name, data, container):
    """Renders a nice card for the Agent Step"""
    
    icon = "🔄"
    title = node_name.replace("_", " ").title()
    tool_info = ""
    status_badge = ""
    
    # Custom rendering based on node
    if node_name == "intake":
        icon = "📥"
        tool_info = f"""
        <div class="tool-call-box">
            <span class="tool-key">🛠️ Tool Call:</span> <span class="tool-val">claims_io.read_claim("{data.get('claim_data').id}")</span><br>
        </div>
        """
    
    elif node_name == "fraud_check":
        icon = "🛡️"
        risk = data.get("risk_score", 0)
        tool_info = f"""
        <div class="tool-call-box">
            <span class="tool-key">🛠️ Tool Call:</span> <span class="tool-val">claims_io.check_fraud_patterns(metadata=...)</span><br>
            <span class="tool-key">⬅️ Output:</span> Risk Score: <span class="tool-val" style="color: {'#ff7b72' if risk > 0.7 else '#22c55e'}">{risk}</span>
        </div>
        """
        if risk > 0.7:
            status_badge = "<span class='status-badge badge-error'>HIGH RISK DETECTED</span>"
        else:
            status_badge = "<span class='status-badge badge-success'>PASSED</span>"

    elif node_name == "outreach":
        icon = "📧"
        title = "Provider Outreach"
        tool_info = f"""
        <div class="tool-call-box">
            <span class="tool-key">🛠️ Tool Call:</span> <span class="tool-val">provider_comms.send_request(...)</span><br>
            <span class="tool-key">📨 Email To:</span> <span class="tool-val">{data.get("claim_data").provider_id}</span>
        </div>
        """
        status_badge = "<span class='status-badge badge-warning'>WAITING FOR USER</span>"

    elif node_name == "adjudication":
        icon = "⚖️"
        status_badge = "<span class='status-badge badge-success'>APPROVED</span>"

    # HTML Card
    html = f"""
    <div class="step-card">
        <h4>{icon} {title} {status_badge}</h4>
        {tool_info}
    </div>
    """
    container.markdown(html, unsafe_allow_html=True)
    
    # Show JSON delta in an expander
    with container.expander("🔍 details", expanded=False):
        st.json(data)

# Execution
if st.button("🚀 Run Agent", type="primary"):
    st.info("Agent started...") # Removed col_feed context
        
    initial_state = {"claim_id": scenario}
    
    # We accumulate state to show full context if needed, 
    # but the tool needs 'claim_data' from previous steps for correct rendering logic.
    # The 'stream' output only gives the *update*.
    # So we need to reconstruct the running state.
    running_state = initial_state.copy()
    
    try:
        for output in app.stream(initial_state):
            for node_name, state_update in output.items():
                # Update running state
                running_state.update(state_update)
                
                # Render the step using the FULL running state associated with this step
                # (Or just the update? The update usually has the critical info for that step)
                # Let's pass the 'state_update' but ensure 'claim_data' is available if needed.
                
                # Hack: if intake provided claim_data, store it globally for display helpers
                if "claim_data" in running_state:
                    state_update["claim_data"] = running_state["claim_data"]
                
                render_step(node_name, state_update, feed_container)
                
                # Highlight graph (Simulated) - highlight disabled for now as graph is static at top
                # with col_graph:
                #    graph_placeholder.markdown(f"**Current Node:** `{node_name}`")
                
                time.sleep(1) # Pace it for the demo
                
        st.success("Workflow Complete")
        
    except Exception as e:
        st.error(f"Error: {e}")
