import { useState } from "react";

export type ScanLog = {
  id: string;
  status: string;
  headers: string[];
  rows: number;
  flags: string[];
  candidate: Record<string, string | number>;
  energy?: { usable_kwh: number; basis: string; note: string } | null;
  series: { row: number; soh: number | null; soc: number | null }[];
};
const fields: Record<string, string> = {
  timestamp: "Timestamp (ISO with timezone)",
  soh: "Reported battery health (%)",
  soc: "State of charge (%)",
  odometer: "Odometer",
  charge_kwh: "Cumulative charge energy (kWh)",
  current: "Pack current (A)",
  min_cell_v: "Minimum cell voltage (V)",
  max_cell_v: "Maximum cell voltage (V)",
  min_temp_c: "Minimum battery temperature (°C)",
  max_temp_c: "Maximum battery temperature (°C)",
};
export function ScanLogImport({
  vehicleId,
  api,
  result,
  onResult,
  onUse,
  disabled,
}: {
  vehicleId: string;
  api: <T = any>(url: string, body?: any) => Promise<T>;
  result: ScanLog | null;
  onResult: (result: ScanLog) => void;
  onUse: (result: ScanLog) => void;
  disabled: boolean;
}) {
  const [file, setFile] = useState<File | null>(null);
  const [mapping, setMapping] = useState<Record<string, string>>({});
  const [unit, setUnit] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  async function upload(mapped = false) {
    if (!file) return;
    setBusy(true);
    setError("");
    const body = new FormData();
    body.append("file", file);
    if (mapped) {
      body.append(
        "mapping",
        JSON.stringify(
          Object.fromEntries(Object.entries(mapping).filter(([, v]) => v)),
        ),
      );
      if (unit) body.append("odometer_unit", unit);
    }
    try {
      onResult(await api<ScanLog>(`/vehicles/${vehicleId}/scan-logs`, body));
    } catch (e) {
      setError(String(e));
    } finally {
      setBusy(false);
    }
  }
  return (
    <section className="card scan-log" aria-label="Scan-tool log import">
      <h2>Import scan-tool log</h2>
      <p>
        A CSV export can propose a reported health value. Review its columns and
        context before using it.
      </p>
      <label>
        Scan-tool CSV file
        <input
          type="file"
          accept=".csv,text/csv"
          disabled={disabled || busy}
          onChange={(e) => {
            setFile(e.target.files?.[0] || null);
            setMapping({});
            setError("");
          }}
        />
      </label>
      <small>UTF-8 CSV · up to 5 MB · 200,000 rows maximum</small>
      <button
        type="button"
        disabled={!file || disabled || busy}
        onClick={() => upload()}
      >
        Review scan-tool log
      </button>
      {busy && (
        <p role="status">Reading the CSV. No evidence is being confirmed.</p>
      )}
      {error && (
        <p className="warning" role="alert">
          {error}
        </p>
      )}
      {result && (
        <>
          <p role="status">
            {result.rows.toLocaleString()} rows reviewed. Nothing has been added
            to the Timeline.
          </p>
          {result.status === "mapping_required" && (
            <>
              <h3>Match the visible columns</h3>
              <p>
                Map only fields you can identify. SOC or charge columns cannot
                supply health. Select the file again if you returned to this
                draft.
              </p>
              <div className="form-grid">
                {Object.entries(fields).map(([key, label]) => (
                  <label key={key}>
                    {label}
                    <select
                      value={mapping[key] || ""}
                      onChange={(e) =>
                        setMapping({ ...mapping, [key]: e.target.value })
                      }
                    >
                      <option value="">Not available</option>
                      {result.headers.map((h) => (
                        <option key={h} value={h}>
                          {h}
                        </option>
                      ))}
                    </select>
                  </label>
                ))}
                <label>
                  Log odometer unit
                  <select
                    value={unit}
                    onChange={(e) => setUnit(e.target.value)}
                  >
                    <option value="">Not visible</option>
                    <option value="mi">Miles</option>
                    <option value="km">Kilometers</option>
                  </select>
                </label>
              </div>
              <button
                type="button"
                disabled={!file || busy || disabled}
                onClick={() => upload(true)}
              >
                Apply column mapping
              </button>
            </>
          )}
          <ul className="warning">
            {result.flags.map((flag) => (
              <li key={flag}>{flag}</li>
            ))}
          </ul>
          {result.status === "review" && (
            <>
              <div className="scan-candidate">
                <strong>
                  {result.candidate.value === undefined
                    ? "No health value proposed"
                    : `${result.candidate.value}% reported battery health`}
                </strong>
                <p>
                  {result.candidate.value !== undefined
                    ? `Median of ${result.candidate.stable_rows} rows in the final stable window. BMS capacity estimate.`
                    : "A charge or energy column is not a confirmed health reading."}
                </p>
              </div>
              {result.energy && (
                <p className="info">
                  {result.energy.usable_kwh} kWh · {result.energy.basis}.{" "}
                  {result.energy.note}
                </p>
              )}
              {result.series.length > 0 && (
                <>
                  <svg
                    className="scan-chart"
                    viewBox="0 0 360 150"
                    role="img"
                    aria-label="Reported health and charge, from 0 to 100 percent by CSV row. Values are listed below."
                  >
                    {[0, 50, 100].map((v) => (
                      <g key={v}>
                        <line
                          x1="36"
                          x2="350"
                          y1={125 - v}
                          y2={125 - v}
                          stroke="#d8dfdb"
                        />
                        <text x="0" y={129 - v}>
                          {v}%
                        </text>
                      </g>
                    ))}
                    {(["soh", "soc"] as const).map((key) => (
                      <g key={key}>
                        {result.series.map(
                          (p, i) =>
                            p[key] !== null && (
                              <circle
                                key={i}
                                cx={
                                  36 +
                                  (314 * (p.row - 1)) /
                                    Math.max(1, result.rows - 1)
                                }
                                cy={125 - p[key]!}
                                r="2.5"
                                fill={key === "soh" ? "#135a45" : "#9a6100"}
                              />
                            ),
                        )}
                      </g>
                    ))}
                    <text x="36" y="148">
                      Row 1
                    </text>
                    <text x="350" y="148" textAnchor="end">
                      Row {result.rows}
                    </text>
                  </svg>
                  <p className="muted">
                    Green: reported health · Amber: charge, not health. Sampled
                    CSV rows; no fitted trend.
                  </p>
                  <details>
                    <summary>View chart values</summary>
                    <div className="table-scroll">
                      <table>
                        <thead>
                          <tr>
                            <th>CSV row</th>
                            <th>Health (%)</th>
                            <th>Charge (%)</th>
                          </tr>
                        </thead>
                        <tbody>
                          {result.series.map((row) => (
                            <tr key={row.row}>
                              <td>{row.row}</td>
                              <td>{row.soh ?? "Unknown"}</td>
                              <td>{row.soc ?? "Unknown"}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </details>
                </>
              )}
              <button
                type="button"
                className="primary"
                disabled={
                  disabled || busy || result.candidate.value === undefined
                }
                onClick={() => onUse(result)}
              >
                Use as draft values
              </button>
              <p className="muted">
                The editable form and explicit confirmation below still apply.
              </p>
            </>
          )}
        </>
      )}
    </section>
  );
}
