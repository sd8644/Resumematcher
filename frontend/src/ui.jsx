import React from "react";

export function ScoreBar({ label, value }) {
  return (
    <div className="bar-row">
      <span className="bar-label">{label}</span>
      <div className="bar">
        <div className="bar-fill" style={{ width: `${Math.min(100, value)}%` }} />
      </div>
      <span className="bar-value">{Math.round(value)}%</span>
    </div>
  );
}

export function Chips({ items, kind }) {
  if (!items?.length) return <span className="muted">none</span>;
  return (
    <div className="chips">
      {items.map((s) => (
        <span key={s} className={`chip ${kind || ""}`}>{s}</span>
      ))}
    </div>
  );
}

export function MatchDetails({ item }) {
  return (
    <>
      <ScoreBar label="Semantic fit" value={item.semantic_score} />
      <ScoreBar label="Skill coverage" value={item.skill_score} />
      <div className="detail-grid">
        <div>
          <h4>Matched skills</h4>
          <Chips items={item.matched_skills} kind="good" />
        </div>
        <div>
          <h4>Missing skills</h4>
          <Chips items={item.missing_skills} kind="bad" />
        </div>
      </div>
      {item.evidence?.length > 0 && (
        <details>
          <summary>Why this match?</summary>
          <ul className="evidence">
            {item.evidence.map((e, i) => (
              <li key={i}>
                {e.sentence} <span className="muted">({e.similarity.toFixed(2)})</span>
              </li>
            ))}
          </ul>
        </details>
      )}
    </>
  );
}

export function ScoreBadge({ value }) {
  const tone = value >= 70 ? "high" : value >= 45 ? "mid" : "low";
  return <div className={`badge ${tone}`}>{Math.round(value)}</div>;
}

export function ErrorBox({ message }) {
  return message ? <div className="error">{message}</div> : null;
}
