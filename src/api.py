from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
import asyncio
import sys
import os
from typing import AsyncGenerator, Optional, Dict, Any

# Add project root to path so 'src' module can be found
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.agent import app as agent_app
from src.state import ClaimState
from src.tools.pdf_parser import parse_claim_pdf

app = FastAPI(title="Claims Agent API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, lock this down to the Next.js URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ClaimRequest(BaseModel):
    claim_id: Optional[str] = None
    claim_data: Optional[Dict[str, Any]] = None # Direct data injection from file upload
    provider_email: str = None
    sender_email: str = None
    sender_password: str = None

async def event_generator(claim_id: str = None, claim_data: Dict = None, provider_email: str = None, sender_email: str = None, sender_password: str = None) -> AsyncGenerator[str, None]:
    """
    Streams events from the LangGraph agent to the client via SSE.
    """
    # If claim_data is provided (from file upload), we use it as raw_input
    # If claim_id is provided, we use it for lookup
    
    cid = claim_data.get("id", "uploaded_claim") if claim_data else (claim_id or "unknown")

    initial_state = {
        "claim_id": cid,
        "raw_input": claim_data, # Inject uploaded data here
        "provider_email": provider_email,
        "sender_email": sender_email,
        "sender_password": sender_password
    }
    
    try:
        # LangGraph stream returns an iterator of events
        # We wrap it to be async-friendly if needed, but app.stream is synchronous usually
        # For true async streaming, we might need to use app.astream if available, 
        # but let's stick to the synchronous stream wrapped in a generator for now.
        
        # Note: In a real async environment, we should use app.astream
        async for output in agent_app.astream(initial_state):
             for node_name, state_update in output.items():
                # Construct a clean event object
                event_data = {
                    "node": node_name,
                    "state": state_update # This contains the updates (status, tool input/output implicitly in state)
                }
                
                # Format as Server-Sent Event (SSE)
                # print(f"[DEBUG] Yielding event for node: {node_name}")
                yield f"data: {json.dumps(event_data, default=json_serializer)}\n\n"
                
                # Simulate a small delay for visual effect in the UI
                await asyncio.sleep(0.5)
                
        # Send a final 'done' event
        yield f"data: {json.dumps({'type': 'end', 'status': 'completed'})}\n\n"

    except Exception as e:
        error_data = {"type": "error", "message": str(e)}
        yield f"data: {json.dumps(error_data)}\n\n"

def json_serializer(obj):
    if isinstance(obj, BaseModel):
        return obj.model_dump()
    raise TypeError(f"Type {type(obj)} not serializable") 

@app.post("/stream_agent")
async def stream_agent(request: ClaimRequest):
    """
    Endpoint to trigger the agent and stream results.
    """
    return StreamingResponse(
        event_generator(
            request.claim_id, 
            request.claim_data,
            request.provider_email,
            request.sender_email,
            request.sender_password
        ),
        media_type="text/event-stream"
    )

@app.get("/")
def root():
    return {"status": "Agentic Claims API is running", "docs": "/docs"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/upload_claim")
async def upload_claim(
    file: UploadFile = File(...),
    provider_email: str = Form(None),
    sender_email: str = Form(None),
    sender_password: str = Form(None)
):
    """
    Endpoint to upload a PDF claim form and stream agent processing.
    """
    # Read file
    content = await file.read()
    
    # Parse PDF
    claim_data = parse_claim_pdf(content)
    
    if not claim_data:
        raise HTTPException(status_code=400, detail="Could not parse the PDF file")
    
    return StreamingResponse(
        event_generator(
            claim_id=claim_data.get("id"),
            claim_data=claim_data,
            provider_email=provider_email,
            sender_email=sender_email,
            sender_password=sender_password
        ),
        media_type="text/event-stream"
    )

# --- Resume Agent Endpoint ---
from src.tools import provider_comms

class ResumeRequest(BaseModel):
    claim_id: str = "unknown"
    missing_documents: list = []
    provider_id: str = "PROV-UNKNOWN"
    provider_email: str
    sender_email: str
    sender_password: str

@app.post("/resume_agent")
async def resume_agent(request: ResumeRequest):
    """
    Resume agent workflow after user provides email credentials.
    Directly triggers the outreach step.
    """
    result = provider_comms.send_request(
        provider_id=request.provider_id,
        missing_items=request.missing_documents,
        claim_id=request.claim_id,
        to_email=request.provider_email,
        sender_email=request.sender_email,
        sender_password=request.sender_password
    )
    
    # Return the outreach result as JSON
    return {"status": "outreach_complete", "outreach_result": result}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
