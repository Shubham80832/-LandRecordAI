import { useEffect, useState } from "react";
import "./App.css";

const API = `${(import.meta.env.VITE_API_URL || "").replace(/\/$/, "")}/api`;

const FIELD_LABELS = {
  owner_name: "Malik ka naam",
  khasra_number: "Khasra No.",
  khata_number: "Khata No.",
  plot_area: "Rakba (area)",
};

const STATUS_LABELS = {
  auto_accept: "Auto accepted",
  review: "Review chahiye",
  approved: "Approved",
};

export default function App() {
  const [tab, setTab] = useState("upload");
  const [stats, setStats] = useState(null);
  const [backendOk, setBackendOk] = useState(null);

  async function loadStats() {
    try {
      const res = await fetch(`${API}/stats`);
      setStats(await res.json());
      setBackendOk(true);
    } catch {
      setBackendOk(false);
    }
  }

  useEffect(() => {
    loadStats();
  }, []);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#top" aria-label="LandRecord AI home">
          <span className="brand-mark">LR</span>
          <span>LandRecord<span className="brand-light"> AI</span><small>LAND INTELLIGENCE</small></span>
        </a>
        <div className="side-label">WORKSPACE</div>
        <nav className="tabs" aria-label="Main navigation">
          {[
            ["upload", "⌂", "Overview"],
            ["review", "✓", "Review queue"],
            ["records", "▤", "All records"],
          ].map(([key, icon, label]) => (
            <button key={key} className={tab === key ? "tab active" : "tab"} onClick={() => setTab(key)}>
              <span className="nav-icon">{icon}</span>{label}
              {key === "review" && stats?.review > 0 && <span className="nav-count">{stats.review}</span>}
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="sidebar-note-icon">✦</div>
          <strong>Smarter land records</strong>
          <p>Upload, review and organize your documents in one place.</p>
        </div>
      </aside>

      <main className="main-area" id="top">
        <header className="topbar">
          <div className="breadcrumb">Workspace <span>/</span> {tab === "upload" ? "Overview" : tab === "review" ? "Review queue" : "All records"}</div>
          <span className={`pill ${backendOk === null ? "checking" : backendOk ? "ok" : "bad"}`}>
            <i />{backendOk === null ? "Connecting" : backendOk ? "System operational" : "Backend offline"}
          </span>
        </header>

        <div className="page-content">
          <div className="page-heading">
            <div><div className="eyebrow">LAND RECORD INTELLIGENCE</div><h1>{tab === "upload" ? "Good day, let's get started" : tab === "review" ? "Review queue" : "All records"}</h1>
              <p>{tab === "upload" ? "Your land documents, organized and ready for review." : tab === "review" ? "Check extracted details and approve records." : "Browse and filter your processed land documents."}</p></div>
            <div className="date-chip"><span>▦</span> Document workspace</div>
          </div>

      {stats && (
        <div className="stats">
          <Stat label="Total documents" value={stats.documents} icon="▤" tone="green" />
          <Stat label="Auto accepted" value={stats.auto_accept} icon="↗" tone="blue" />
          <Stat label="Needs review" value={stats.review} icon="◷" tone="amber" />
          <Stat label="Approved" value={stats.approved} icon="✓" tone="purple" />
        </div>
      )}

      {tab === "upload" && <UploadTab onDone={loadStats} onReview={() => setTab("review")} />}
      {tab === "review" && <ReviewTab onChange={loadStats} />}
      {tab === "records" && <RecordsTab />}
        </div>
      </main>
    </div>
  );
}

function Stat({ label, value, icon, tone }) {
  return (
    <div className="stat-card">
      <span className={`stat-icon ${tone}`}>{icon}</span>
      <div><div className="stat-label">{label}</div><div className="stat-value">{value}</div></div>
      <span className="stat-trend">↗</span>
    </div>
  );
}

function FieldList({ fields }) {
  return (
    <div className="fields-grid">
      {Object.entries(fields).map(([name, f]) => (
        <div className="field-card" key={name}>
          <span className="field-label">{FIELD_LABELS[name] || name}</span>
          <strong>{f.value ?? "Nahi mila"}</strong>
          <span className="confidence">{Math.round((f.confidence || 0) * 100)}% confidence</span>
        </div>
      ))}
    </div>
  );
}

function UploadTab({ onDone, onReview }) {
  const [file, setFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState(null);

  async function submit() {
    if (!file) return;
    setBusy(true);
    setResult(null);
    const form = new FormData();
    form.append("file", file);
    try {
      const res = await fetch(`${API}/documents`, { method: "POST", body: form });
      const data = await res.json();
      if (!res.ok) {
        setResult({ error: data.detail || "Upload fail hua" });
      } else {
        setResult(data);
        onDone();
      }
    } catch {
      setResult({ error: "Backend se connect nahi ho paa raha." });
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="upload-layout">
      <div className="card-box upload-card">
        <div className="section-title"><div><div className="eyebrow">GET STARTED</div><h2>Upload a land document</h2><p>AI will extract and organize key details from your record.</p></div><span className="step-chip">STEP 01</span></div>
        <label className={`dropzone ${file ? "has-file" : ""}`}>
          <input type="file" accept="image/*" onChange={(e) => setFile(e.target.files[0] || null)} />
          <span className="upload-icon">↑</span>
          <strong>{file ? file.name : "Choose a file or drag it here"}</strong>
          <span>{file ? `${(file.size / (1024 * 1024)).toFixed(2)} MB · Ready to process` : "PNG, JPG, TIFF or BMP · One file at a time"}</span>
          <span className="browse-button">Browse files</span>
        </label>
        <button className="primary-button" onClick={submit} disabled={!file || busy}>
          {busy ? <><span className="spinner" /> Processing document...</> : <>Process document <span>→</span></>}
        </button>
        <div className="privacy-note"><span>♢</span> Your documents are processed securely and stored in your workspace.</div>
      </div>
      <aside className="how-card"><div className="eyebrow">HOW IT WORKS</div><h3>From scan to searchable record</h3>
        <div className="workflow-step"><span>01</span><div><strong>Upload your document</strong><p>Add a clear image of a land record.</p></div></div>
        <div className="workflow-step"><span>02</span><div><strong>AI extracts the details</strong><p>Names, plot numbers and area are identified.</p></div></div>
        <div className="workflow-step"><span>03</span><div><strong>Review and approve</strong><p>Check results and confirm your records.</p></div></div>
      </aside>

      {result?.error && <div className="msg error">{result.error}</div>}

      {result?.document && result.document.status === "failed" && (
        <div className="result-panel error-panel">
          <div className="result-heading"><span className="result-symbol">!</span><div><div className="eyebrow">PROCESSING ISSUE</div><h2>Document could not be processed</h2></div></div>
          <p>{result.document.error}</p>
          <br />
          <small>Tesseract install hai ya nahi, ya TESSERACT_CMD check karein.</small>
        </div>
      )}

      {result?.record && (
        <div className="result-panel">
          <div className="result-heading"><span className={`result-symbol ${result.record.status === "auto_accept" ? "success" : "pending"}`}>{result.record.status === "auto_accept" ? "✓" : "◷"}</span><div><div className="eyebrow">DOCUMENT PROCESSED · #{result.record.id}</div><h2>Extraction results</h2></div><span className={`status-badge ${result.record.status}`}>{STATUS_LABELS[result.record.status]}</span></div>
          <p className="result-subtitle">Review the details detected in your land record.</p>
          <FieldList fields={result.record.fields} />
          {result.record.status === "review" && <div className="review-hint">This record needs a quick check. <button onClick={onReview}>Open review queue →</button></div>}
        </div>
      )}
    </section>
  );
}

function ReviewTab({ onChange }) {
  const [records, setRecords] = useState([]);
  const [edits, setEdits] = useState({});

  async function load() {
    const res = await fetch(`${API}/records?status=review`);
    setRecords(await res.json());
    setEdits({});
  }

  useEffect(() => {
    load();
  }, []);

  async function save(rec) {
    const fields = {};
    for (const name of Object.keys(rec.fields)) {
      const key = `${rec.id}-${name}`;
      fields[name] = key in edits ? edits[key] : rec.fields[name].value;
    }
    await fetch(`${API}/records/${rec.id}/review`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ fields }),
    });
    await load();
    onChange();
  }

  if (records.length === 0) {
    return (
      <section className="card-box">
        <p>Review ke liye koi record nahi hai.</p>
      </section>
    );
  }

  return (
    <section className="card-box">
      <h2>Review Queue</h2>
      {records.map((rec) => (
        <div key={rec.id} className="record">
          <h3>Record #{rec.id}</h3>
          {Object.entries(rec.fields).map(([name, f]) => (
            <label key={name} className="field-input">
              {FIELD_LABELS[name] || name}
              <input
                value={edits[`${rec.id}-${name}`] ?? f.value ?? ""}
                onChange={(e) => setEdits({ ...edits, [`${rec.id}-${name}`]: e.target.value })}
              />
            </label>
          ))}
          <button onClick={() => save(rec)}>Save & Approve</button>
        </div>
      ))}
    </section>
  );
}

function RecordsTab() {
  const [filter, setFilter] = useState("all");
  const [records, setRecords] = useState([]);

  useEffect(() => {
    fetch(`${API}/records?status=${filter}`)
      .then((r) => r.json())
      .then(setRecords)
      .catch(() => setRecords([]));
  }, [filter]);

  return (
    <section className="card-box">
      <h2>Records</h2>
      <select value={filter} onChange={(e) => setFilter(e.target.value)}>
        <option value="all">Sab</option>
        <option value="auto_accept">Auto accepted</option>
        <option value="review">Review</option>
        <option value="approved">Approved</option>
      </select>

      {records.length === 0 && <p>Koi record nahi.</p>}
      {records.map((rec) => (
        <div key={rec.id} className="record">
          <h3>
            #{rec.id} <span className={`badge ${rec.status}`}>{STATUS_LABELS[rec.status]}</span>
          </h3>
          <FieldList fields={rec.fields} />
        </div>
      ))}
    </section>
  );
}
