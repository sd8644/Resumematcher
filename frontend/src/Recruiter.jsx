import React, { useCallback, useEffect, useState } from "react";
import { api } from "./api.js";
import { Chips, ErrorBox, MatchDetails, ScoreBadge } from "./ui.jsx";

export default function Recruiter() {
  const [jobs, setJobs] = useState([]);
  const [activeJob, setActiveJob] = useState(null);
  const [candidates, setCandidates] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [form, setForm] = useState({ title: "", company: "", description: "", skills: "" });
  const [saving, setSaving] = useState(false);

  const loadJobs = useCallback(() => {
    api.jobs().then(setJobs).catch((e) => setError(e.message));
  }, []);

  useEffect(loadJobs, [loadJobs]);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  async function createJob(e) {
    e.preventDefault();
    setError("");
    setSaving(true);
    try {
      const skills = form.skills.split(",").map((s) => s.trim()).filter(Boolean);
      await api.createJob({
        title: form.title,
        company: form.company,
        description: form.description,
        required_skills: skills.length ? skills : null,
      });
      setForm({ title: "", company: "", description: "", skills: "" });
      loadJobs();
    } catch (err) {
      setError(err.message);
    } finally {
      setSaving(false);
    }
  }

  async function viewCandidates(job) {
    setActiveJob(job);
    setCandidates([]);
    setLoading(true);
    setError("");
    try {
      setCandidates(await api.candidates(job.id));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="two-col">
      <aside>
        <form className="card" onSubmit={createJob}>
          <h3>Post a job</h3>
          <label>Title <input required value={form.title} onChange={set("title")} /></label>
          <label>Company <input required value={form.company} onChange={set("company")} /></label>
          <label>Description
            <textarea required minLength={30} rows={6} value={form.description}
                      onChange={set("description")} />
          </label>
          <label>Required skills <span className="muted small">(optional, comma separated; auto-detected if empty)</span>
            <input value={form.skills} onChange={set("skills")} placeholder="python, docker, aws" />
          </label>
          <button disabled={saving}>{saving ? "Saving…" : "Post job"}</button>
        </form>
      </aside>

      <section>
        <ErrorBox message={error} />
        <h2>Jobs</h2>
        {jobs.length === 0 && <p className="muted">No jobs yet.</p>}
        {jobs.map((j) => (
          <div className={`card ${activeJob?.id === j.id ? "selected" : ""}`} key={j.id}>
            <div className="row">
              <div>
                <h3>{j.title}</h3>
                <div className="muted">{j.company}</div>
              </div>
              <span className="spacer" />
              <button className="secondary" onClick={() => viewCandidates(j)}>View candidates</button>
            </div>
            <Chips items={j.required_skills} />
          </div>
        ))}

        {activeJob && (
          <>
            <h2>Candidates for {activeJob.title}</h2>
            {loading && <p className="muted">Ranking…</p>}
            {!loading && candidates.length === 0 && <p className="muted">No resumes uploaded yet.</p>}
            {candidates.map((c, i) => (
              <div className="card" key={c.resume.id}>
                <div className="row">
                  <div>
                    <h3>#{i + 1} · {c.resume.filename}</h3>
                    <div className="muted small">{c.resume.skills.length} skills detected</div>
                  </div>
                  <span className="spacer" />
                  <ScoreBadge value={c.score} />
                </div>
                <MatchDetails item={c} />
              </div>
            ))}
          </>
        )}
      </section>
    </div>
  );
}
