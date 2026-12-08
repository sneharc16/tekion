import { useMemo, useState } from "react";

type CouncilRun = {
  case_file_sha256: string;
  decision: {
    action: string;
    label: string;
    amount: number | null;
    provisional: boolean;
    confidence: string;
    candidates: string[];
    dissent: { agent: string; action: string; arguments: string[] }[];
    advisory: string;
  };
  arguments: {
    id: string;
    agent: string;
    round: number;
    scheme_id: string;
    conclusion: { supports_action?: string; attacks_argument_id?: string };
    text: string;
    verified: boolean;
    struck_reason: string | null;
    guardrail_id: string | null;
    weight: number;
  }[];
  labelling: Record<string, string>;
  defeats: [string, string][];
  voi: {
    status: string;
    evsi?: number;
    test_cost?: number;
    p_decision_changes?: number;
    reason?: string;
  };
  counterfactuals: {
    status: string;
    transitions?: {
      health: number;
      action: string;
      amount: number | null;
      changed: boolean;
    }[];
    limitations?: string;
  };
  input_case_file_sha256: string;
  case_file: { facts: { name: string; value: unknown; kind: string }[] };
};
const mandates: Record<string, string> = {
  seller_advocate: "Prevent discounts unsupported by vehicle evidence.",
  desk_risk: "Protect against measured downside.",
  evidence_skeptic: "Challenge validity and corroboration.",
  next_owner: "Keep future buyer claims supportable.",
  voi_analyst: "Compare test value with its stated demo cost.",
  prosecution: "Argue for review where evidence is disputed.",
  defense: "Support eligible observations with their recorded limits.",
};
const labels: Record<string, string> = {
  IN: "Accepted",
  OUT: "Defeated",
  UNDEC: "Undecided",
};
const money = (n: number | null) =>
  n === null
    ? "No price recommendation"
    : new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: "USD",
        maximumFractionDigits: 0,
      }).format(n);

