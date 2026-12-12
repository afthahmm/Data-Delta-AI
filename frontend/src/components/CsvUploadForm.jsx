import { useState, useRef } from "react";
import ComparisonWorkspace, { postFiles } from "./ComparisonWorkspace";
import { readCsvColumns } from "../utils/readCsvColumns";

export default function CsvUploadForm() {
  const [files, setFiles] = useState([null, null]);
  const [schema, setSchema] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const revisions = useRef([0, 0]);
  async function select(index, file) {
    const id = ++revisions.current[index];
    setSchema(null);
    setError("");
    function update(value) {
      if (id === revisions.current[index])
        setFiles((previous) =>
          previous.map((item, i) => (i === index ? value : item)),
        );
    }
    update(null);
    if (!file) return;
    update({ file });
    try {
      update({ file, columns: await readCsvColumns(file) });
    } catch (e) {
      update({ file, error: e.message });
    }
  }
  async function check(event) {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      setSchema(
        await postFiles("/api/v2/schema/", files[0].file, files[1].file),
      );
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }
  const ready = files.every((f) => f?.columns);
  return (
    <main>
      <header className="brand">
        <svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true">
          <path
            fill="#146253"
            d="M0 29 15 2h6L6 29zm10 0 11-20 11 20h-7l-4-8-5 8z"
          />
        </svg>
        DataDelta <small>AI PRO</small>
      </header>
      <section className="intro">
        <div>
          <p className="dd-eyebrow">01 / Source files</p>
          <h1>Compare two CSV files</h1>
          <p>Track changes by ID or compare totals across categories.</p>
        </div>
        <svg className="plot" viewBox="0 0 205 90" aria-hidden="true">
          {[38, 62, 44, 74, 57, 82].map((h, i) => (
            <g key={i}>
              <rect
                x={i * 35}
                y={90 - h}
                width="12"
                height={h}
                fill="#28685e"
              />
              <rect
                x={i * 35 + 14}
                y={h / 2}
                width="12"
                height={90 - h / 2}
                fill="#bd7148"
              />
            </g>
          ))}
        </svg>
      </section>
      <form onSubmit={check}>
        <div className="sources">
          {["Old file", "New file"].map((label, i) => (
            <section key={label}>
              <label className="picker">
                <strong>{label}</strong>
                <span>{files[i]?.file.name || "Choose CSV"}</span>
                <input
                  disabled={busy}
                  type="file"
                  accept=".csv"
                  aria-label={label}
                  onChange={(e) => select(i, e.target.files[0])}
                />
              </label>
              {files[i]?.error && <p role="alert">{files[i].error}</p>}
              {files[i]?.columns && <p>{files[i].columns.join(" · ")}</p>}
              {schema && (
                <p>{schema[i ? "new" : "old"].row_count} rows verified</p>
              )}
            </section>
          ))}
        </div>
        <p className="dd-small">
          UTF-8 CSV · 20 MiB per file · Up to 10,000 rows and 200 columns
        </p>
        {ready && (
          <div className="matches">
            {["Shared", "Old only", "New only"].map((title, i) => {
              const names = files[i === 2 ? 1 : 0].columns.filter(
                (c) => files[i === 2 ? 0 : 1].columns.includes(c) === (i === 0),
              );
              return (
                <p key={title}>
                  <b>{title}</b> {names.join(", ") || "—"}
                </p>
              );
            })}
          </div>
        )}
        <p>
          Use sample data only. Checking files sends both CSVs to the server.
        </p>
        {!schema && (
          <button className="dd-primary" disabled={!ready || busy}>
            {busy ? "Checking files…" : "Upload & check files →"}
          </button>
        )}
        {error && <p role="alert">{error}</p>}
      </form>
      {schema && (
        <ComparisonWorkspace
          oldFile={files[0].file}
          newFile={files[1].file}
          oldColumns={schema.old.columns}
          newColumns={schema.new.columns}
          schemasReady
        />
      )}
    </main>
  );
}
