import React, { useEffect, useState } from "react";
import { api, getToken, setToken } from "./api.js";
import { ErrorBox } from "./ui.jsx";
import Candidate from "./Candidate.jsx";
import Recruiter from "./Recruiter.jsx";

function AuthPage({ onAuthed }) {
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState("candidate");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setError("");
    setBusy(true);
    try {
      const res =
        mode === "login"
          ? await api.login(email, password)
          : await api.register(email, password, role);
      setToken(res.access_token);
      onAuthed(await api.me());
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth-wrap">
      <form className="card auth" onSubmit={submit}>
        <h1>Resume Matcher</h1>
        <p className="muted">Match resumes to jobs with embeddings and skill-gap analysis.</p>

        <label>Email
          <input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
        </label>
        <label>Password
          <input type="password" required minLength={8} value={password}
                 onChange={(e) => setPassword(e.target.value)} />
        </label>

        {mode === "register" && (
          <label>I am a
            <select value={role} onChange={(e) => setRole(e.target.value)}>
              <option value="candidate">Candidate</option>
              <option value="recruiter">Recruiter</option>
            </select>
          </label>
        )}

        <ErrorBox message={error} />
        <button disabled={busy}>{busy ? "Please wait…" : mode === "login" ? "Log in" : "Create account"}</button>
        <button type="button" className="link"
                onClick={() => setMode(mode === "login" ? "register" : "login")}>
          {mode === "login" ? "Need an account? Register" : "Have an account? Log in"}
        </button>
      </form>
    </div>
  );
}

export default function App() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(Boolean(getToken()));

  useEffect(() => {
    if (!getToken()) return;
    api.me()
      .then(setUser)
      .catch(() => setToken(null))
      .finally(() => setLoading(false));
  }, []);

  function logout() {
    setToken(null);
    setUser(null);
  }

  if (loading) return <div className="center muted">Loading…</div>;
  if (!user) return <AuthPage onAuthed={setUser} />;

  return (
    <>
      <header className="topbar">
        <strong>Resume Matcher</strong>
        <span className="spacer" />
        <span className="muted">{user.email} · {user.role}</span>
        <button className="secondary" onClick={logout}>Log out</button>
      </header>
      <main className="container">
        {user.role === "recruiter" ? <Recruiter /> : <Candidate />}
      </main>
    </>
  );
}
