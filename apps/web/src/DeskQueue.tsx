import { useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Camera,
  ChevronLeft,
  ChevronRight,
  Search,
} from "lucide-react";

type DeskVehicle = {
  id: string;
  stock: string;
  year: number;
  make: string;
  model: string;
  vin: string;
  assessment: {
    last: { date: string } | null;
    interval: number[] | null;
    quality: string;
    reason: string;
  };
  last_appraisal?: { at: string; newer_evidence: boolean };
  recommendation?: { interval: number[] | null; reason?: string };
};

const groups = [
  "Capture reading",
  "Review evidence",
  "Open appraisal",
  "View saved appraisal",
] as const;
function nextTask(v: DeskVehicle, service: boolean) {
  if (!service && v.last_appraisal)
    return v.last_appraisal.newer_evidence ? groups[1] : groups[3];
  if (!v.assessment.interval) return groups[0];
  if (
    service ||
    v.assessment.quality === "limited" ||
    !v.recommendation?.interval
  )
    return groups[1];
  return groups[2];
}

export function DeskQueue({
  vehicles,
  service,
}: {
  vehicles: DeskVehicle[];
  service: boolean;
}) {
  const [filter, setFilter] = useState("All tasks");
  const [search, setSearch] = useState("");
  const [page, setPage] = useState(0);
  const work = vehicles.filter(
    (v) => !service || v.assessment.quality === "limited",
  );
  const counts = work.reduce<Record<string, number>>((result, v) => {
    const task = nextTask(v, service);
    result[task] = (result[task] ?? 0) + 1;
    return result;
  }, {});
  const matches = work
    .filter(
      (v) =>
        (filter === "All tasks" || nextTask(v, service) === filter) &&
        [v.stock, v.year, v.make, v.model, v.vin]
          .join(" ")
          .toLowerCase()
          .includes(search.trim().toLowerCase()),
    )
    .sort(
      (a, b) =>
        groups.indexOf(nextTask(a, service)) -
          groups.indexOf(nextTask(b, service)) ||
        a.stock.localeCompare(b.stock),
    );
  const pages = Math.ceil(matches.length / 4);
  const current = Math.min(page, Math.max(0, pages - 1));
  const start = current * 4;

  return (
    <section className="desk-work" aria-label="Vehicle worklist">
      <header>
        <div>
          <h2>{service ? "Service worklist" : "Appraisal worklist"}</h2>
          <p>
            {service
              ? "Choose a visit to capture or check a reading."
              : "Choose a vehicle by the decision it needs next."}
          </p>
        </div>
        <label className="desk-search">
          <Search size={16} />
          <input
            aria-label="Search worklist"
            type="search"
            placeholder="Stock, VIN or model"
            value={search}
            onChange={(e) => {
              setSearch(e.target.value);
              setPage(0);
            }}
          />
        </label>
      </header>
      <div className="desk-filters" aria-label="Filter by next task">
        {[
          "All tasks",
          ...groups.filter(
            (g) => !service || g === groups[0] || g === groups[1],
          ),
        ].map((g) => (
          <button
            key={g}
            aria-pressed={g === filter}
            onClick={() => {
              setFilter(g);
              setPage(0);
            }}
          >
            {g}
            <span>{g === "All tasks" ? work.length : (counts[g] ?? 0)}</span>
          </button>
        ))}
      </div>
      <ul className="desk-rows">
        {matches.slice(start, start + 4).map((v) => {
          const task = nextTask(v, service);
          const capture = task === "Capture reading";
          const name = [v.year, v.make, v.model].join(" ");
          const reason =
            !service && v.last_appraisal
              ? v.last_appraisal.newer_evidence
                ? "Vehicle record updated since the saved appraisal."
                : "Appraisal saved against this vehicle revision."
              : task === "Review evidence" &&
                  !service &&
                  !v.recommendation?.interval
                ? v.recommendation?.reason
                : v.assessment.reason;
          return (
            <li key={v.id}>
              <div>
                <small>{v.stock}</small>
                <strong>{name}</strong>
              </div>
              <div className="desk-evidence">
                <b>
                  {v.assessment.interval
                    ? v.assessment.interval.join("–") + "% estimated health"
                    : "Health not assessed"}
                </b>
                <span>{reason || "Capture a confirmed health reading."}</span>
              </div>
              <Link
                to={
                  capture
                    ? "/service/" + v.id + "/capture"
                    : "/vehicles/" + v.id
                }
                aria-label={task + " for " + v.stock}
              >
                {capture ? <Camera size={15} /> : null}
                {task}
                <ArrowRight size={14} />
              </Link>
            </li>
          );
        })}
      </ul>
      {!matches.length && (
        <p role="status">
          {work.length
            ? "No vehicles match these filters."
            : "No vehicles currently need this work."}{" "}
          {(search || filter !== "All tasks") && (
            <button
              onClick={() => {
                setFilter("All tasks");
                setSearch("");
                setPage(0);
              }}
            >
              Clear filters
            </button>
          )}
        </p>
      )}
      {matches.length > 0 && (
        <footer>
          <span aria-live="polite">
            {start + 1}–{Math.min(start + 4, matches.length)} of{" "}
            {matches.length} vehicles
          </span>
          <div>
            <button
              aria-label="Previous vehicles"
              disabled={current === 0}
              onClick={() => setPage(current - 1)}
            >
              <ChevronLeft size={17} />
            </button>
            <button
              aria-label="Next vehicles"
              disabled={current + 1 >= pages}
              onClick={() => setPage(current + 1)}
            >
              <ChevronRight size={17} />
            </button>
          </div>
        </footer>
      )}
    </section>
  );
}
