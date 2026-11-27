
import { useState } from "react";
import {
  ShieldCheck, Upload, FileText, Search, AlertTriangle,
  CheckCircle2, Loader2, LayoutDashboard, History,
  Settings, ChevronRight, Sparkles, X, Building2
} from "lucide-react";
import "./App.css";

const API = "http://127.0.0.1:8000";

export default function App() {
  const [mode, setMode] = useState("manual");
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [file, setFile] = useState(null);

  const [form, setForm] = useState({
    company_name: "",
    job_title: "",
    company_profile: "",
    job_description: "",
    requirements: "",
    benefits: "",
    location: "",
    salary: "",
    email: "",
    website: ""
  });

  const update = (key, value) =>
    setForm((prev) => ({ ...prev, [key]: value }));

  async function analyzeManual(e) {
    e.preventDefault();
    setLoading(true);
    setResult(null);
    setError("");

    try {
      const response = await fetch(`${API}/api/analyze/manual`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form)
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Analysis failed");
      setResult(data);
    } catch (err) {
      setError(err.message || "Cannot connect to backend.");
    } finally {
      setLoading(false);
    }
  }

  async function analyzeFile() {
    if (!file) return;

    setLoading(true);
    setResult(null);
    setError("");

    try {
      const body = new FormData();
      body.append("file", file);

      const response = await fetch(`${API}/api/analyze/upload`, {
        method: "POST",
        body
      });

      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Analysis failed");
      setResult(data);
    } catch (err) {
      setError(err.message || "Cannot connect to backend.");
    } finally {
      setLoading(false);
    }
  }

  function reset() {
    setResult(null);
    setError("");
    setFile(null);
    setForm({
      company_name: "",
      job_title: "",
      company_profile: "",
      job_description: "",
      requirements: "",
      benefits: "",
      location: "",
      salary: "",
      email: "",
      website: ""
    });
  }

  return (
    <div className="app">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon"><ShieldCheck size={23}/></div>
          <div>
            <h2>Verify<span>AI</span></h2>
            <small>INTELLIGENCE PLATFORM</small>
          </div>
        </div>

        <div className="nav-label">WORKSPACE</div>
        <div className="nav-item active"><LayoutDashboard size={18}/> Overview</div>
        <div className="nav-item"><Search size={18}/> Analyze information</div>
        <div className="nav-item"><History size={18}/> History</div>

        <div className="sidebar-bottom">
          <div className="trust-card">
            <ShieldCheck size={20}/>
            <strong>Stay informed.<br/>Stay protected.</strong>
            <p>Analyze suspicious job offers before taking action.</p>
          </div>
          <div className="nav-item"><Settings size={18}/> Settings</div>
          <div className="profile">
            <div className="avatar">V</div>
            <div><strong>Verify AI</strong><small>AI Analysis System</small></div>
          </div>
        </div>
      </aside>

      <main className="main">
        <header className="topbar">
          <div className="breadcrumb">Workspace <ChevronRight size={14}/> <b>Analysis</b></div>
          <div className="top-status"><span/> System operational</div>
        </header>

        <div className="content">
          <section className="welcome">
            <div>
              <div className="eyebrow"><Sparkles size={15}/> AI-POWERED ANALYSIS</div>
              <h1>Verify before you <span>trust.</span></h1>
              <p>Analyze job offers and company information to identify suspicious patterns.</p>
            </div>
            <div className="welcome-shield"><ShieldCheck size={46}/></div>
          </section>

          <div className="stats">
            <div className="stat-card">
              <div className="stat-icon blue"><ShieldCheck size={20}/></div>
              <div><small>AI ENGINE</small><h3>Active</h3><span className="green-text">Model loaded</span></div>
            </div>
            <div className="stat-card">
              <div className="stat-icon violet"><Sparkles size={20}/></div>
              <div><small>MODEL</small><h3>Linear SVM</h3><span>TF-IDF analysis</span></div>
            </div>
            <div className="stat-card">
              <div className="stat-icon teal"><Search size={20}/></div>
              <div><small>ANALYSIS</small><h3>Smart scan</h3><span>Text & documents</span></div>
            </div>
          </div>

          <div className="workspace">
            <section className="analyzer">
              <div className="section-heading">
                <div>
                  <h2>Analyze information</h2>
                  <p>Submit a job posting or company information</p>
                </div>
                <span className="secure"><ShieldCheck size={14}/> Secure analysis</span>
              </div>

              <div className="tabs">
                <button className={mode === "manual" ? "tab selected" : "tab"} onClick={() => setMode("manual")}><FileText size={16}/> Manual entry</button>
                <button className={mode === "upload" ? "tab selected" : "tab"} onClick={() => setMode("upload")}><Upload size={16}/> Upload document</button>
              </div>

              {mode === "manual" ? (
                <form onSubmit={analyzeManual}>
                  <div className="form-grid">
                    <Field label="Company name" icon={<Building2 size={15}/>} value={form.company_name} onChange={v => update("company_name", v)} placeholder="Company name"/>
                    <Field label="Job title" value={form.job_title} onChange={v => update("job_title", v)} placeholder="e.g. Data Analyst"/>
                    <Field label="Location" value={form.location} onChange={v => update("location", v)} placeholder="City, country"/>
                    <Field label="Salary offered" value={form.salary} onChange={v => update("salary", v)} placeholder="Salary range"/>
                    <Field label="Recruiter email" value={form.email} onChange={v => update("email", v)} placeholder="recruiter@company.com"/>
                    <Field label="Company website" value={form.website} onChange={v => update("website", v)} placeholder="https://"/>
                  </div>

                  <TextArea label="Company profile" value={form.company_profile} onChange={v => update("company_profile", v)} placeholder="What does the company do?"/>
                  <TextArea label="Job description" value={form.job_description} onChange={v => update("job_description", v)} placeholder="Paste the complete job description here..." required/>
                  <TextArea label="Requirements" value={form.requirements} onChange={v => update("requirements", v)} placeholder="Skills, qualifications and experience"/>
                  <TextArea label="Benefits" value={form.benefits} onChange={v => update("benefits", v)} placeholder="Benefits and additional details"/>

                  <button className="analyze-btn" disabled={loading}>
                    {loading ? <><Loader2 className="spin"/> Analyzing...</> : <><Sparkles size={17}/> Analyze with AI <ChevronRight size={17}/></>}
                  </button>
                </form>
              ) : (
                <div className="upload-section">
                  <label className="dropzone">
                    <input type="file" accept=".pdf,.docx,.txt,.jpg,.jpeg,.png" hidden onChange={e => {setFile(e.target.files?.[0] || null); setResult(null);}}/>
                    <div className="upload-icon"><Upload size={24}/></div>
                    <h3>Upload your document</h3>
                    <p>Drag and drop or <span>browse files</span></p>
                    <small>PDF · DOCX · TXT · JPG · PNG · Maximum 8 MB</small>
                  </label>

                  {file && (
                    <div className="file-card">
                      <FileText size={20}/>
                      <div><strong>{file.name}</strong><small>{(file.size/1024).toFixed(1)} KB</small></div>
                      <button className="icon-btn" onClick={() => setFile(null)}><X size={17}/></button>
                    </div>
                  )}

                  <button className="analyze-btn" disabled={!file || loading} onClick={analyzeFile}>
                    {loading ? <><Loader2 className="spin"/> Analyzing document...</> : <><Sparkles size={17}/> Analyze document <ChevronRight size={17}/></>}
                  </button>
                </div>
              )}

              {error && <div className="error-box"><AlertTriangle size={17}/>{error}</div>}
            </section>

            <aside className="result-side">
              {!result && !loading && (
                <div className="empty-result">
                  <div className="empty-icon"><Search size={28}/></div>
                  <h3>Your analysis report</h3>
                  <p>Submit company or job information to see the AI analysis, suspicious indicators and results here.</p>
                  <div className="result-steps">
                    <div><span>01</span> Information submitted</div>
                    <div><span>02</span> AI pattern analysis</div>
                    <div><span>03</span> Results & indicators</div>
                  </div>
                </div>
              )}

              {loading && (
                <div className="loading-result">
                  <Loader2 size={30} className="spin"/>
                  <h3>Analyzing information</h3>
                  <p>Our ML model is reviewing the submitted content...</p>
                </div>
              )}

              {result && (
                <div className="result-card">
                  <div className="result-title">
                    <div><h2>Analysis report</h2><small>Completed successfully</small></div>
                    <button className="icon-btn" onClick={reset}><X size={17}/></button>
                  </div>
                  <div className={`verdict ${result.prediction === 1 ? "danger" : "safe"}`}>
                    {result.prediction === 1 ? <AlertTriangle size={25}/> : <CheckCircle2 size={25}/>}
                    <div><small>ML PREDICTION</small><h2>{result.label}</h2></div>
                  </div>
                  <p className="result-description">{result.description}</p>

                  <div className="indicator-heading"><h3>Suspicious indicators</h3><span>{result.indicator_count}</span></div>
                  {result.indicators?.length ? result.indicators.map((item, i) => (
                    <div className="indicator" key={i}><AlertTriangle size={16}/>{item}</div>
                  )) : (
                    <div className="no-indicators"><CheckCircle2 size={16}/> No matching indicators detected.</div>
                  )}

                  <div className="analyzed-info">
                    <small>CONTENT ANALYZED</small>
                    <strong>{result.analyzed_characters?.toLocaleString()} characters</strong>
                  </div>

                  {result.extracted_text_preview && (
                    <details className="preview">
                      <summary>View extracted text</summary>
                      <p>{result.extracted_text_preview}</p>
                    </details>
                  )}

                  <div className="disclaimer"><AlertTriangle size={15}/>{result.disclaimer}</div>
                  <button className="secondary-btn" onClick={reset}>New analysis</button>
                </div>
              )}

              <div className="tip-card">
                <Sparkles size={17}/>
                <div><strong>Safety tip</strong><p>Never pay recruitment fees or share OTPs and sensitive banking details during a hiring process.</p></div>
              </div>
            </aside>
          </div>

          <footer>Verify AI · AI-powered information analysis · Predictions are indicators, not proof</footer>
        </div>
      </main>
    </div>
  );
}

function Field({ label, value, onChange, placeholder, icon }) {
  return (
    <div className="field">
      <label>{label}</label>
      <div className="input-wrap">{icon}{<input value={value} onChange={e => onChange(e.target.value)} placeholder={placeholder}/>}</div>
    </div>
  );
}

function TextArea({ label, value, onChange, placeholder, required }) {
  return (
    <div className="field">
      <label>{label}</label>
      <textarea rows={3} value={value} onChange={e => onChange(e.target.value)} placeholder={placeholder} required={required}/>
    </div>
  );
}