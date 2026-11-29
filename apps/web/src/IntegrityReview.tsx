export type IntegrityResult = {
  flags: { code: string; message: string }[];
  capture_time_note?: string;
  manager_override?: { reason: string; actor: string; at: string };
};

export function IntegrityReview({ result }: { result?: IntegrityResult }) {
  if (!result) return null;
  return (
    <div className="integrity-review" aria-label="Evidence integrity review">
      {result.flags.length > 0 && (
        <div className="warning">
          <strong>Evidence needs review</strong>
          <ul>
            {result.flags.map((f, i) => (
              <li key={i}>{f.message}</li>
            ))}
          </ul>
          <small>
            These are review signals. They do not establish fraud or a battery
            fault.
          </small>
        </div>
      )}
      {result.capture_time_note && (
        <p className="muted">{result.capture_time_note}</p>
      )}
      {result.manager_override && (
        <details>
          <summary>Manager review recorded</summary>
          <p>{result.manager_override.reason}</p>
        </details>
      )}
    </div>
  );
}
