# Agentic AI Claims Processor (MCP + LangGraph)

A production-ready **Agentic AI Application** that autonomously processes medical claims, detects fraud using a two-tier AI system, and handles missing evidence workflows with human-in-the-loop interaction.

Built with **LangGraph**, **Model Context Protocol (MCP)**, **Groq (Llama 3)**, **FastAPI**, and **Next.js**.

## ⚡ Quick Start

```bash
# 1. Clone and setup
git clone <your-repo-url>
cd MCP_Project1

# 2. Install dependencies
pip install -r requirements.txt
cd frontend && npm install && cd ..

# 3. Configure environment
cp .env.example .env
# Edit .env and add your GROQ_API_KEY

# 4. Run the application
# Windows: Double-click start_app.bat
# Or manually: python src/api.py & cd frontend && npm run dev
```

Open `http://localhost:3000` to start processing claims.

## 🚀 Key Features

*   **Autonomous Agent**: Loops through Intake, Fraud Check, Evidence Analysis, and Outreach.
*   **Two-Tier Fraud Detection**: Combines strict rule-based pre-checks with LLM analysis to eliminate hallucinations.
*   **MCP Architecture**: Uses modular MCP Servers (`claims_mcp`, `comms_mcp`) for tools.
*   **Human-in-the-Loop**: Pauses execution when documents are missing, waits for user input, and resumes statefully.
*   **Real-Time UI**: Live streaming of agent "thoughts" via Server-Sent Events (SSE).

## 📂 Project Structure

```bash
MCP_Project1/
├── src/
│   ├── agent.py            # LangGraph State Machine
│   ├── api.py              # FastAPI Backend + SSE
│   ├── mcp_client.py       # wrapper for MCP tools
│   ├── mcp_servers/        # Independent MCP Servers
│   │   ├── claims_mcp.py   # Claims DB + Fraud Logic
│   │   └── comms_mcp.py    # Email + LLM Logic
│   └── tools/              # Shared utilities
├── frontend/               # Next.js 14 Application
├── data/                   # Sample claim PDFs
├── scripts/                # Helper scripts
└── walkthrough.md          # DETAILED ARCHITECTURE DOCS
```

## 🛠️ Installation

### Prerequisites
*   Python 3.10+
*   Node.js 18+
*   [Groq API Key](https://console.groq.com/keys) (free tier available)

### Backend Setup
```bash
# Setup virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Configure Environment
cp .env.example .env
# Edit .env and add your GROQ_API_KEY
```

### Frontend Setup
```bash
cd frontend
npm install
```

## 📖 Usage Examples

### Example 1: Process a Standard Claim
1. Start the application (see Quick Start)
2. Upload a PDF claim form via the UI
3. Watch the agent process through: **Intake → Fraud Check → Evidence Analysis → Decision**
4. Result: Claim approved or denied with explanation

### Example 2: Missing Documents Workflow
1. Upload a claim with missing MRI/imaging report
2. Agent pauses at Evidence Analysis, requesting missing documents
3. Enter provider email credentials in the modal
4. Agent sends professional outreach email and resumes

### Example 3: Fraud Detection
Upload the sample fraud claim (`data/sample_fraud_claim.pdf`) to see:
- Two-tier fraud detection in action
- Rule-based pre-checks catching suspicious indicators
- Automatic denial with detailed reasoning

## 📡 API Documentation

The backend provides auto-generated interactive API docs:

| Endpoint | Description |
|----------|-------------|
| `GET /docs` | **Swagger UI** - Interactive API documentation |
| `GET /redoc` | **ReDoc** - Alternative API documentation |
| `GET /health` | Health check endpoint |
| `POST /upload_claim` | Upload PDF and stream agent processing |
| `POST /stream_agent` | Process claim by ID with SSE streaming |
| `POST /resume_agent` | Resume paused workflow after user input |

Start the backend and visit: **http://localhost:8000/docs**

## 🏃‍♂️ Running the App

### Option A: One-Click Start (Windows)
Double-click `start_app.bat`.

### Option B: Manual Start
**Backend:**
```bash
python src/api.py
```

**Frontend:**
```bash
cd frontend
npm run dev
```

## 🔧 Troubleshooting

### Common Issues

**1. `GROQ_API_KEY not set` error**
```bash
# Ensure .env file exists with your key
cp .env.example .env
# Edit .env: GROQ_API_KEY=gsk_your_key_here
```

**2. Port 8000 already in use**
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <pid> /F

# Linux/Mac
lsof -i :8000
kill -9 <pid>
```

**3. Frontend can't connect to backend**
- Ensure backend is running on `http://localhost:8000`
- Check CORS settings in `src/api.py` if using different ports

**4. PDF parsing fails**
- Ensure `PyMuPDF` is installed: `pip install PyMuPDF`
- Check PDF is not password-protected

**5. Email outreach not working**
- For Gmail, you need an [App Password](https://support.google.com/accounts/answer/185833)
- Regular passwords won't work with SMTP

## 📖 Architecture Documentation
See [walkthrough.md](./walkthrough.md) for a deep dive into the **Agentic Architecture**, **Tech Stack**, and **Unique Features**.

## 🛡️ Security
*   **API Keys**: Never commit `.env` files. `GROQ_API_KEY` is loaded from environment variables only.
*   **Logic**: Critical decisions (Fraud) use a rule-based fallback to prevent AI manipulation.
*   **CORS**: Lock down `allow_origins` in production.

## 📄 License
MIT License - see [LICENSE](./LICENSE) for details.

## 🤝 Contributing
Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request