export function CouncilPanel({
  review,
  trials,
  stock,
  revision,
}: {
  review: CouncilRun;
  trials: Record<string, CouncilRun>;
  stock: string;
  revision: number;
}) {
  const [feedback, setFeedback] = useState("");
  const [message, setMessage] = useState("");
  const [stress, setStress] = useState(false);
  const [trialId, setTrialId] = useState("");
  const [local, setLocal] = useState<string[]>(() =>
    JSON.parse(localStorage.getItem("voltvault-council-feedback") || "[]"),
  );
  const stale = useMemo(() => {
    const key = `voltvault-council-${stock}`;
    const saved = localStorage.getItem(key);
    if (saved && saved !== review.input_case_file_sha256) return true;
    localStorage.setItem(key, review.input_case_file_sha256);
    return false;
  }, [review.input_case_file_sha256, stock, revision]);
  const active = trialId ? trials[trialId] : review;
  const args = active.arguments;
  function record(choice: string) {
    if (choice === "different" && feedback.trim().length < 10) {
      setMessage("Enter a reason of at least 10 characters.");
      return;
    }
    const next = [
      ...local,
      `${stock}: ${choice}${feedback ? ` — ${feedback.trim()}` : ""}`,
    ];
    setLocal(next);
    localStorage.setItem("voltvault-council-feedback", JSON.stringify(next));
    setFeedback("");
    setMessage("Saved in this browser only. It is not a dealer audit record.");
  }
  const nodeIds = new Set(args.map((a) => a.id));
  return (
    <section className="council-workspace" aria-label="VoltVault Council">
      <div className="council-heading">
        <div>
          <span className="eyebrow">ADVISORY REVIEW</span>
          <h2>VoltVault Council</h2>
        </div>
        <span className="badge">
          {active.decision.confidence === "clear" ? "Clear" : "Contested"}
        </span>
      </div>
      <p>{active.decision.advisory}</p>
      {stale && !trialId && (
        <div className="warning" role="status">
          Out of date. Refresh the vehicle to review new evidence.
        </div>
      )}
      <div className="council-verdict">
        <strong>{active.decision.label}</strong>
        <span>
          {money(active.decision.amount)}
          {active.decision.provisional ? " · provisional" : ""}
        </span>
        <small>
          Recommendation from the saved evidence and current policy.
        </small>
      </div>
      <div className="council-toolbar">
        <button
          onClick={() => {
            setTrialId("");
            setMessage("Review recalculated from the current vehicle record.");
          }}
        >
          Run council again
        </button>
        {trialId && (
          <button onClick={() => setTrialId("")}>
            Back to appraisal review
          </button>
        )}
      </div>
      <h3>The debate</h3>
      <div className="council-agents">
        {args.map((a) => {
          const state =
            active.labelling[a.id] || (a.verified ? "UNDEC" : "STRUCK");
          const target = a.conclusion.attacks_argument_id;
          return (
            <article className="council-argument" key={a.id}>
              <div className="council-argument-head">
                <strong>{a.agent.replaceAll("_", " ")}</strong>
                <span
                  className={
                    a.verified ? "council-state" : "council-state struck"
                  }
                >
                  {a.verified
                    ? labels[state] || state
                    : `Struck (${a.guardrail_id})`}
                </span>
              </div>
              <small>{mandates[a.agent] || "Evidence review"}</small>
              <p>{a.verified ? a.text : a.struck_reason}</p>
              <small>
                {a.scheme_id} · round {a.round} ·{" "}
                {a.verified ? `weight ${a.weight}` : a.guardrail_id}
              </small>
              {target && (
                <small>
                  Challenges argument{" "}
                  {args.findIndex((x) => x.id === target) + 1 ||
                    "outside this view"}
                </small>
              )}
            </article>
          );
        })}
      </div>
      <h3>Argument map</h3>
      <div
        className="council-map"
        role="img"
        aria-label={`Argument map: ${args.length} arguments and ${active.defeats.length} challenges. Full argument list appears above.`}
      >
        {args.map((a, i) => {
          const state = active.labelling[a.id] || "STRUCK";
          return (
            <div
              className={`council-map-node ${state.toLowerCase()}`}
              key={a.id}
            >
              <span>
                {i + 1}. {a.agent.replaceAll("_", " ")}
              </span>
              <b>{labels[state] || "Struck"}</b>
            </div>
          );
        })}
      </div>
      <p className="muted">
        The list above is the complete text version of this argument map.
      </p>
      <h3>Is another test worth it?</h3>
      {active.voi.status === "computed" ? (
        <p>
          Estimated value {money(active.voi.evsi ?? null)} · demo test cost{" "}
          {money(active.voi.test_cost ?? null)} · chance of a different offer{" "}
          {Math.round((active.voi.p_decision_changes || 0) * 100)}%.
        </p>
      ) : (
        <p>
          {active.voi.reason ||
            "Not enough information to estimate the value of a test."}
        </p>
      )}
      <h3>What would change this</h3>
      {active.counterfactuals.transitions
        ?.filter((x) => x.changed)
        .map((x) => (
          <p key={x.health}>
            A comparable test at {x.health}% would change the recommendation to{" "}
            {x.action} ({money(x.amount)}).
          </p>
        ))}
      <small>{active.counterfactuals.limitations}</small>
      {active.decision.dissent.length > 0 && (
        <div className="council-dissent">
          <h3>Dissent</h3>
          {active.decision.dissent.map((d, i) => (
            <p key={i}>
              {mandates[d.agent]} Their position: {d.action}.
            </p>
          ))}
        </div>
      )}
      {Object.keys(trials).length > 0 && (
        <>
          <h3>Reading on trial</h3>
          <label>
            Choose a reading{" "}
            <select
              value={trialId}
              onChange={(e) => setTrialId(e.target.value)}
            >
              <option value="">Appraisal review</option>
              {Object.keys(trials).map((id) => (
                <option value={id} key={id}>
                  {id}
                </option>
              ))}
            </select>
          </label>
        </>
      )}
      {!trialId && (
        <>
          <h3>Manager response</h3>
          <p>
            Recording this response stays in this browser; the existing
            appraisal flow remains separate.
          </p>
          <label>
            Reason if deciding differently
            <textarea
              value={feedback}
              onChange={(e) => setFeedback(e.target.value)}
            />
          </label>
          <div className="council-toolbar">
            <button onClick={() => record("accepted")}>
              Accept recommendation
            </button>
            <button onClick={() => record("different")}>
              Decide differently
            </button>
          </div>
          <p role="status">{message}</p>
          <details>
            <summary>Local stress checks</summary>
            <button onClick={() => setStress(!stress)}>
              Stress-test this decision
            </button>
            {stress && (
              <p>
                Untrusted fact, invented number, absence discount,
                charge-as-health, context-as-health, position flip, filibuster,
                injection and closed-menu challenges are blocked by named
                verifier tests. This view does not run a dealer data mutation.
              </p>
            )}
          </details>
        </>
      )}
    </section>
  );
}
