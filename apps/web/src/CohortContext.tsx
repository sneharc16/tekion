export type Cohort = {
  status: string;
  reason: string;
  cold_start: boolean;
  interval?: number[];
  expectation?: string;
  assumptions?: string[];
  proxy: { label: string; basis: string };
  fleet_reference: {
    label: string;
    summary: string;
    limitations: string;
    source_url: string;
    source_date: string;
  };
};
export function CohortContext({ context }: { context: Cohort }) {
  return (
    <section className="card cohort-context" aria-label="Modeled pack context">
      <span className="eyebrow">SCENARIO CONTEXT · STAFF ONLY</span>
      <h2>Modeled range for similar packs</h2>
      {context.cold_start && (
        <p>
          No usable measurement for this vehicle. Context only, not an estimate.
        </p>
      )}
      {context.status === "context" && context.interval ? (
        <>
          <p className="cohort-range">
            <strong>{context.interval.join("–")}%</strong> of reference capacity
          </p>
          <p>
            Spread across illustrative duty scenarios. Not a calibrated
            vehicle-health interval.
          </p>
          {context.expectation && <p className="info">{context.expectation}</p>}
        </>
      ) : (
        <p>{context.reason}</p>
      )}
      <p>
        {context.proxy.label} · <strong>{context.proxy.basis}</strong>
      </p>
      <details>
        <summary>Assumptions and fleet context</summary>
        <ul>
          {context.assumptions?.map((a) => (
            <li key={a}>{a}</li>
          ))}
        </ul>
        <h3>{context.fleet_reference.label}</h3>
        <p>{context.fleet_reference.summary}</p>
        <p>{context.fleet_reference.limitations}</p>
        <a
          href={context.fleet_reference.source_url}
          target="_blank"
          rel="noreferrer"
        >
          View Geotab source · Jan 13, 2026
        </a>
      </details>
    </section>
  );
}
