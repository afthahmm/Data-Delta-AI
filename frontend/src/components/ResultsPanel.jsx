import { lazy, Suspense } from "react";
const ResultChart = lazy(() => import("./ResultChart"));
import { downloadComparisonCsv } from "../utils/exportCsv";

function SummaryCard({ label, value }) {
  return (
    <div className="dd-summary-card">
      <span>{label}</span>
      <strong>{value ?? "N/A"}</strong>
    </div>
  );
}

export default function ResultsPanel({ result }) {
  const isGrouped = result.operation === "grouped_sum";
  const summary = result.summary || {};
  return (
    <section className="dd-results" aria-label="Verified comparison results">
      <div className="dd-results-head">
        <div>
          <p className="dd-eyebrow">Python-calculated result</p>
          <h3>{isGrouped ? "Category totals" : "Record differences"}</h3>
        </div>
        <button
          type="button"
          className="dd-secondary"
          onClick={() => downloadComparisonCsv(result)}
        >
          Download CSV report
        </button>
      </div>
      <div className="dd-summary-grid">
        {isGrouped ? (
          <>
            <SummaryCard label="Old total" value={summary.old} />
            <SummaryCard label="New total" value={summary.new} />
            <SummaryCard label="Difference" value={summary.difference} />
            <SummaryCard
              label="Percent change"
              value={
                summary.percent_change == null
                  ? "N/A"
                  : `${Number(summary.percent_change).toFixed(2)}%`
              }
            />
          </>
        ) : (
          <>
            <SummaryCard label="Added" value={summary.added} />
            <SummaryCard label="Removed" value={summary.removed} />
            <SummaryCard label="Modified" value={summary.modified} />
            <SummaryCard label="Unchanged" value={summary.unchanged} />
          </>
        )}
      </div>
      {isGrouped ? (
        <div className="dd-table-scroll">
          <table className="dd-table">
            <thead>
              <tr>
                <th>Category</th>
                <th>Old</th>
                <th>New</th>
                <th>Difference</th>
                <th>Percent</th>
              </tr>
            </thead>
            <tbody>
              {(result.rows || []).map((row) => (
                <tr key={row.category}>
                  <td>{row.category}</td>
                  <td>{row.old}</td>
                  <td>{row.new}</td>
                  <td>{row.difference}</td>
                  <td>
                    {row.percent_change == null
                      ? "N/A"
                      : `${Number(row.percent_change).toFixed(2)}%`}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div>
          <p>
            <b>Added IDs:</b>{" "}
            {(result.records?.added_ids || []).join(", ") || "None"}
          </p>
          <p>
            <b>Removed IDs:</b>{" "}
            {(result.records?.removed_ids || []).join(", ") || "None"}
          </p>
          <p>
            <b>Unchanged IDs:</b>{" "}
            {(result.records?.unchanged_ids || []).join(", ") || "None"}
          </p>
          <div className="dd-table-scroll">
            <table className="dd-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Old field</th>
                  <th>New field</th>
                  <th>Old value</th>
                  <th>New value</th>
                </tr>
              </thead>
              <tbody>
                {(result.records?.modified_records || []).flatMap((entry) =>
                  entry.changes.map((change, index) => (
                    <tr key={`${entry.id}-${index}`}>
                      <td>{entry.id}</td>
                      <td>{change.old_column}</td>
                      <td>{change.new_column}</td>
                      <td>{change.old ?? "(missing)"}</td>
                      <td>{change.new ?? "(missing)"}</td>
                    </tr>
                  )),
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}
      {isGrouped && (
        <Suspense fallback={<p>Loading chart…</p>}>
          <ResultChart result={result} />
        </Suspense>
      )}
      <section className="dd-explanation">
        <h4>Why this result?</h4>
        <p>{result.calculation_note}</p>
        {isGrouped && (
          <p>
            For example, a category's difference is its New total minus its Old
            total. Percent is unavailable when Old = 0.
          </p>
        )}
        {!isGrouped && (
          <p>
            “Removed” means absent from the new snapshot; it does not prove
            real-life deletion.
          </p>
        )}
      </section>
      {(result.warnings || []).length > 0 && (
        <section className="dd-warnings" aria-label="Comparison warnings">
          <h4>Warnings</h4>
          <ul>
            {result.warnings.map((warning, index) => (
              <li key={index}>{warning}</li>
            ))}
          </ul>
        </section>
      )}
    </section>
  );
}
