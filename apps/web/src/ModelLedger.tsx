import { useQuery } from "@tanstack/react-query";

type Model = {
  id: string;
  name: string;
  version: string | null;
  task: string;
  status: string;
  licence: string;
  data: string;
  limitations: string;
  fallback: string;
  artifact_sha256?: string;
  provider?: string;
  evaluation: { label: string; metrics: string[]; source?: string };
};
type Api = <T = any>(path: string, body?: any) => Promise<T>;
export function ModelLedger({ api }: { api: Api }) {
  const q = useQuery({
    queryKey: ["models"],
    queryFn: () => api<{ models: Model[] }>("/models"),
    staleTime: 60000,
  });
  return (
    <section className="model-ledger" aria-label="Models ledger">
      <h2>Models</h2>
      <p>AI proposes. Evidence decides. A person confirms.</p>
      {q.isPending && (
        <p role="status">Loading model availability and saved evaluations…</p>
      )}
      {q.error && (
        <div className="warning">
          <p>
            Model information could not load. Saved vehicle evidence remains
            available.
          </p>
          <button onClick={() => q.refetch()}>Retry models</button>
        </div>
      )}
      <div className="model-grid">
        {q.data?.models.map((m) => (
          <article className="card" key={m.id}>
            <div className="section-title">
              <h3>{m.name}</h3>
              <span className="badge">{m.status.replaceAll("_", " ")}</span>
            </div>
            <p>{m.task}</p>
            <p>{m.limitations}</p>
            <details>
              <summary>Sources, evaluation and fallback</summary>
              <dl>
                <dt>Version</dt>
                <dd>{m.version || "Not installed"}</dd>
                <dt>Licence</dt>
                <dd>{m.licence}</dd>
                <dt>Data</dt>
                <dd>{m.data}</dd>
                <dt>Fallback</dt>
                <dd>{m.fallback}</dd>
                {m.provider && (
                  <>
                    <dt>Provider availability</dt>
                    <dd>{m.provider}</dd>
                  </>
                )}
              </dl>
              <strong>{m.evaluation.label}</strong>
              <ul>
                {m.evaluation.metrics.map((metric) => (
                  <li key={metric}>{metric}</li>
                ))}
              </ul>
              {m.evaluation.source && (
                <p className="muted">Saved evaluation: {m.evaluation.source}</p>
              )}
              {m.artifact_sha256 && (
                <p className="model-hash">
                  Artifact / rules SHA-256: {m.artifact_sha256}
                </p>
              )}
            </details>
          </article>
        ))}
      </div>
    </section>
  );
}
export function AssistTile({ api }: { api: Api }) {
  const q = useQuery({
    queryKey: ["assist-summary"],
    queryFn: () =>
      api<{
        proposals_made: number;
        fields_accepted_unchanged: number;
        fields_edited: number;
        accepted_unchanged_percent: number | null;
        soc_traps_caught: number;
        integrity_flags_raised: number;
        basis: string;
      }>("/assist-summary"),
  });
  return (
    <section className="card assist-tile" aria-label="AI assist activity">
      <div className="section-title">
        <h2>AI assist</h2>
        <span className="badge">Saved activity</span>
      </div>
      {q.isPending ? (
        <p role="status">Loading recorded activity…</p>
      ) : q.error ? (
        <>
          <p>Activity could not load.</p>
          <button onClick={() => q.refetch()}>Retry assist activity</button>
        </>
      ) : (
        q.data && (
          <>
            <dl>
              <div>
                <dt>Proposals made</dt>
                <dd>{q.data.proposals_made}</dd>
              </div>
              <div>
                <dt>Fields kept unchanged</dt>
                <dd>
                  {q.data.accepted_unchanged_percent === null
                    ? "No confirmed fields"
                    : `${q.data.accepted_unchanged_percent}% (${q.data.fields_accepted_unchanged})`}
                </dd>
              </div>
              <div>
                <dt>Fields edited</dt>
                <dd>{q.data.fields_edited}</dd>
              </div>
              <div>
                <dt>SOC traps caught</dt>
                <dd>{q.data.soc_traps_caught}</dd>
              </div>
              <div>
                <dt>Integrity flags raised</dt>
                <dd>{q.data.integrity_flags_raised}</dd>
              </div>
            </dl>
            <small>{q.data.basis}</small>
          </>
        )
      )}
    </section>
  );
}
