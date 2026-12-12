import Papa from "papaparse";

export async function readCsvColumns(file) {
  if (!/\.csv$/i.test(file.name) || !file.size || file.size > 20 * 1024 * 1024)
    throw Error("Choose a non-empty CSV up to 20 MiB.");
  const text = new TextDecoder("utf-8", { fatal: true }).decode(
    await file.arrayBuffer(),
  );
  const { data, errors } = Papa.parse(text.replace(/^[\r\n]+/, ""), {
    preview: 1,
    delimiter: ",",
  });
  const columns = data[0]?.map((value) => value.trim()) || [];
  if (
    errors.length ||
    columns.length < 2 ||
    columns.length > 200 ||
    columns.some((c) => !c)
  )
    throw Error("Use 2–200 named columns with a valid CSV header.");
  if (new Set(columns.map((c) => c.toLowerCase())).size !== columns.length)
    throw Error("Column names must be unique.");
  return columns;
}
