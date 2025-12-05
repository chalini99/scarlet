import React from "react";

export default function AlertsCard({alerts=[]}) {
  if (!alerts || alerts.length === 0) return null;
  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-2">Alerts</h3>
      <ul className="list-disc pl-5">
        {alerts.map((a, i) => <li key={i} className="text-amber-800">{a}</li>)}
      </ul>
    </div>
  );
}
