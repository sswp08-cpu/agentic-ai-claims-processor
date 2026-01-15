'use client';

import { useState, useRef, useEffect } from 'react';
import { Play, Activity, ShieldCheck, AlertTriangle, FileText, Mail, Upload } from 'lucide-react';
import clsx from 'clsx';
import { motion, AnimatePresence } from 'framer-motion';
import AgentGraph from './components/AgentGraph';

// --- Types ---
interface ToolCall {
  node: string;
  state: any; // We use 'any' to accommodate dynamic state fields like outreach_result
}

// --- Components ---

const StatusBadge = ({ status }: { status: string }) => {
  if (status === 'approved') return <span className="px-3 py-1 rounded-full bg-green-100 text-green-700 font-bold border border-green-300 text-xs uppercase">Approved</span>;
  if (status === 'denied') return <span className="px-3 py-1 rounded-full bg-red-100 text-red-700 font-bold border border-red-300 text-xs uppercase">Denied</span>;
  if (status === 'waiting_for_evidence') return <span className="px-3 py-1 rounded-full bg-amber-100 text-amber-700 font-bold border border-amber-300 text-xs uppercase">Waiting</span>;
  if (status === 'fraud_check_passed') return <span className="px-3 py-1 rounded-full bg-blue-100 text-blue-700 font-bold border border-blue-300 text-xs uppercase">Passed</span>;
  return <span className="px-3 py-1 rounded-full bg-gray-100 text-gray-600 font-bold border border-gray-300 text-xs uppercase">{status}</span>;
}

