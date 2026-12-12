import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export default function ResultChart({ result }) {
  if (result.operation !== "grouped_sum") return null;
  const rows = result.rows || [];
  if (rows.length > 100)
    return (
      <p>
        More than 100 categories. Use the complete table or download the CSV.
      </p>
    );
  const safe = rows.every((row) =>
    [row.old, row.new].every(
      (value) =>
        Number.isFinite(Number(value)) &&
        Math.abs(Number(value)) <= Number.MAX_SAFE_INTEGER,
    ),
  );
  if (!safe) {
    return (
      <p>
        Chart hidden for amounts outside JavaScript's safe numeric range. Exact
        text totals remain visible.
      </p>
    );
  }
  const data = rows.map((row) => ({
    category: row.category,
    Old: Number(row.old),
    New: Number(row.new),
  }));
  return (
    <section aria-label="Category totals chart" className="dd-chart">
      <h3>Old vs new totals</h3>
      <div style={{ width: "100%", height: 280 }}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={data}
            margin={{ top: 10, right: 8, left: 4, bottom: 26 }}
          >
            <CartesianGrid strokeDasharray="2 4" stroke="#ddd8d0" />
            <XAxis
              dataKey="category"
              tick={{ fontSize: 11 }}
              angle={-15}
              textAnchor="end"
              height={58}
            />
            <YAxis tick={{ fontSize: 11 }} />
            <Tooltip />
            <Legend />
            <Bar
              isAnimationActive={false}
              dataKey="Old"
              fill="#346e68"
              radius={[3, 3, 0, 0]}
            />
            <Bar
              isAnimationActive={false}
              dataKey="New"
              fill="#b36b3b"
              radius={[3, 3, 0, 0]}
            />
          </BarChart>
        </ResponsiveContainer>
      </div>
      <p className="dd-small">
        The table preserves exact decimal strings; chart values are for
        visualization.
      </p>
    </section>
  );
}
