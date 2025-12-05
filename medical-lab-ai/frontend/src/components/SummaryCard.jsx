import React from "react";

export default function SummaryCard({ patientSummary, doctorSummary }) {
  return (
    <div className="card space-y-3">
      <h3 className="text-lg font-semibold">Summaries</h3>
      <div>
        <h4 className="font-medium">Patient summary</h4>
        <div className="prose" dangerouslySetInnerHTML={{__html: patientSummary?.replace(/\n/g, "<br/>")}} />
      </div>
      <div>
        <h4 className="font-medium mt-2">Doctor summary</h4>
        <div className="prose" dangerouslySetInnerHTML={{__html: doctorSummary?.replace(/\n/g, "<br/>")}} />
      </div>
    </div>
  );
}
