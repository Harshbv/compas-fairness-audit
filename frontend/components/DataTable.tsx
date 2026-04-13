export default function DataTable({ columns, rows }: { columns: string[]; rows: any[] }) {
  return (
    <div
      style={{
        overflowX: "auto",
        border: "1px solid #1e293b",
        borderRadius: 14,
        backgroundColor: "#020617",
      }}
    >
      <table style={{ width: "100%", borderCollapse: "collapse", color: "#e5e7eb" }}>
        <thead>
          <tr>
            {columns.map(c => (
              <th
                key={c}
                style={{
                  textAlign: "left",
                  padding: 10,
                  borderBottom: "1px solid #1f2937",
                  fontSize: 12,
                  textTransform: "uppercase",
                  letterSpacing: 0.04,
                  color: "#bae6fd",
                  backgroundColor: "#020617",
                  position: "sticky",
                  top: 0,
                  zIndex: 5,
                }}
              >
                {c}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr
              key={i}
              style={{
                backgroundColor: i % 2 === 0 ? "#020617" : "#020617",
              }}
            >
              {columns.map(c => (
                <td
                  key={c}
                  style={{
                    padding: 10,
                    borderBottom: "1px solid #111827",
                    fontSize: 13,
                    color: "#e5e7eb",
                    whiteSpace: "nowrap",
                  }}
                >
                  {String(r[c] ?? "")}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
