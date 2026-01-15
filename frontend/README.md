# Claims Processor Frontend

The frontend for the **Agentic AI Claims Processor**, built with Next.js 14 and Tailwind CSS.

## 🏗️ Architecture

```
frontend/
├── app/
│   ├── page.tsx          # Main claims processing UI
│   ├── layout.tsx         # Root layout with fonts
│   ├── globals.css        # Global styles
│   └── components/        # Reusable UI components
├── public/                # Static assets
└── package.json           # Dependencies
```

## ✨ Key Features

- **Real-Time SSE Streaming**: Live visualization of agent "thoughts" as they process
- **PDF Upload**: Drag-and-drop claim form upload with parsing
- **Agent Graph Visualization**: Mermaid.js-powered state machine diagram
- **Human-in-the-Loop Modal**: Interactive prompts for missing document workflows
- **Responsive Design**: Works on desktop and mobile

## 🛠️ Tech Stack

| Technology | Purpose |
|------------|---------|
| Next.js 14 | React framework with App Router |
| React 19 | UI library |
| Tailwind CSS 4 | Utility-first styling |
| Framer Motion | Smooth animations |
| Lucide React | Icon library |
| Mermaid.js | Graph visualization |

## 📦 Setup

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build
```

## 🔗 Backend Connection

The frontend connects to the FastAPI backend at `http://localhost:8000`. 

Key API endpoints used:
- `POST /upload_claim` - Upload PDF and stream processing
- `POST /stream_agent` - Process claim with SSE
- `POST /resume_agent` - Resume paused workflows

## 📁 Main Components

### `page.tsx`
The main claims processing interface:
- File upload dropzone
- Agent thought stream display
- Workflow state visualization
- Email credentials modal for outreach

### Graph Visualization
Uses Mermaid.js to render the LangGraph state machine:
```
intake → fraud_check → evidence_check → outreach → decision
```

## 🎨 Styling

Uses Tailwind CSS with custom theme configuration. Key design elements:
- Dark mode support
- Glassmorphism cards
- Smooth transitions
- Responsive grid layouts
