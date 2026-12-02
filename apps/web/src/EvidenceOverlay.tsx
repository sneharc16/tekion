import { useRef, useState } from "react";

export type ProposedField = {
  name: string;
  value: string | number;
  unit: string | null;
  bbox: number[] | null;
  confidence: number | null;
  source_text: string;
  rule: string;
};
type ClusterTask = {
  status: string;
  synthetic?: boolean;
  message?: string;
  detections: { label: string; bbox: number[]; score: number }[];
  value?: number;
  unit?: string | null;
};
export type VisionRun = {
  id: string;
  status: string;
  fields: ProposedField[];
  candidate: { review_flags: string[] };
  quality?: { messages?: string[] };
  scene?: { status: string; label?: string; message?: string };
  odometer?: ClusterTask;
  lamps?: ClusterTask;
};
const labels: Record<string, string> = {
  health: "Health",
  charge: "Charge, not health",
  odometer: "Odometer",
  date: "Reading date",
  vin: "VIN",
};

export function EvidenceOverlay({
  src,
  run,
  onUse,
  onRetake,
}: {
  src: string;
  run?: VisionRun;
  onUse: (field: ProposedField) => void;
  onRetake: () => void;
}) {
  const [size, setSize] = useState({ width: 1, height: 1 });
  const [selected, setSelected] = useState<number | null>(null);
  const refs = useRef<(HTMLLIElement | null)[]>([]);
  const fields = run?.fields || [];
  const detections = [
    ...(run?.odometer?.detections || []),
    ...(run?.lamps?.detections || []),
  ];
  const synthetic = run?.odometer?.synthetic || run?.lamps?.synthetic;
  function focus(index: number) {
    setSelected(index);
    refs.current[index]?.focus();
  }
  return (
    <section className="vision-review" aria-label="Photo evidence review">
      <div className="vision-image">
        <img
          src={src}
          alt="Original uploaded diagnostic evidence"
          onLoad={(e) =>
            setSize({
              width: e.currentTarget.naturalWidth,
              height: e.currentTarget.naturalHeight,
            })
          }
        />
        {(fields.some((f) => f.bbox) || detections.length > 0) && (
          <svg
            viewBox={`0 0 ${size.width} ${size.height}`}
            aria-label="Detected field locations"
          >
            {detections.map((d, i) => (
              <g
                key={`region-${i}`}
                className="vision-box neutral"
                aria-hidden="true"
              >
                <rect
                  x={d.bbox[0] * size.width}
                  y={d.bbox[1] * size.height}
                  width={(d.bbox[2] - d.bbox[0]) * size.width}
                  height={(d.bbox[3] - d.bbox[1]) * size.height}
                  vectorEffect="non-scaling-stroke"
                  strokeDasharray="6 4"
                />
                <text
                  x={d.bbox[0] * size.width}
                  y={Math.max(size.width / 36, d.bbox[1] * size.height - 8)}
                  fontSize={size.width / 36}
                >
                  {d.label.replaceAll("_", " ")}
                </text>
              </g>
            ))}
            {fields.map(
              (f, i) =>
                f.bbox && (
                  <g
                    key={i}
                    className={`vision-box ${f.name === "charge" ? "charge" : f.name === "health" ? "health" : "neutral"} ${selected === i ? "selected" : ""}`}
                    role="button"
                    tabIndex={0}
                    aria-label={`${labels[f.name] || f.name}: ${f.value} ${f.unit || ""}. Focus detected field.`}
                    onClick={() => focus(i)}
                    onFocus={() => setSelected(i)}
                    onKeyDown={(e) => {
                      if (e.key === "Enter" || e.key === " ") {
                        e.preventDefault();
                        focus(i);
                      }
                    }}
                  >
                    <rect
                      x={f.bbox[0] * size.width}
                      y={f.bbox[1] * size.height}
                      width={(f.bbox[2] - f.bbox[0]) * size.width}
                      height={(f.bbox[3] - f.bbox[1]) * size.height}
                      vectorEffect="non-scaling-stroke"
                    />
                    <text
                      x={f.bbox[0] * size.width}
                      y={Math.max(size.width / 36, f.bbox[1] * size.height - 8)}
                      fontSize={size.width / 36}
                    >
                      {labels[f.name] || f.name}
                    </text>
                  </g>
                ),
            )}
          </svg>
        )}
      </div>
      {run && (
        <div className="vision-fields">
          <h3>Proposed from the photo</h3>
          <p>Check each value against the image. Nothing is confirmed yet.</p>
          {run.scene?.label && (
            <span className="badge">
              {run.scene.label.replaceAll("_", " ")}
            </span>
          )}
          {run.scene?.message && <p className="warning">{run.scene.message}</p>}
          {run.quality?.messages?.map((m, i) => (
            <p className="warning" key={i}>
              {m}
            </p>
          ))}
          {(detections.length > 0 || synthetic) && (
            <section
              className="vision-regions"
              aria-label="Experimental region detections"
            >
              <h4>Experimental region detections</h4>
              {synthetic && (
                <p>
                  Synthetic-trained prototype. Real-photo accuracy is not
                  evaluated. Check every region against the image.
                </p>
              )}
              {detections.length === 0 ? (
                <p>No supported region identified.</p>
              ) : (
                <ul>
                  {detections.map((d, i) => (
                    <li key={i}>
                      {d.label.replaceAll("_", " ")} · review required
                    </li>
                  ))}
                </ul>
              )}
              {run?.odometer?.value != null && (
                <p>
                  Proposed odometer: {run.odometer.value.toLocaleString()}{" "}
                  {run.odometer.unit || "unit unknown"}. Verify before entering
                  it below.
                </p>
              )}
            </section>
          )}
          <button type="button" onClick={onRetake}>
            Retake photo
          </button>
          {fields.length === 0 && (
            <p>No fields identified. Enter a confirmed reading manually.</p>
          )}
          <ul className="vision-field-list">
            {fields.map((f, i) => (
              <li
                key={i}
                ref={(el) => {
                  refs.current[i] = el;
                }}
                tabIndex={-1}
                onFocus={() => setSelected(i)}
                onMouseEnter={() => setSelected(i)}
                className={selected === i ? "selected" : ""}
              >
                <strong>
                  {labels[f.name] || f.name}: {f.value} {f.unit}
                </strong>
                <small>
                  {f.confidence === null
                    ? "OCR score unavailable"
                    : `OCR pairing score ${Math.round(f.confidence * 100)}% · review required`}
                  {!f.bbox && " · location unavailable"}
                </small>
                <small>{f.source_text}</small>
                {f.name !== "vin" ? (
                  <button type="button" onClick={() => onUse(f)}>
                    Use this value
                  </button>
                ) : (
                  <p>Verify this VIN against the vehicle record.</p>
                )}
              </li>
            ))}
          </ul>
          <ul className="vision-flags">
            {run.candidate.review_flags.map((f) => (
              <li key={f}>{f}</li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}

export async function photoHint(file: File): Promise<string> {
  if (!window.createImageBitmap) return "";
  let image: ImageBitmap | undefined;
  try {
    image = await createImageBitmap(file);
    const canvas = document.createElement("canvas");
    const scale = Math.min(1, 320 / Math.max(image.width, image.height));
    canvas.width = Math.max(3, Math.round(image.width * scale));
    canvas.height = Math.max(3, Math.round(image.height * scale));
    const ctx = canvas.getContext("2d");
    if (!ctx) return "";
    ctx.drawImage(image, 0, 0, canvas.width, canvas.height);
    const data = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
    const gray = (x: number, y: number) => {
      const i = 4 * (y * canvas.width + x);
      return 0.299 * data[i] + 0.587 * data[i + 1] + 0.114 * data[i + 2];
    };
    let sum = 0,
      squares = 0,
      count = 0;
    for (let y = 1; y < canvas.height - 1; y++)
      for (let x = 1; x < canvas.width - 1; x++) {
        const value =
          gray(x - 1, y) +
          gray(x + 1, y) +
          gray(x, y - 1) +
          gray(x, y + 1) -
          4 * gray(x, y);
        sum += value;
        squares += value * value;
        count++;
      }
    return squares / count - (sum / count) ** 2 < 35
      ? "This photo may be blurred. Check the text before uploading another photo."
      : "";
  } catch {
    return "";
  } finally {
    image?.close();
  }
}
