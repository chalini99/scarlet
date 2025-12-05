import React from "react";

function FlagBadge({flag}) {
  if (!flag) return null;
  if (flag === "normal") return <span className="badge-normal">Normal</span>;
  if (flag === "low") return <span className="badge-high">Low</span>;
  if (flag === "high") return <span className="badge-high">High</span>;
  if (flag === "critical") return <span className="badge-critical">Critical</span>;
  return <span className="badge-normal">{flag}</span>;
}

export default function TestsTable({tests=[]}) {
  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-3">Test Results</h3>
      <div className="overflow-x-auto">
        <table className="w-full text-left">
          <thead className="text-sm text-slate-500">
            <tr><th>Test</th><th>Value</th><th>Unit</th><th>Reference</th><th>Flag</th></tr>
          </thead>
          <tbody>
            {tests.map((t, i) => (
              <tr key={i} className="border-t">
                <td className="py-2">{t.test_name}</td>
                <td>{t.value}</td>
                <td>{t.unit || "-"}</td>
                <td>{t.reference_range ? `${t.reference_range[0]} - ${t.reference_range[1]}` : "-"}</td>
                <td><FlagBadge flag={t.flag} /></td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