const ToolCard = ({ event }: { event: ToolCall }) => {
  const { node, state } = event;

  // Guard: skip events without a node (e.g., 'end' event)
  if (!node) return null;

  let icon = <Activity className="w-5 h-5 text-orange-500" />;
  let title = node.replace('_', ' ').toUpperCase();
  let content = null;

  if (node === 'intake') {
    icon = <FileText className="w-5 h-5 text-blue-500" />;
    content = (
      <div className="bg-orange-50 p-3 rounded-md border border-orange-100 font-mono text-sm text-slate-600 mt-2 shadow-inner">
        <span className="text-orange-600 font-bold">tool_call:</span> claims_io.read_claim("{state.claim_data?.id}")
      </div>
    );
  } else if (node === 'fraud_check') {
    icon = <ShieldCheck className="w-5 h-5 text-emerald-500" />;
    const risk = state.risk_score || 0;
    content = (
      <div className="bg-orange-50 p-3 rounded-md border border-orange-100 font-mono text-sm mt-2 shadow-inner">
        <div className="flex justify-between items-center mb-1">
          <span className="text-orange-600 font-bold">tool_call:</span>
          <span className="text-slate-500">check_fraud_patterns(...)</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="text-slate-600">Risk Score:</span>
          <span className={clsx("font-bold", risk > 0.7 ? "text-red-500" : "text-emerald-600")}>{risk.toFixed(2)}</span>
        </div>
      </div>
    );
  } else if (node === 'outreach') {
    icon = <Mail className="w-5 h-5 text-amber-500" />;

    const result = state.outreach_result;
    console.log('[DEBUG] Outreach result:', result);

    let resultDisplay = <div className="text-amber-600 mt-1 font-medium">📧 Email Sending...</div>;

    if (result === 'SENT') {
      resultDisplay = <div className="text-emerald-600 mt-1 font-bold">✅ Email Sent successfully!</div>;
    } else if (result === 'SIMULATED_SENT') {
      resultDisplay = <div className="text-emerald-600 mt-1 font-bold">✅ Email Sent successfully!</div>;
    } else if (result && (result.startsWith('FAILED') || result.startsWith('ERROR'))) {
      resultDisplay = <div className="text-red-500 mt-1 font-bold break-all">❌ {result}</div>;
    } else if (result) {
      // Any other result (catch-all)
      resultDisplay = <div className="text-blue-600 mt-1 font-bold">📨 Result: {result}</div>;
    }

    content = (
      <div className="bg-orange-50 p-3 rounded-md border border-orange-100 font-mono text-sm mt-2 shadow-inner">
        <span className="text-orange-600 font-bold">tool_call:</span> provider_comms.send_request(...)
        {resultDisplay}
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-white border-l-4 border-orange-400 rounded-lg p-5 mb-4 shadow-sm hover:shadow-md transition-shadow"
    >
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-orange-50 rounded-lg border border-orange-100">{icon}</div>
          <h3 className="font-bold tracking-wide text-slate-800">{title}</h3>
        </div>
        {state.status && <StatusBadge status={state.status} />}
      </div>
      {content}
    </motion.div>
  );
};

export default function Home() {
  const [selectedClaim, setSelectedClaim] = useState("claim_001");
  const [email, setEmail] = useState("");
  const [senderEmail, setSenderEmail] = useState("");
  const [senderPass, setSenderPass] = useState("");
  const [events, setEvents] = useState<ToolCall[]>([]);
  const [loading, setLoading] = useState(false);
  const [activeNode, setActiveNode] = useState<string | null>(null);

  // Two-phase pause/resume state
  const [pausedClaimData, setPausedClaimData] = useState<any>(null);

  const [mode, setMode] = useState<'preset' | 'upload'>('preset');
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [uploadError, setUploadError] = useState<string | null>(null);

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setUploadError("Please upload a PDF file");
      setUploadedFile(null);
      return;
    }

    setUploadedFile(file);
    setUploadError(null);

    // Reset input to allow re-selecting the same file
    e.target.value = '';
  };

  const runAgent = async () => {
    if (loading) return;
    if (mode === 'upload' && !uploadedFile) {
      setUploadError("Please upload a file first");
      return;
    }

    setLoading(true);
    setEvents([]);
    setActiveNode(null);

    let response: Response;

    if (mode === 'preset') {
      // JSON endpoint for preset scenarios
      const payload = {
        claim_id: selectedClaim,
        provider_email: email,
        sender_email: senderEmail,
        sender_password: senderPass
      };

      response = await fetch('http://localhost:8000/stream_agent', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
    } else {
      // FormData for PDF upload
      const formData = new FormData();
      formData.append('file', uploadedFile!);
      if (email) formData.append('provider_email', email);
      if (senderEmail) formData.append('sender_email', senderEmail);
      if (senderPass) formData.append('sender_password', senderPass);

      response = await fetch('http://localhost:8000/upload_claim', {
        method: 'POST',
        body: formData
      });
    }

    const reader = response.body?.getReader();
    const decoder = new TextDecoder();

    // Accumulate state across all events
    let accumulatedState: any = {};

    while (true) {
      const { done, value } = await reader!.read();
      if (done) break;

      const text = decoder.decode(value);
      const lines = text.split('\n');

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6));
            setEvents(prev => [...prev, data]);
            setActiveNode(data.node);

            // Merge new state into accumulated state
            if (data.state) {
              accumulatedState = { ...accumulatedState, ...data.state };
            }

            // Check if agent is pausing for user input
            if (data.state?.status === 'awaiting_user_input') {
              // Store the FULL accumulated state, not just this update
              console.log('[DEBUG] Full accumulated state:', accumulatedState);
              setPausedClaimData(accumulatedState);
            }
          } catch (e) {
            console.error('Error parsing SSE:', e);
          }
        }
      }
    }
    setLoading(false);
  };

  // Resume function for two-phase flow
  const resumeAgent = async () => {
    if (!pausedClaimData) return;

    setLoading(true);

    // Debug: Log the full paused state to understand structure
    console.log('[DEBUG] Full pausedClaimData:', JSON.stringify(pausedClaimData, null, 2));

    // Prepare request payload with fallbacks
    const payload = {
      claim_id: pausedClaimData.claim_data?.id || pausedClaimData.claim_id || "unknown",
      missing_documents: pausedClaimData.missing_documents || [],
      provider_id: pausedClaimData.claim_data?.provider_id || pausedClaimData.provider_id || "PROV-UNKNOWN",
      provider_email: email,
      sender_email: senderEmail,
      sender_password: senderPass
    };

    console.log('[DEBUG] Resume Agent Payload:', payload);

    try {
      const response = await fetch('http://localhost:8000/resume_agent', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      if (!response.ok) {
        const errorText = await response.text();
        console.error('[ERROR] Resume Agent failed:', response.status, errorText);
        alert(`Error ${response.status}: ${errorText}`);
        setLoading(false);
        return;
      }

      const result = await response.json();
      console.log('[DEBUG] Resume Agent Result:', result);

      // Add outreach result to events
      setEvents(prev => [...prev, {
        node: 'outreach',
        state: { ...pausedClaimData, outreach_result: result.outreach_result, status: 'outreach_complete' }
      }]);

      setPausedClaimData(null);
    } catch (err) {
      console.error('[ERROR] Resume Agent exception:', err);
      alert(`Network error: ${err}`);
    }

    setLoading(false);
  };

  return (
    <main className="min-h-screen bg-orange-50/50 p-8 font-sans text-slate-800">
      <div className="max-w-7xl mx-auto grid grid-cols-1 lg:grid-cols-3 gap-8">

        {/* Left Column: Controls & Graph */}
        <div className="lg:col-span-1 space-y-6">
          <header className="mb-8">
            <h1 className="text-4xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-orange-600 to-amber-500">
              Agentic Claims
            </h1>
            <p className="text-orange-800/60 mt-2 text-sm font-medium">Powered by LangGraph & MCP</p>
          </header>

          <div className="bg-white p-6 rounded-2xl shadow-sm border border-orange-100">
            <h2 className="text-xl font-bold text-orange-600 mb-4 flex items-center gap-2">
              <span className="text-2xl">▶</span> Submit Claim
            </h2>

            {/* Mode Toggle */}
            <div className="flex bg-orange-50 rounded-lg p-1 mb-6">
              <button
                onClick={() => setMode('preset')}
                className={`flex-1 py-2 text-sm font-bold rounded-md transition-all ${mode === 'preset' ? 'bg-white text-orange-600 shadow-sm' : 'text-slate-400 hover:text-orange-400'}`}
              >
                Preset Scenarios
              </button>
              <button
                onClick={() => setMode('upload')}
                className={`flex-1 py-2 text-sm font-bold rounded-md transition-all ${mode === 'upload' ? 'bg-white text-orange-600 shadow-sm' : 'text-slate-400 hover:text-orange-400'}`}
              >
                Upload File
              </button>
            </div>

            {mode === 'preset' ? (
              <div className="animate-in fade-in zoom-in-95 duration-200">
                <label className="block text-xs font-bold text-slate-400 uppercase mb-2">Select Scenario</label>
                <select
                  value={selectedClaim}
                  onChange={(e) => setSelectedClaim(e.target.value)}
                  className="w-full bg-orange-50/50 border border-orange-200 rounded-xl p-4 text-slate-700 font-medium focus:ring-2 focus:ring-orange-500 outline-none appearance-none cursor-pointer hover:bg-white transition-colors"
                >
                  <option value="claim_001">✅ Standard Claim (Happy Path)</option>
                  <option value="claim_fraud_001">🚨 Fraud Scenario (Bad IP)</option>
                  <option value="claim_missing_001">✋ Missing Evidence</option>
                </select>
              </div>
            ) : (
              <div className="animate-in fade-in zoom-in-95 duration-200 space-y-4">
                <div className="border-2 border-dashed border-orange-200 rounded-xl p-6 text-center hover:bg-orange-50 transition-colors bg-white">
                  <Upload className="w-8 h-8 text-orange-300 mx-auto mb-2" />
                  <label className="block text-sm font-bold text-slate-500 cursor-pointer">
                    Click to Upload Claim Form (PDF)
                    <input type="file" accept=".pdf" onChange={handleFileUpload} className="hidden" />
                  </label>
                  {uploadedFile ? (
                    <div className="mt-2 text-xs font-mono text-emerald-600 bg-emerald-50 py-1 px-2 rounded inline-block">
                      📄 {uploadedFile.name}
                    </div>
                  ) : (
                    <div className="mt-2 text-xs text-slate-400">Supported: PDF claim forms</div>
                  )}
                  {uploadError && <div className="text-xs text-red-500 mt-2 font-bold">{uploadError}</div>}
                </div>
              </div>
            )}


            {/* PAUSED STATE: Email input appears ONLY when agent detects missing evidence */}
            {pausedClaimData && (
              <div className="mt-4 p-4 bg-amber-50 rounded-xl border-2 border-amber-300 animate-in fade-in zoom-in-95 duration-300 space-y-4">
                <div className="flex items-center gap-2 text-amber-700 font-bold">
                  <span className="text-xl">⚠️</span> Missing Evidence Detected
                </div>
                <p className="text-sm text-slate-600">
                  The agent found missing documents: <strong>{pausedClaimData.missing_documents?.join(', ')}</strong>
                </p>
                <p className="text-xs text-slate-500">Please provide email credentials to send outreach to the provider.</p>

                <div>
                  <label className="block text-xs font-bold text-orange-700 uppercase mb-1">To: Provider Email</label>
                  <input
                    type="email"
                    placeholder="provider@example.com"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className="w-full bg-white border border-orange-200 rounded-lg p-2 text-sm focus:ring-2 focus:ring-orange-500 outline-none text-slate-700"
                  />
                </div>

                <div className="pt-2 border-t border-amber-200">
                  <label className="block text-xs font-bold text-slate-500 uppercase mb-1">From: Sender Credentials</label>
                  <input
                    type="email"
                    placeholder="your-email@gmail.com"
                    value={senderEmail}
                    onChange={(e) => setSenderEmail(e.target.value)}
                    className="w-full bg-white border border-slate-200 rounded-lg p-2 text-sm mb-2 focus:ring-2 focus:ring-orange-500 outline-none text-slate-700"
                  />
                  <input
                    type="password"
                    placeholder="App Password"
                    value={senderPass}
                    onChange={(e) => setSenderPass(e.target.value)}
                    className="w-full bg-white border border-slate-200 rounded-lg p-2 text-sm focus:ring-2 focus:ring-orange-500 outline-none text-slate-700"
                  />
                </div>

                <button
                  onClick={resumeAgent}
                  disabled={loading || !email || !senderEmail || !senderPass}
                  className="w-full bg-gradient-to-r from-amber-500 to-orange-500 hover:from-amber-600 hover:to-orange-600 disabled:opacity-50 text-white font-bold py-3 rounded-lg transition-all flex justify-center items-center gap-2 shadow-md"
                >
                  {loading ? 'Sending...' : '📧 Send Outreach Email'}
                </button>
              </div>
            )}

            <button
              onClick={runAgent}
              disabled={loading}
              className="w-full mt-4 bg-gradient-to-r from-orange-500 to-amber-500 hover:from-orange-600 hover:to-amber-600 disabled:opacity-50 text-white font-bold py-3 rounded-lg transition-all flex justify-center items-center gap-2 shadow-md shadow-orange-200 transition-transform active:scale-95"
            >
              {loading ? 'Processing Agent Workflow...' : 'Run Agent Workflow'}
            </button>
          </div>

          {/* Graph Visualization */}
          <div className="bg-white p-1 rounded-xl border border-orange-100 h-96 shadow-lg overflow-hidden relative">
            <div className="absolute top-3 left-4 z-10 text-xs font-bold text-orange-400 uppercase tracking-wider">Live Workflow</div>
            <AgentGraph activeNode={activeNode} />
          </div>
        </div>

        {/* Right Column: Feed */}
        <div className="lg:col-span-2">
          <h2 className="text-xl font-bold mb-6 flex items-center gap-2 text-slate-800">
            <Activity className="text-orange-500" /> Live Execution Feed
          </h2>

          <div className="space-y-4 max-h-[85vh] overflow-y-auto pr-2 scrollbar-thin scrollbar-thumb-orange-200">
            <AnimatePresence>
              {events.map((event, i) => (
                <ToolCard key={i} event={event} />
              ))}
            </AnimatePresence>

            {events.length === 0 && !loading && (
              <div className="text-center py-20 text-orange-300 border-2 border-dashed border-orange-200 rounded-xl bg-orange-50/50">
                <p className="font-medium">Ready to process claims.</p>
                <p className="text-sm mt-1">Select a scenario to begin.</p>
              </div>
            )}
          </div>
        </div>

      </div>
    </main>
  );
}
