import React, { useCallback, useEffect, useState } from "react";
import { api } from "./api.js";
import { Chips, ErrorBox, MatchDetails, ScoreBadge } from "./ui.jsx";

export default function Candidate() {
  const [resumes, setResumes] = useState([]);
  const [selected, setSelected] = useState(null);
  const [matches, setMatches] = useState([]);
  const [uploading, setUploading] = useState(false);
  const [loadingMatches, setLoadingMatches] = useState(false);
  const [error, setError] = useState("");

  const loadResumes = useCallback(async () => {
    try {
      const list = await api.resumes();
      setResumes(list);
      setSelected((cur) => cur ?? list[0]?.id ?? null);
    } catch (e) {
      setError(e.message);
    }
  }, []);

  useEffect(() => { loadResumes(); }, [loadResumes]);

  useEffect(() => {
    if (selected == null) { setMatches([]); return; }
    setLoadingMatches(true);
    setError("");
    api.matches(selected)
      .then(setMatches)
      .catch((e) => setError(e.message))
      .finally(() => setLoadingMatches(false));
  }, [selected]);

  async function onUpload(e) {
    const file = e.target.files?.[0];
    e.target.value = "";
    if (!file) return;
    setUploading(true);
    setError("");
    try {
      const created = await api.uploadResume(file);
      await loadResumes();
      setSelected(created.id);
    } catch (err) {
      setError(err.message);
    } finally {
      setUploading(false);
    }
  }

  async function remove(id) {
    try {
      await api.deleteResume(id);
      setSelected(null);
      await loadResumes();
    } catch (e) {
      setError(e.message);
    }
  }

  const current = resumes.find((r) => r.id === selected);

  return (
    <div className="two-col">
      <aside>
        <div className="card">
          <h3>Your resumes</h3>
          <label className="upload">
            <input type="file" accept="application/pdf" onChange={onUpload} disabled={uploading} />
            <span>{uploading ? "Analyzing…" : "+ Upload PDF"}</span>
          </label>
          <ul className="list">
            {resumes.map((r) => (
              <li key={r.id} className={r.id === selected ? "active" : ""}
                  onClick={() => setSelected(r.id)}>
                <div>{r.filename}</div>
                <div className="muted small">
                  {new Date(r.created_at).toLocaleDateString()} · {r.skills.length} skills
                </div>
              </li>
            ))}
            {resumes.length === 0 && <li className="muted">No resumes yet.</li>}
          </ul>
        </div>
      </aside>

      <section>
        <ErrorBox message={error} />
        {current && (
          <div className="card">
            <div className="row">
              <h3>Detected skills</h3>
              <span className="spacer" />
              <button className="secondary danger" onClick={() => remove(current.id)}>Delete</button>
            </div>
            <Chips items={current.skills} />
          </div>
        )}

        <h2>Top job matches</h2>
        {loadingMatches && <p className="muted">Matching…</p>}
        {!loadingMatches && current && matches.length === 0 && (
          <p className="muted">No jobs posted yet. Ask a recruiter account to post some.</p>
        )}
        {matches.map((m) => (
          <div className="card" key={m.job.id}>
            <div className="row">
              <div>
                <h3>{m.job.title}</h3>
                <div className="muted">{m.job.company}</div>
              </div>
              <span className="spacer" />
              <ScoreBadge value={m.score} />
            </div>
            <MatchDetails item={m} />
          </div>
        ))}
        {!current && <p className="muted">Upload a PDF resume to see matches.</p>}
      </section>
    </div>
  );
}
