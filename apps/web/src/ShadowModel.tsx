import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
export type Shadow = {
  status: string;
  mean_today?: number;
  interval80?: number[];
  interval95?: number[];
  rate_mean?: number;
  rate_sd?: number;
  rate_basis?: string;
  p_below_80_in_24m?: number;
  agreement?: string;
  innovations?: { id: string; flagged: boolean; message: string | null }[];
};
export function ShadowModel({
  shadow,
  decision,
  api,
}: {
  shadow: Shadow;
  decision: number[] | null;
  api: (path: string) => Promise<any>;
}) {
  const [open, setOpen] = useState(false);
  const backtest = useQuery({
    queryKey: ["shadow-backtest"],
    queryFn: () => api("/health-model/backtest"),
    enabled: open,
  });
  const ranges = [
    { label: "Decision interval", value: decision, tone: "decision" },
    { label: "Shadow · 95% band", value: shadow.interval95, tone: "outer" },
    { label: "Shadow · 80% band", value: shadow.interval80, tone: "inner" },
  ];
  return (
    <section className="card shadow-model" aria-label="Shadow battery model">
      <span className="eyebrow">RESEARCH CONTEXT</span>
      <h2>Shadow model · not used for pricing or reports</h2>
      {shadow.status !== "estimated" ? (
        <p>
          Insufficient vehicle evidence. A prior alone cannot estimate this
          vehicle’s health.
        </p>
      ) : (
        <>
          <p>
            Shadow mean {shadow.mean_today}%. Bands are conditional on model
            assumptions; their real-world coverage is not established.
          </p>
          <div className="shadow-bands">
            {ranges.map((r) => (
              <div key={r.label} className="shadow-row">
                <span>{r.label}</span>
                <strong>
                  {r.value ? r.value.join("–") + "%" : "Not enough evidence"}
                </strong>
                <div className="shadow-track" aria-hidden="true">
                  {r.value && (
                    <i
                      className={r.tone}
                      style={{
                        left: r.value[0] + "%",
                        width: r.value[1] - r.value[0] + "%",
                      }}
                    />
                  )}
                </div>
              </div>
            ))}
            <div className="shadow-scale" aria-hidden="true">
              <span>0% health</span>
              <span>100%</span>
            </div>
          </div>
          <p>
            Rate: {shadow.rate_mean} ± {shadow.rate_sd} percentage points/year
            (one standard deviation; {shadow.rate_basis}).
          </p>
          <p>
            Model probability of health below 80% in 24 months:{" "}
            {((shadow.p_below_80_in_24m || 0) * 100).toFixed(1)}%. This is
            conditional on the assumed model, not a failure probability or
            warranty test.
          </p>
          {shadow.agreement === "disagree" && (
            <p className="warning">
              The two methods disagree. Consider another reading before
              deciding.
            </p>
          )}
          {shadow.rate_basis === "prior only" && (
            <p className="info">
              One independent date cannot establish a longitudinal trend. The
              rate is prior-driven.
            </p>
          )}
        </>
      )}
      <details onToggle={(e) => setOpen(e.currentTarget.open)}>
        <summary>View synthetic backtest summary and assumptions</summary>
        <p>
          Rate prior: −2.0 ± 2.0 percentage points/year. Source noise uses half
          of the decision engine’s source allowance. These are illustrative
          assumptions.
        </p>
        {backtest.isPending && <p>Loading saved evaluation…</p>}
        {backtest.error && (
          <button onClick={() => backtest.refetch()}>
            Retry backtest summary
          </button>
        )}
        {backtest.data?.label ? (
          <>
            <p>{backtest.data.label}</p>
            <p>
              {backtest.data.trajectories} synthetic trajectories;{" "}
              {backtest.data.samples} walk-forward comparisons. Generator:{" "}
              {backtest.data.generator}.
            </p>
            <ul>
              {Object.entries(backtest.data.overall || {}).map(
                ([name, metrics]: [string, any]) => (
                  <li key={name}>
                    {name}: coverage {(metrics.coverage * 100).toFixed(1)}%;
                    mean width {metrics.mean_width.toFixed(2)} pp; centre error{" "}
                    {metrics.mae_truth.toFixed(2)} pp.
                  </li>
                ),
              )}
            </ul>
          </>
        ) : (
          backtest.data && <p>Not yet evaluated</p>
        )}
        <p>
          Promotion requires real dealer readings with coverage within ±5
          percentage points of nominal. This build keeps the method in shadow.
        </p>
      </details>
    </section>
  );
}
