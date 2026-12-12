import { useState } from "react";
import ResultsPanel from "./ResultsPanel";
import "./comparison-workspace.css";

const API_BASE = (import.meta.env.VITE_API_BASE_URL || "").replace(/\/$/, "");

export async function postFiles(path, oldFile, newFile, extraFields = {}) {
  const form = new FormData();
  form.append("old_file", oldFile);
  form.append("new_file", newFile);
  for (const [key, value] of Object.entries(extraFields)) {
    form.append(key, value);
  }
  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      method: "POST",
      body: form,
    });
  } catch {
    throw new Error("Cannot connect to Django. Check the server and API URL.");
  }
  const text = await response.text();
  let data;
  try {
    data = JSON.parse(text);
  } catch {
    throw new Error(
      `Django returned non-JSON HTTP ${response.status}. Check the proxy/server.`,
    );
  }
  if (!response.ok) {
    throw new Error(data.error || data.detail || `HTTP ${response.status}`);
  }
  return data;
}

function ColumnSelect({ label, columns, value, onChange }) {
  return (
    <label className="dd-field">
      <span>{label}</span>
      <select
        value={value}
        onChange={(event) => onChange(event.target.value)}
        required
      >
        <option value="">Select a column</option>
        {columns.map((column) => (
          <option key={column} value={column}>
            {column}
          </option>
        ))}
      </select>
    </label>
  );
}

