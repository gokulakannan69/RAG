'use client';

import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Shield, 
  MessageSquare, 
  LayoutDashboard, 
  CloudLightning, 
  Users2, 
  Fingerprint, 
  LogOut, 
  Search, 
  FileUp, 
  CheckCircle2, 
  AlertCircle, 
  RefreshCw,
  Menu,
  X
} from 'lucide-react';

interface DocumentMetadata {
  id: number;
  filename: string;
  file_type: string;
  size_bytes: number;
  allowed_role: string;
  category: string;
  snippet: string;
}

interface AuditLog {
  id: number;
  timestamp: string;
  username: string;
  role: string;
  action: string;
  query_text: string;
  access_status: string;
  latency_ms: number;
}

export default function SecureRAGDashboard() {
  const [token, setToken] = useState<string | null>(null);
  const [userRole, setUserRole] = useState<string>('Intern');
  const [username, setUsername] = useState<string>('');
  const [activeTab, setActiveTab] = useState<string>('chat');
  const [query, setQuery] = useState<string>('');
  const [messages, setMessages] = useState<any[]>([]);
  const [secStatus, setSecStatus] = useState<string>('VERIFIED CLEARANCE');
  
  // Analytics and document hooks
  const [documents, setDocuments] = useState<DocumentMetadata[]>([]);
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [stats, setStats] = useState({
    totalDocs: 100,
    totalVectors: 100,
    latency: '0 ms',
    violations: 0
  });

  // Reindexing States
  const [isReindexing, setIsReindexing] = useState(false);
  const [reindexProgress, setReindexProgress] = useState(0);
  const [reindexCurrent, setReindexCurrent] = useState('Idle');

  const [loginUser, setLoginUser] = useState('');
  const [loginPass, setLoginPass] = useState('');
  const [authError, setAuthError] = useState('');
  const [mounted, setMounted] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const fetchUserDetails = async (authToken: string) => {
    try {
      const res = await fetch('/api/auth/me', {
        headers: { 'Authorization': `Bearer ${authToken}` }
      });
      if (res.ok) {
        const data = await res.json();
        setUserRole(data.role);
        setUsername(data.username);
        
        // Welcome message
        setMessages([
          {
            sender: 'ai',
            text: `Welcome back, ${data.username}. Your role profile is established as ${data.role}. Under our strict zero-trust vector architecture, all queries you run are strictly filtered for the allowed_role == '${data.role}' partition index.`
          }
        ]);
        
        loadAnalytics();
        loadDocuments();
      }
    } catch (e) {
      localStorage.removeItem('enterprise_rag_token');
      setToken(null);
    }
  };

  useEffect(() => {
    setMounted(true);
    // Check local storage token
    const savedToken = localStorage.getItem('enterprise_rag_token');
    if (savedToken) {
      setToken(savedToken);
      fetchUserDetails(savedToken);
    }
  }, []);

  if (!mounted) {
    return <div className="min-height-screen bg-slate-50 flex items-center justify-center p-6"><div className="animate-pulse">Loading SECURE-RAG...</div></div>;
  }

  const handleLogin = async () => {
    if (!loginUser || !loginPass) {
      setAuthError('Please complete all credentials fields.');
      return;
    }
    
    try {
      const res = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: loginUser, password: loginPass })
      });
      
      if (!res.ok) throw new Error();
      
      const data = await res.json();
      setToken(data.access_token);
      localStorage.setItem('enterprise_rag_token', data.access_token);
      fetchUserDetails(data.access_token);
    } catch {
      setAuthError('Authentication failed. Check your security clearance credentials.');
    }
  };

  const handleLogout = () => {
    setToken(null);
    localStorage.removeItem('enterprise_rag_token');
  };

  const loadAnalytics = async () => {
    try {
      const res = await fetch('/api/analytics');
      if (res.ok) {
        const data = await res.json();
        setStats({
          totalDocs: data.total_documents,
          totalVectors: data.total_vectors,
          latency: `${data.average_latency_ms} ms`,
          violations: data.security_violations_count
        });
        setLogs(data.recent_audit_logs || []);
      }
    } catch {}
  };

  const loadDocuments = async () => {
    try {
      const res = await fetch('/api/documents');
      if (res.ok) {
        const data = await res.json();
        setDocuments(data.documents || []);
      }
    } catch {}
  };

  const sendQuery = async () => {
    if (!query) return;
    
    const userQuery = query;
    setQuery('');
    setMessages(prev => [...prev, { sender: 'user', text: userQuery }]);
    
    try {
      const res = await fetch('/api/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ user_query: userQuery, user_role: userRole })
      });
      
      if (res.ok) {
        const data = await res.json();
        setSecStatus(data.access_status === 'GRANTED' ? 'VERIFIED CLEARANCE // ACCESS GRANTED' : 'SECURITY CHECK // ISOLATION BLOCKED');
        setMessages(prev => [...prev, {
          sender: 'ai',
          text: data.ai_answer,
          latency: data.latency_ms,
          citations: data.retrieved_documents || []
        }]);
      }
    } catch {
      setMessages(prev => [...prev, {
        sender: 'ai',
        text: 'Internal Query Exception. Ensure the vector database is fully indexed.',
        error: true
      }]);
    }
  };

  const triggerReindexing = async () => {
    setIsReindexing(true);
    setReindexProgress(5);
    setReindexCurrent('Initializing Indexer...');
    
    try {
      await fetch('/api/reindex', { method: 'POST' });
      
      const poller = setInterval(async () => {
        const res = await fetch('/api/reindex/status');
        if (res.ok) {
          const data = await res.json();
          setReindexProgress(data.progress);
          setReindexCurrent(data.current_file);
          
          if (data.status === 'completed') {
            clearInterval(poller);
            setIsReindexing(false);
            loadAnalytics();
            loadDocuments();
          }
        }
      }, 1000);
    } catch {
      setIsReindexing(false);
    }
  };

  if (!token) {
    return (
      <div className="min-height-screen bg-slate-50 flex items-center justify-center p-6">
        <div className="bg-white border border-slate-200 rounded-2xl w-full max-w-md p-10 shadow-lg animate-fade-in">
          <div className="text-center mb-8 flex flex-col items-center">
            <Shield className="text-emerald-500 w-12 h-12 mb-3" />
            <h2 className="text-xl font-extrabold text-slate-900 tracking-tight">SECURE-RAG</h2>
            <p className="text-slate-500 text-sm">Enterprise Vector Access Platform</p>
          </div>
          
          {authError && (
            <div className="text-red-500 text-xs text-center mb-4 p-2 bg-red-50 rounded border border-red-100 flex items-center gap-2 justify-center">
              <AlertCircle className="w-4 h-4" />
              <span>{authError}</span>
            </div>
          )}

          <div className="flex flex-col gap-4 mb-6">
            <div className="flex flex-col gap-1.5">
              <label className="text-xs font-bold text-slate-500 uppercase tracking-wider">Username</label>
              <input 
                type="text" 
                value={loginUser}
                onChange={e => setLoginUser(e.target.value)}
                className="w-full border border-slate-200 rounded-lg px-4 py-2 text-sm bg-slate-50 focus:outline-none focus:border-emerald-500 focus:bg-white"
                placeholder="Enter corporate username..." 
              />
            </div>
            
            <div className="flex flex-col gap-1.5">
              <label className="text-xs font-bold text-slate-500 uppercase tracking-wider">Password</label>
              <input 
                type="password" 
                value={loginPass}
                onChange={e => setLoginPass(e.target.value)}
                className="w-full border border-slate-200 rounded-lg px-4 py-2 text-sm bg-slate-50 focus:outline-none focus:border-emerald-500 focus:bg-white"
                placeholder="Enter security password..." 
              />
            </div>
          </div>

          <button 
            onClick={handleLogin}
            className="w-full bg-slate-950 text-white rounded-lg py-2.5 font-bold text-sm hover:bg-emerald-600 transition"
          >
            Authenticate Identity
          </button>

          <div className="mt-8 border-t border-slate-100 pt-6 flex flex-col gap-3">
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Clearance Profiles</span>
            <div className="grid grid-cols-2 gap-3">
              <button 
                onClick={() => { setLoginUser('ceo_admin'); setLoginPass('password123'); }}
                className="bg-slate-50 border border-slate-200 hover:border-emerald-500 rounded-lg p-3 text-left transition hover:bg-emerald-50"
              >
                <div className="text-xs font-bold text-slate-700">CEO Clearance</div>
                <div className="text-[10px] text-slate-400">ceo_admin // Lvl 9</div>
              </button>
              
              <button 
                onClick={() => { setLoginUser('intern_dev'); setLoginPass('password123'); }}
                className="bg-slate-50 border border-slate-200 hover:border-emerald-500 rounded-lg p-3 text-left transition hover:bg-emerald-50"
              >
                <div className="text-xs font-bold text-slate-700">Intern Profile</div>
                <div className="text-[10px] text-slate-400">intern_dev // Lvl 0</div>
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col md:flex-row h-screen w-screen overflow-hidden bg-slate-50 relative">
      
      {/* Mobile Header */}
      <div className="md:hidden bg-white border-b border-slate-200 p-4 flex items-center justify-between z-20 shrink-0 shadow-sm">
        <div className="flex items-center gap-2">
          <Shield className="text-emerald-500 w-6 h-6" />
          <h1 className="font-extrabold text-sm tracking-tight text-slate-900">SECURE-RAG</h1>
        </div>
        <button onClick={() => setMobileMenuOpen(!mobileMenuOpen)} className="p-2 bg-slate-50 text-slate-600 rounded-md border border-slate-200">
          {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
        </button>
      </div>

      {/* Mobile Overlay */}
      {mobileMenuOpen && (
        <div 
          className="md:hidden fixed inset-0 bg-slate-900/50 z-20"
          onClick={() => setMobileMenuOpen(false)}
        />
      )}

      {/* Sidebar Navigation */}
      <aside className={`
        fixed md:relative z-30 w-64 bg-white border-r border-slate-200 flex flex-col h-full shrink-0 transition-transform duration-300 ease-in-out
        ${mobileMenuOpen ? 'translate-x-0 shadow-2xl' : '-translate-x-full md:translate-x-0'}
      `}>
        <div className="p-6 flex items-center justify-between gap-3 border-b border-slate-100">
          <div className="flex items-center gap-3">
            <Shield className="text-emerald-500 w-6 h-6" />
            <div>
              <h1 className="font-extrabold text-sm tracking-tight text-slate-900">SECURE-RAG</h1>
            </div>
          </div>
          <button className="md:hidden text-slate-400" onClick={() => setMobileMenuOpen(false)}>
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="p-6 bg-slate-50 border-b border-slate-100 flex flex-col gap-1">
          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Active Credentials</span>
          <span className="inline-block bg-emerald-50 text-emerald-800 text-[10px] font-bold px-2 py-0.5 rounded border border-emerald-100 self-start">
            {userRole}
          </span>
          <span className="text-xs text-slate-500 font-semibold">{username}</span>
        </div>

        <nav className="p-4 flex flex-col gap-1 grow">
          <button 
            onClick={() => { setActiveTab('chat'); setMobileMenuOpen(false); }}
            className={`flex items-center gap-3 px-3 py-2 text-xs font-semibold rounded-lg text-left ${activeTab === 'chat' ? 'bg-emerald-50 text-emerald-800' : 'text-slate-600 hover:bg-slate-100'}`}
          >
            <MessageSquare className="w-4 h-4" />
            <span>AI Secure Chat</span>
          </button>
          
          <button 
            onClick={() => { setActiveTab('dashboard'); loadAnalytics(); loadDocuments(); setMobileMenuOpen(false); }}
            className={`flex items-center gap-3 px-3 py-2 text-xs font-semibold rounded-lg text-left ${activeTab === 'dashboard' ? 'bg-emerald-50 text-emerald-800' : 'text-slate-600 hover:bg-slate-100'}`}
          >
            <LayoutDashboard className="w-4 h-4" />
            <span>Control Dashboard</span>
          </button>
          
          <button 
            onClick={() => { setActiveTab('upload'); setMobileMenuOpen(false); }}
            className={`flex items-center gap-3 px-3 py-2 text-xs font-semibold rounded-lg text-left ${activeTab === 'upload' ? 'bg-emerald-50 text-emerald-800' : 'text-slate-600 hover:bg-slate-100'}`}
          >
            <FileUp className="w-4 h-4" />
            <span>Upload Center</span>
          </button>
          

        </nav>

        <div className="p-4 border-t border-slate-100">
          <button onClick={handleLogout} className="w-full flex items-center justify-center gap-2 bg-slate-50 border border-slate-200 text-slate-600 hover:bg-red-50 hover:text-red-600 hover:border-red-200 font-bold text-xs py-2.5 rounded-lg transition-all duration-200 shadow-sm">
            <LogOut className="w-4 h-4" />
            <span>Logout Session</span>
          </button>
        </div>
      </aside>

      {/* Main Area */}
      <main className="flex-1 flex flex-col h-full overflow-hidden">
        <header className="h-14 bg-white border-b border-slate-200 flex items-center justify-between px-8">
          <div className="text-sm font-bold text-slate-900 capitalize">{activeTab} Workstation</div>
          
          <button 
            onClick={triggerReindexing}
            disabled={isReindexing}
            className="flex items-center gap-2 bg-slate-50 border border-slate-200 rounded-full px-4 py-1 text-xs font-semibold text-slate-700 hover:bg-emerald-50 hover:border-emerald-500 hover:text-emerald-800 transition"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isReindexing ? 'animate-spin' : ''}`} />
            <span>{isReindexing ? 'Reindexing Chunks...' : 'REINDEX SYSTEM'}</span>
          </button>
        </header>

        <div className="flex-1 overflow-y-auto p-8">
          {activeTab === 'chat' && (
            <div className="h-[calc(100vh-140px)] flex flex-col bg-white rounded-2xl border border-slate-200 shadow-sm overflow-hidden">
              <div className="px-6 py-3 bg-slate-50 border-b border-slate-200 flex justify-between items-center text-xs">
                <span className="font-semibold text-slate-500">Metadata Security: allowed_role == user_role</span>
                <span className={`px-2 py-0.5 rounded font-bold ${secStatus.includes('GRANTED') ? 'bg-emerald-50 text-emerald-800' : 'bg-red-50 text-red-500'}`}>
                  {secStatus}
                </span>
              </div>

              <div className="flex-1 overflow-y-auto p-6 flex flex-col gap-4">
                {messages.map((m, idx) => (
                  <div key={idx} className={`flex gap-3 max-w-3xl ${m.sender === 'user' ? 'self-end flex-row-reverse' : ''}`}>
                    <div className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold ${m.sender === 'user' ? 'bg-emerald-50 text-emerald-800' : 'bg-slate-100 text-slate-600'}`}>
                      {m.sender === 'user' ? 'U' : 'AI'}
                    </div>
                    <div className={`p-4 rounded-xl border text-sm leading-relaxed ${m.sender === 'user' ? 'bg-slate-50 border-slate-200' : 'bg-slate-50 border-slate-200'}`}>
                      <div>{m.text}</div>
                      
                      {m.citations && m.citations.length > 0 && (
                        <div className="mt-4 border-t border-dashed border-slate-200 pt-3 flex flex-col gap-1.5">
                          {m.citations.map((c: any, cidx: number) => (
                            <div key={cidx} className="bg-slate-50 border border-slate-100 rounded p-2 text-xs flex justify-between">
                              <span className="font-semibold text-slate-500">REF-{c.category.toUpperCase().replace(' ', '_')}</span>
                              <span className="text-emerald-600 font-bold">Score: {(c.score * 100).toFixed(1)}%</span>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>

              <div className="p-4 border-t border-slate-200 flex gap-4 bg-white">
                <input 
                  type="text" 
                  value={query}
                  onChange={e => setQuery(e.target.value)}
                  onKeyDown={e => e.key === 'Enter' && sendQuery()}
                  placeholder="Submit secure query to matching vectors..."
                  className="flex-1 border border-slate-200 rounded-lg px-4 py-2 text-sm focus:outline-none focus:border-emerald-500"
                />
                <button 
                  onClick={sendQuery}
                  className="bg-slate-950 text-white hover:bg-emerald-600 font-bold text-sm px-6 rounded-lg transition"
                >
                  Query
                </button>
              </div>
            </div>
          )}

          {activeTab === 'dashboard' && (
            <div className="flex flex-col gap-6">
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
                <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
                  <div className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Total Documents</div>
                  <div className="text-2xl font-extrabold text-slate-900 mt-1">{stats.totalDocs}</div>
                </div>
                <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
                  <div className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Indexed Vectors</div>
                  <div className="text-2xl font-extrabold text-slate-900 mt-1">{stats.totalVectors}</div>
                </div>
                <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
                  <div className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Avg Latency</div>
                  <div className="text-2xl font-extrabold text-slate-900 mt-1">{stats.latency}</div>
                </div>
                <div className="bg-white border border-slate-200 rounded-xl p-5 shadow-sm">
                  <div className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Breach Violations</div>
                  <div className="text-2xl font-extrabold text-red-500 mt-1">{stats.violations}</div>
                </div>
              </div>

              <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden">
                <div className="px-6 py-4 border-b border-slate-100 font-bold text-sm text-slate-900">Document Elements (Exactly 100 Files)</div>
                <div className="max-h-[400px] overflow-y-auto">
                  <table className="w-full text-left text-sm border-collapse">
                    <thead>
                      <tr className="bg-slate-50 border-b border-slate-200 text-xs font-bold text-slate-400 uppercase tracking-wider">
                        <th className="px-6 py-3">Doc Code</th>
                        <th className="px-6 py-3">Filename</th>
                        <th className="px-6 py-3">Clearance Target</th>
                        <th className="px-6 py-3">Category</th>
                        <th className="px-6 py-3">Snippet Excerpt</th>
                      </tr>
                    </thead>
                    <tbody>
                      {documents.map((d) => (
                        <tr key={d.id} className="border-b border-slate-100 text-slate-700">
                          <td className="px-6 py-3.5 font-bold text-emerald-600">REF-{d.id}</td>
                          <td className="px-6 py-3.5">{d.filename}</td>
                          <td className="px-6 py-3.5"><span className="bg-emerald-50 text-emerald-800 text-[10px] font-bold px-2 py-0.5 rounded border border-emerald-100">{d.allowed_role}</span></td>
                          <td className="px-6 py-3.5">{d.category}</td>
                          <td className="px-6 py-3.5 truncate max-w-xs">{d.snippet}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'upload' && (
            <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden p-10 flex flex-col items-center justify-center min-h-[400px]">
              <FileUp className="w-16 h-16 text-slate-200 mb-6" />
              <h2 className="text-2xl font-extrabold text-slate-900 mb-3">Secure Upload Center</h2>
              <p className="text-slate-500 text-sm max-w-md text-center mb-8 leading-relaxed">
                Manually ingest classified operations data into the Qdrant Vector database. Please ensure you select the appropriate clearance role before injection to enforce strict RBAC isolation boundaries.
              </p>
              
              <div className="w-full max-w-md bg-slate-50 border border-slate-200 rounded-xl p-6 flex flex-col gap-4">
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1">Target Clearance Level</label>
                  <select className="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm bg-white focus:outline-emerald-500">
                    <option>CEO</option>
                    <option>VP</option>
                    <option>Director</option>
                    <option>General Manager</option>
                    <option>Department Manager</option>
                    <option>Team Lead</option>
                    <option>Senior Developer</option>
                    <option>Mid-Level Developer</option>
                    <option>Junior Developer</option>
                    <option>Intern</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1">Document Source</label>
                  <input type="file" className="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm bg-white file:mr-4 file:py-1 file:px-3 file:rounded-md file:border-0 file:text-xs file:font-semibold file:bg-slate-100 file:text-slate-700 hover:file:bg-slate-200" />
                </div>
                <button className="w-full bg-slate-900 text-white font-bold py-2.5 rounded-lg shadow hover:bg-emerald-600 transition flex items-center justify-center gap-2 mt-2">
                  <FileUp className="w-4 h-4" />
                  Inject into Qdrant
                </button>
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
