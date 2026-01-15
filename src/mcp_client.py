"""
MCP Client Wrapper
Provides a synchronous interface to call MCP server tools from the LangGraph agent.
"""
import subprocess
import json
import sys
import os
from typing import Dict, Any, Optional, List

# Path to MCP server scripts
MCP_SERVERS_DIR = os.path.join(os.path.dirname(__file__), "mcp_servers")


class MCPToolClient:
    """
    A simple wrapper that directly imports and calls MCP server tools.
    This avoids the complexity of spawning subprocess servers while still
    using the MCP-structured tool functions.
    
    For production, this would use actual MCP protocol over stdio/SSE.
    """
    
    def __init__(self):
        self._claims_tools = None
        self._comms_tools = None
        self._load_tools()
    
    def _load_tools(self):
        """Load MCP server modules."""
        try:
            from src.mcp_servers import claims_mcp, comms_mcp
            self._claims_tools = claims_mcp
            self._comms_tools = comms_mcp
            print("[MCP Client] Loaded Claims and Comms MCP tools")
        except Exception as e:
            print(f"[MCP Client] Error loading tools: {e}")
    
    # --- Claims Tools ---
    
    def read_claim(self, claim_id: str) -> Optional[Dict]:
        """Read claim from MCP Claims server."""
        if not self._claims_tools:
            return None
        try:
            result_json = self._claims_tools.read_claim(claim_id)
            return json.loads(result_json)
        except Exception as e:
            print(f"[MCP Client] read_claim error: {e}")
            return None
    
    def check_fraud_patterns(self, claim_data: Dict) -> Dict:
        """Check fraud patterns via MCP Claims server."""
        if not self._claims_tools:
            return {"risk_score": 0, "reasons": ["MCP unavailable"]}
        try:
            result_json = self._claims_tools.check_fraud_patterns(json.dumps(claim_data))
            return json.loads(result_json)
        except Exception as e:
            print(f"[MCP Client] check_fraud_patterns error: {e}")
            return {"risk_score": 0, "reasons": [str(e)]}
    
    def parse_claim_pdf(self, pdf_text: str) -> Optional[Dict]:
        """Parse PDF text via MCP Claims server (LLM-enhanced)."""
        if not self._claims_tools:
            return None
        try:
            result_json = self._claims_tools.parse_claim_pdf(pdf_text)
            return json.loads(result_json)
        except Exception as e:
            print(f"[MCP Client] parse_claim_pdf error: {e}")
            return None
    
    def analyze_missing_documents(self, claim_data: Dict) -> Dict:
        """Analyze missing documents via MCP Claims server (LLM-powered)."""
        if not self._claims_tools:
            return {"missing_documents": [], "explanation": "MCP unavailable"}
        try:
            result_json = self._claims_tools.analyze_missing_documents(json.dumps(claim_data))
            return json.loads(result_json)
        except Exception as e:
            print(f"[MCP Client] analyze_missing_documents error: {e}")
            return {"missing_documents": [], "explanation": str(e)}
    
    # --- Comms Tools ---
    
    def draft_email(self, provider_id: str, claim_id: str, missing_docs: List[str]) -> Dict:
        """Draft email via MCP Comms server (uses Groq LLM)."""
        if not self._comms_tools:
            return {"subject": "N/A", "body": "MCP unavailable"}
        try:
            missing_str = ", ".join(missing_docs)
            result_json = self._comms_tools.draft_email(provider_id, claim_id, missing_str)
            return json.loads(result_json)
        except Exception as e:
            print(f"[MCP Client] draft_email error: {e}")
            return {"subject": "Error", "body": str(e)}
    
    def send_email(self, to_email: str, subject: str, body: str, 
                   sender_email: str, sender_password: str) -> Dict:
        """Send email via MCP Comms server."""
        if not self._comms_tools:
            return {"status": "ERROR", "message": "MCP unavailable"}
        try:
            result_json = self._comms_tools.send_email(
                to_email, subject, body, sender_email, sender_password
            )
            return json.loads(result_json)
        except Exception as e:
            print(f"[MCP Client] send_email error: {e}")
            return {"status": "ERROR", "message": str(e)}
    
    def analyze_fraud_with_llm(self, claim_data: Dict, existing_flags: List[str]) -> Dict:
        """Analyze fraud with LLM via MCP Comms server (uses Groq)."""
        if not self._comms_tools:
            return {"risk_level": "UNKNOWN", "analysis": "MCP unavailable"}
        try:
            flags_str = ", ".join(existing_flags) if existing_flags else "None"
            result_json = self._comms_tools.analyze_fraud_with_llm(
                json.dumps(claim_data), flags_str
            )
            return json.loads(result_json)
        except Exception as e:
            print(f"[MCP Client] analyze_fraud_with_llm error: {e}")
            return {"risk_level": "ERROR", "analysis": str(e)}


# Singleton instance
_client = None

def get_mcp_client() -> MCPToolClient:
    """Get or create the MCP client singleton."""
    global _client
    if _client is None:
        _client = MCPToolClient()
    return _client