export default function ComparisonWorkspace({
  oldFile,
  newFile,
  oldColumns,
  newColumns,
  schemasReady,
}) {
  const [operation, setOperation] = useState("grouped_sum");
  const [oldCategory, setOldCategory] = useState("");
  const [newCategory, setNewCategory] = useState("");
  const [oldAmount, setOldAmount] = useState("");
  const [newAmount, setNewAmount] = useState("");
  const [oldId, setOldId] = useState("");
  const [newId, setNewId] = useState("");
  const [fieldPairs, setFieldPairs] = useState([{ old: "", new: "" }]);
  const [question, setQuestion] = useState("");
  const [busy, setBusy] = useState(false);
  const [suggesting, setSuggesting] = useState(false);
  const [reviewing, setReviewing] = useState(false);
  const [confirmedContext, setConfirmedContext] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [result, setResult] = useState(null);

  function buildPlan() {
    if (operation === "grouped_sum") {
      if (![oldCategory, newCategory, oldAmount, newAmount].every(Boolean)) {
        throw new Error("Select all four category/amount columns.");
      }
      return {
        operation: "grouped_sum",
        aggregation: "sum",
        old_category_column: oldCategory,
        new_category_column: newCategory,
        old_value_column: oldAmount,
        new_value_column: newAmount,
      };
    }
    if (!oldId || !newId || fieldPairs.some((pair) => !pair.old || !pair.new)) {
      throw new Error("Choose both ID columns and every compared field pair.");
    }
    return {
      operation: "record_diff",
      old_id_column: oldId,
      new_id_column: newId,
      compare_columns: fieldPairs,
    };
  }

  function editPair(index, side, value) {
    setResult(null);
    setNotice("");
    setFieldPairs((current) =>
      current.map((pair, position) =>
        position === index ? { ...pair, [side]: value } : pair,
      ),
    );
    setReviewing(false);
  }

  function updateMode(value) {
    setOperation(value);
    setReviewing(false);
    setResult(null);
    setError("");
  }

  function startReview(event) {
    event.preventDefault();
    setError("");
    setNotice("");
    try {
      if (!schemasReady)
        throw new Error("Select and check both CSV schemas first.");
      buildPlan();
      setReviewing(true);
      setConfirmedContext(false);
      setResult(null);
    } catch (cause) {
      setError(cause.message);
    }
  }

  async function approveAndCompare() {
    if (!schemasReady || busy || !confirmedContext) return;
    setBusy(true);
    setError("");
    setNotice("");
    setResult(null);
    try {
      const plan = buildPlan();
      const data = await postFiles("/api/v2/compare/", oldFile, newFile, {
        plan: JSON.stringify(plan),
        approved: "true",
      });
      setResult(data);
      setNotice("Python completed the approved comparison.");
      setReviewing(false);
    } catch (cause) {
      setError(cause.message);
    } finally {
      setBusy(false);
    }
  }

  async function suggestWithAi() {
    if (!schemasReady || !question.trim() || suggesting) return;
    setSuggesting(true);
    setError("");
    setNotice("");
    setReviewing(false);
    setResult(null);
    try {
      const response = await postFiles("/api/v2/suggest/", oldFile, newFile, {
        question: question.trim(),
      });
      if (response.status === "manual_fallback") {
        setNotice("AI unavailable. Manual configuration still works.");
        return;
      }
      const plan = response.plan;
      if (!plan || !["grouped_sum", "record_diff"].includes(plan.operation)) {
        throw new Error("AI plan not understood. Configure manually.");
      }
      if (plan.operation === "grouped_sum") {
        setOldCategory(plan.old_category_column);
        setNewCategory(plan.new_category_column);
        setOldAmount(plan.old_value_column);
        setNewAmount(plan.new_value_column);
      } else {
        setOldId(plan.old_id_column);
        setNewId(plan.new_id_column);
        setFieldPairs(plan.compare_columns);
      }
      setOperation(plan.operation);
      setNotice(
        "AI suggested a plan. Review every mapped column; it has NOT run.",
      );
    } catch (cause) {
      setError(cause.message);
      setNotice("You can continue using Configure manually.");
    } finally {
      setSuggesting(false);
    }
  }

  if (!schemasReady) {
    return (
      <p className="dd-hint">
        Select both valid CSV files to configure a comparison.
      </p>
    );
  }

  let previewPlan = null;
  if (reviewing) {
    try {
      previewPlan = buildPlan();
    } catch {
      previewPlan = null;
    }
  }

  return (
    <section className="dd-workspace" aria-label="Comparison configuration">
      <header className="dd-header">
        <p className="dd-eyebrow">DataDelta AI Pro / Compare</p>
        <h2>Configure your comparison</h2>
        <p>
          Column mappings are your decision. Python verifies the calculations.
        </p>
      </header>

      <fieldset className="controls" disabled={busy || suggesting}>
        <div className="dd-ai-box">
          <label className="dd-field">
            <span>What do you want to compare? (Optional AI suggestion)</span>
            <textarea
              rows={3}
              maxLength={1000}
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Compare expenses by category across these two months"
            />
          </label>
          <button
            type="button"
            className="dd-secondary"
            disabled={suggesting || !question.trim()}
            onClick={suggestWithAi}
          >
            {suggesting ? "Checking suggestion…" : "Suggest with AI (optional)"}
          </button>
          <p className="dd-small">
            AI gets your question and column names, not full CSV rows. Avoid
            personal details in the question.
          </p>
        </div>

        <form
          onChange={() => {
            setResult(null);
            setNotice("");
            setError("");
          }}
          onSubmit={startReview}
          className="dd-config-form"
        >
          <fieldset className="dd-modes">
            <legend>Comparison mode</legend>
            <label>
              <input
                type="radio"
                name="dd-operation"
                checked={operation === "grouped_sum"}
                onChange={() => updateMode("grouped_sum")}
              />{" "}
              Category totals
            </label>
            <label>
              <input
                type="radio"
                name="dd-operation"
                checked={operation === "record_diff"}
                onChange={() => updateMode("record_diff")}
              />{" "}
              Record changes
            </label>
          </fieldset>

          {operation === "grouped_sum" ? (
            <div className="dd-grid">
              <ColumnSelect
                label="Old category column"
                columns={oldColumns}
                value={oldCategory}
                onChange={(value) => {
                  setOldCategory(value);
                  setReviewing(false);
                }}
              />
              <ColumnSelect
                label="New category column"
                columns={newColumns}
                value={newCategory}
                onChange={(value) => {
                  setNewCategory(value);
                  setReviewing(false);
                }}
              />
              <ColumnSelect
                label="Old numeric amount column"
                columns={oldColumns}
                value={oldAmount}
                onChange={(value) => {
                  setOldAmount(value);
                  setReviewing(false);
                }}
              />
              <ColumnSelect
                label="New numeric amount column"
                columns={newColumns}
                value={newAmount}
                onChange={(value) => {
                  setNewAmount(value);
                  setReviewing(false);
                }}
              />
            </div>
          ) : (
            <>
              <div className="dd-grid">
                <ColumnSelect
                  label="Old unique ID column"
                  columns={oldColumns}
                  value={oldId}
                  onChange={(value) => {
                    setOldId(value);
                    setReviewing(false);
                  }}
                />
                <ColumnSelect
                  label="New unique ID column"
                  columns={newColumns}
                  value={newId}
                  onChange={(value) => {
                    setNewId(value);
                    setReviewing(false);
                  }}
                />
              </div>
              <h3>Fields to compare</h3>
              {fieldPairs.map((pair, index) => (
                <div className="dd-pair" key={index}>
                  <ColumnSelect
                    label={`Old field ${index + 1}`}
                    columns={oldColumns}
                    value={pair.old}
                    onChange={(value) => editPair(index, "old", value)}
                  />
                  <ColumnSelect
                    label={`New field ${index + 1}`}
                    columns={newColumns}
                    value={pair.new}
                    onChange={(value) => editPair(index, "new", value)}
                  />
                  {fieldPairs.length > 1 && (
                    <button
                      type="button"
                      className="dd-text-button"
                      onClick={() => {
                        setResult(null);
                        setNotice("");
                        setFieldPairs((current) =>
                          current.filter((_, i) => i !== index),
                        );
                        setReviewing(false);
                      }}
                    >
                      Remove pair
                    </button>
                  )}
                </div>
              ))}
              <button
                type="button"
                className="dd-secondary"
                disabled={fieldPairs.length >= 30}
                onClick={() => {
                  setResult(null);
                  setNotice("");
                  setFieldPairs((current) => [
                    ...current,
                    { old: "", new: "" },
                  ]);
                  setReviewing(false);
                }}
              >
                + Add another field pair
              </button>
            </>
          )}
          <p className="dd-small">
            Missing categories are not assumed to mean zero. Unique IDs must be
            present and non-duplicate.
          </p>
          <button type="submit" className="dd-primary">
            Review selected plan
          </button>
        </form>
      </fieldset>

      {reviewing && previewPlan && (
        <div className="dd-review">
          <h3>Review before execution</h3>
          <p>
            Check the operation and every column mapping. No comparison has run
            yet.
          </p>
          <pre>{JSON.stringify(previewPlan, null, 2)}</pre>
          <label className="dd-confirm">
            <input
              type="checkbox"
              checked={confirmedContext}
              onChange={(event) => setConfirmedContext(event.target.checked)}
            />
            I confirm these mappings and that the two files use comparable units
            and periods.
          </label>
          <div className="dd-actions">
            <button
              className="dd-primary"
              type="button"
              onClick={approveAndCompare}
              disabled={busy || !confirmedContext}
            >
              {busy ? "Python is comparing…" : "Approve & compare"}
            </button>
            <button
              className="dd-secondary"
              type="button"
              disabled={busy}
              onClick={() => setReviewing(false)}
            >
              Edit plan
            </button>
          </div>
        </div>
      )}

      {notice && (
        <p className="dd-notice" role="status">
          {notice}
        </p>
      )}
      {error && (
        <p className="dd-error" role="alert">
          {error}
        </p>
      )}
      {result && <ResultsPanel result={result} />}
    </section>
  );
}
