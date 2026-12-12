import assert from "node:assert/strict";
import { escapeCsvCell, comparisonToCsv } from "../src/utils/exportCsv.js";

assert.equal(escapeCsvCell("=2+2"), `"'=2+2"`);
assert.equal(escapeCsvCell('A,"B"'), `"A,""B"""`);
assert.equal(escapeCsvCell("  +SUM(1,2)"), `"'  +SUM(1,2)"`);
assert.equal(escapeCsvCell("-700"), `"-700"`);

const grouped = comparisonToCsv({
  operation: "grouped_sum",
  rows: [{ category: "=2+2", old: "0", new: "1000", difference: "1000", percent_change: null }],
});
assert.ok(grouped.includes(`"'=2+2"`));
assert.ok(grouped.includes('"N/A"'));

const record = comparisonToCsv({
  operation: "record_diff",
  records: { added_ids: ["001"], removed_ids: [], unchanged_ids: [], modified_records: [] },
});
assert.ok(record.includes('"001","Added"'));
console.log("PASS: CSV export safety tests");
