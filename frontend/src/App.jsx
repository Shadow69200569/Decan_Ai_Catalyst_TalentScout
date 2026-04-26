import { useState, useCallback } from "react";
import "./App.css";
import { runFullPipeline, runDemo } from "./api/client";

// Hero Image Path
const HERO_IMAGE = "/ai_talent_scout_hero_1777203333378.png";

/* ═══════════════════════════════════════════════════════════
   MATCH SCORE — Premium Circular Progress
   ═══════════════════════════════════════════════════════════ */
function MatchScore({ value, size = 64, color }) {
  const r = (size - 10) / 2;
  const circumference = 2 * Math.PI * r;
  const offset = circumference - (value / 100) * circumference;
  const strokeColor =
    color || (value >= 75 ? "var(--success)" : value >= 50 ? "var(--warning)" : "var(--danger)");

  return (
    <div className="score-ring" style={{ width: size, height: size }}>
      <svg width={size} height={size}>
        <circle className="score-ring__bg" cx={size / 2} cy={size / 2} r={r} />
        <circle
          className="score-ring__fill"
          cx={size / 2}
          cy={size / 2}
          r={r}
          stroke={strokeColor}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
        />
      </svg>
      <span className="score-ring__value" style={{ color: strokeColor, fontSize: size * 0.25 }}>
        {Math.round(value)}%
      </span>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════
   REASONING ROW
   ═══════════════════════════════════════════════════════════ */
function ReasoningRow({ label, value }) {
  const color =
    value >= 75 ? "var(--success)" : value >= 50 ? "var(--warning)" : "var(--danger)";
  return (
    <div className="breakdown__row">
      <span className="breakdown__label">{label}</span>
      <div className="breakdown__bar-bg">
        <div
          className="breakdown__bar-fill"
          style={{ width: `${value}%`, background: color }}
        />
      </div>
      <span className="breakdown__num">{Math.round(value)}</span>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════
   WORKFLOW STEPS — Sleeker Design
   ═══════════════════════════════════════════════════════════ */
const WORKFLOW_STEPS = [
  { num: 1, label: "Job Details" },
  { num: 2, label: "AI Analysis" },
  { num: 3, label: "Finding Talent" },
  { num: 4, label: "Matching" },
  { num: 5, label: "Chatting" },
  { num: 6, label: "Top Results" },
];

function WorkflowSteps({ currentStep }) {
  return (
    <div className="pipeline animate-in">
      {WORKFLOW_STEPS.map((step, i) => {
        const isDone = step.num < currentStep;
        const isActive = step.num === currentStep;
        return (
          <div key={step.num} style={{ display: "flex", alignItems: "center", gap: 12 }}>
            <div
              className={`pipeline__step ${isActive ? "pipeline__step--active" : ""} ${isDone ? "pipeline__step--done" : ""}`}
            >
              <span className="pipeline__step-num">
                {isDone ? "✓" : step.num}
              </span>
              {step.label}
            </div>
            {i < WORKFLOW_STEPS.length - 1 && <span className="pipeline__arrow">→</span>}
          </div>
        );
      })}
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════
   ANALYSIS VIEW
   ═══════════════════════════════════════════════════════════ */
function AnalysisView({ jd }) {
  return (
    <div className="section animate-in">
      <div className="section__header">
        <div className="section__title-row">
          <span className="section__icon">✨</span>
          <h2 className="section__title">AI Analysis Insights</h2>
        </div>
        <p className="section__subtitle">We've distilled the core essence of your requirements.</p>
      </div>
      <div className="parsed-jd stagger">
        <div className="card parsed-jd__field">
          <div className="parsed-jd__label">Core Role</div>
          <div className="parsed-jd__value">{jd.role}</div>
        </div>
        <div className="card parsed-jd__field">
          <div className="parsed-jd__label">Experience Profile</div>
          <div className="parsed-jd__value">{jd.experience_required}</div>
        </div>
        <div className="card parsed-jd__field">
          <div className="parsed-jd__label">Critical Skills</div>
          <div className="parsed-jd__tags">
            {jd.must_have_skills.map((s) => (
              <span key={s} className="badge badge--accent">{s}</span>
            ))}
          </div>
        </div>
        <div className="card parsed-jd__field">
          <div className="parsed-jd__label">Bonus Attributes</div>
          <div className="parsed-jd__tags">
            {jd.nice_to_have_skills.length > 0 ? (
              jd.nice_to_have_skills.map((s) => (
                <span key={s} className="badge badge--violet">{s}</span>
              ))
            ) : (
              <span style={{ color: "var(--text-muted)", fontSize: "0.85rem" }}>Flexible / Any</span>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════
   TALENT CARD — Premium Glass Look
   ═══════════════════════════════════════════════════════════ */
function TalentCard({ candidate, matchResult, rank }) {
  const initials = candidate.name.split(" ").map((n) => n[0]).join("");
  const [showReasoning, setShowReasoning] = useState(false);

  return (
    <div className="card candidate-card animate-in">
      <div className="candidate-card__header">
        <div className="candidate-card__info">
          <div className="candidate-card__avatar">{initials}</div>
          <div>
            <div className="candidate-card__name">
              {candidate.name} {rank && <span className="rank-badge">#{rank} Candidate</span>}
            </div>
            <div className="candidate-card__role">{candidate.current_role}</div>
          </div>
        </div>
        {matchResult && <MatchScore value={matchResult.match_score} />}
      </div>

      <div className="candidate-card__meta">
        <span className="candidate-card__meta-item">📍 {candidate.location}</span>
        <span className="candidate-card__meta-item">⏱ {candidate.experience_years}yr exp</span>
        <span className="candidate-card__meta-item">
          {candidate.open_to_work ? (
            <span className="badge badge--success" style={{ padding: "2px 10px" }}>Ready to Start</span>
          ) : (
            <span className="badge badge--warning" style={{ padding: "2px 10px" }}>Open to Chat</span>
          )}
        </span>
      </div>

      <div className="candidate-card__skills">
        {candidate.skills.map((s) => (
          <span key={s} className="badge">{s}</span>
        ))}
      </div>

      {matchResult && (
        <>
          <div className="candidate-card__activity">
            <strong>Matching Rationale:</strong> {matchResult.reason}
          </div>
          <button
            className="btn btn--sm"
            style={{ marginTop: 16, width: "100%", justifyContent: "center" }}
            onClick={() => setShowReasoning(!showReasoning)}
          >
            {showReasoning ? "Hide Match Details" : "View Match Details"}
          </button>
          {showReasoning && (
            <div className="breakdown animate-fade">
              <ReasoningRow label="Skill Match" value={matchResult.breakdown.skill_overlap} />
              <ReasoningRow label="Experience" value={matchResult.breakdown.experience_match} />
              <ReasoningRow label="Tech Stack" value={matchResult.breakdown.tech_stack_alignment} />
              <ReasoningRow label="Location" value={matchResult.breakdown.location_fit} />
            </div>
          )}
        </>
      )}
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════
   CHAT VIEW
   ═══════════════════════════════════════════════════════════ */
function ChatView({ conversations, interestResults }) {
  const [openIdx, setOpenIdx] = useState(0);
  const interestMap = {};
  interestResults.forEach((ir) => {
    interestMap[ir.candidate_name] = ir;
  });

  return (
    <div className="conversations-list stagger">
      <p className="section__subtitle" style={{ marginBottom: 24 }}>AI-led outreach simulations to gauge candidate interest and alignment.</p>
      {conversations.map((conv, idx) => {
        const isOpen = openIdx === idx;
        const ir = interestMap[conv.candidate_name];
        const intentBadge =
          conv.candidate_intent === "active"
            ? "badge--success"
            : conv.candidate_intent === "passive"
              ? "badge--warning"
              : "badge--danger";

        return (
          <div
            key={conv.candidate_name}
            className="card conv-item"
            style={{ marginBottom: 12 }}
            onClick={() => setOpenIdx(isOpen ? -1 : idx)}
          >
            <div className="conv-item__header">
              <div className="conv-item__left">
                <span className="conv-item__name">{conv.candidate_name}</span>
                <span className={`badge ${intentBadge}`}>{conv.candidate_intent === 'active' ? 'Highly Interested' : conv.candidate_intent === 'passive' ? 'Open to Chat' : 'Unlikely'}</span>
                {ir && (
                  <span style={{ fontSize: "0.85rem", color: "var(--text-muted)", marginLeft: 12 }}>
                    Interest Index: {Math.round(ir.interest_score)}
                  </span>
                )}
              </div>
              <span className={`conv-item__arrow ${isOpen ? "conv-item__arrow--open" : ""}`}>▶</span>
            </div>
            {isOpen && (
              <div className="conv-item__body animate-fade">
                <div className="chat">
                  <div className="chat__messages">
                    {conv.turns.map((turn, ti) => {
                      const isRecruiter = turn.speaker === "Recruiter";
                      return (
                        <div
                          key={ti}
                          className={`chat__bubble ${isRecruiter ? "chat__bubble--recruiter" : "chat__bubble--candidate"}`}
                          style={{ animationDelay: `${ti * 0.1}s` }}
                        >
                          <div className="chat__speaker">
                            {isRecruiter ? "Scout AI" : turn.speaker}
                          </div>
                          {turn.message}
                        </div>
                      );
                    })}
                  </div>
                  {ir && (
                    <div className="chat__intent">
                      <MatchScore value={ir.interest_score} size={48} />
                      <div style={{ flex: 1 }}>
                        <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--accent)", marginBottom: 4, textTransform: "uppercase" }}>Interest Summary</div>
                        <p style={{ fontSize: "0.9rem", color: "var(--text-secondary)", lineHeight: 1.5 }}>{ir.reason}</p>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        );
      })}
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════
   LOADING
   ═══════════════════════════════════════════════════════════ */
function Loading({ text = "Talent Scout AI is processing candidates..." }) {
  return (
    <div className="loading animate-fade">
      <div className="loading__dots">
        <div className="loading__dot" />
        <div className="loading__dot" />
        <div className="loading__dot" />
      </div>
      <span className="loading__text">{text}</span>
    </div>
  );
}

/* ═══════════════════════════════════════════════════════════
   MAIN APP
   ═══════════════════════════════════════════════════════════ */
const SAMPLE_JD = `Looking for a Senior Python Developer with 5+ years experience, strong in Django, Cloud infrastructure (AWS/GCP), and scalable API design. Experience with AI/ML integration is a significant advantage.

Responsibilities:
- Architect and build high-performance backend services.
- Lead technical decisions on cloud infrastructure.
- Mentor junior engineers and drive code quality.
- Collaborate on product roadmap and AI strategy.

Requirements: Strong analytical skills, leadership experience, and a passion for building great products.`;

export default function App() {
  const [jdText, setJdText] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [activeTab, setActiveTab] = useState("results");

  const currentStep = !result
    ? 1
    : activeTab === "results"
      ? 4
      : activeTab === "chats"
        ? 5
        : 6;

  const handleRun = useCallback(async (text) => {
    if (!text.trim()) return;
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const data = await runFullPipeline(text);
      setResult(data);
      setActiveTab("results");
    } catch (err) {
      setError(err.message || "An unexpected error occurred. Please try again.");
    } finally {
      setLoading(false);
    }
  }, []);

  const handleDemo = useCallback(async () => {
    setJdText(SAMPLE_JD);
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const data = await runDemo();
      setResult(data);
      setActiveTab("results");
    } catch (err) {
      setError(err.message || "Demo mode failed to initialize.");
    } finally {
      setLoading(false);
    }
  }, []);

  const matchMap = {};
  if (result) {
    result.match_results.forEach((mr) => {
      matchMap[mr.candidate_name] = mr;
    });
  }

  return (
    <div id="root-inner">
      {/* Header */}
      <header className="header">
        <div className="container header__inner">
          <div className="header__brand">
            <div className="header__icon">🎯</div>
            <div>
              <div className="header__title">
                Talent<span>Scout AI</span>
              </div>
            </div>
          </div>
          <div className="header__mode badge">
            {result ? "Results Ready" : "System Ready"}
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="main">
        <div className="container">
          {/* Workflow */}
          <WorkflowSteps currentStep={currentStep} />

          {/* Input Section */}
          <div className="jd-input animate-in">
            <div className="jd-input__header">
              <label className="jd-input__label">Describe your ideal candidate</label>
            </div>
            <textarea
              id="jd-textarea"
              value={jdText}
              onChange={(e) => setJdText(e.target.value)}
              placeholder="e.g. We're looking for a Senior Python Developer who excels at system architecture and has 5 years of experience with AWS..."
              disabled={loading}
            />
            <div className="jd-input__actions">
              <button
                id="btn-run"
                className="btn btn--primary"
                onClick={() => handleRun(jdText)}
                disabled={loading || !jdText.trim()}
              >
                {loading ? "Discovering..." : "Discover Talent"}
              </button>
              <button
                id="btn-demo"
                className="btn"
                onClick={handleDemo}
                disabled={loading}
              >
                Run Quick Demo
              </button>
            </div>
          </div>

          {/* Status Message */}
          {error && (
            <div className="card animate-in" style={{ borderColor: "var(--danger)", marginBottom: 32 }}>
              <span style={{ color: "var(--danger)" }}>⚠️ {error}</span>
            </div>
          )}

          {/* Loader */}
          {loading && <Loading />}

          {/* Results Display */}
          {result && !loading && (
            <div className="results-area">
              <AnalysisView jd={result.parsed_jd} />

              <div className="tabs animate-in">
                <button
                  className={`tabs__tab ${activeTab === "results" ? "tabs__tab--active" : ""}`}
                  onClick={() => setActiveTab("results")}
                >
                  🌟 Best Matches ({result.candidates.length})
                </button>
                <button
                  className={`tabs__tab ${activeTab === "chats" ? "tabs__tab--active" : ""}`}
                  onClick={() => setActiveTab("chats")}
                >
                  💬 outreach Insights
                </button>
              </div>

              {activeTab === "results" && (
                <div className="section">
                  <div className="section__header">
                    <div className="section__title-row">
                      <span className="section__icon">🏆</span>
                      <h2 className="section__title">Top Recommended Talent</h2>
                    </div>
                    <p className="section__subtitle">Ranked by requirement alignment and verified interest.</p>
                  </div>
                  <div className="candidates-grid stagger">
                    {result.ranked_shortlist.map((r, i) => {
                      const fullCandidate = result.candidates.find(c => c.name === r.name);
                      return (
                        <TalentCard
                          key={r.name}
                          candidate={fullCandidate}
                          matchResult={matchMap[r.name]}
                          rank={i + 1}
                        />
                      );
                    })}
                  </div>
                </div>
              )}

              {activeTab === "chats" && (
                <div className="section">
                   <div className="section__header">
                    <div className="section__title-row">
                      <span className="section__icon">💬</span>
                      <h2 className="section__title">Outreach Analysis</h2>
                    </div>
                  </div>
                  <ChatView
                    conversations={result.conversations}
                    interestResults={result.interest_results}
                  />
                </div>
              )}
            </div>
          )}

          {/* Landing State */}
          {!result && !loading && (
            <div className="empty-state animate-in">
              <div className="empty-state__hero" style={{ backgroundImage: `url(${HERO_IMAGE})` }} />
              <div className="empty-state__icon">✨</div>
              <h1 className="empty-state__title">Find your next star hire</h1>
              <p className="empty-state__desc">
                Paste your job description above. Our AI will analyze your needs, find matching talent, and provide outreach insights in seconds.
              </p>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
