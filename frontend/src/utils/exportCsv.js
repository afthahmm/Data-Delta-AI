// Guard spreadsheet formula injection; a CSV quoting character alone is not sufficient.
export function escapeCsvCell(value) {
  const raw = String(value ?? "");
  const safeNumericLiteral = /^-?(?:\d+(?:\.\d*)?|\.\d+)$/.test(raw.trim());
  const guarded =
    /^\s*[=+\-@]/.test(raw) && !safeNumericLiteral ? `'${raw}` : raw;
  return `"${guarded.replaceAll('"', '""')}"`;
}

export function comparisonToCsv(result) {
  let rows;
  if (result.operation === "grouped_sum") {
    rows = [
      ["Category", "Old", "New", "Difference", "Percent change"],
      ...(result.rows || []).map((item) => [
        item.category,
        item.old,
        item.new,
        item.difference,
        item.percent_change ?? "N/A",
      ]),
    ];
  } else if (result.operation === "record_diff") {
    rows = [
      ["ID", "Status", "Old field", "New field", "Old value", "New value"],
    ];
    for (const id of result.records?.added_ids || [])
      rows.push([id, "Added", "", "", "", ""]);
    for (const id of result.records?.removed_ids || [])
      rows.push([id, "Removed", "", "", "", ""]);
    for (const id of result.records?.unchanged_ids || [])
      rows.push([id, "Unchanged", "", "", "", ""]);
    for (const entry of result.records?.modified_records || []) {
      for (const change of entry.changes) {
        rows.push([
          entry.id,
          "Modified",
          change.old_column,
          change.new_column,
          change.old,
          change.new,
        ]);
      }
    }
  } else {
    throw new Error("Unknown comparison result operation");
  }
  return (
    rows.map((row) => row.map(escapeCsvCell).join(",")).join("\r\n") + "\r\n"
  );
}

export function downloadComparisonCsv(result) {
  const text = comparisonToCsv(result);
  const blob = new Blob(["\ufeff", text], { type: "text/csv;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = `datadelta-${result.operation}-report.csv`;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  URL.revokeObjectURL(url);
}
