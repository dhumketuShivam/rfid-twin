export default function LiveFeed({ sessions }) {
  return (
    <table>
      <thead>
        <tr>
          <th>#</th>
          <th>True scenario</th>
          <th>Predicted</th>
          <th>Confidence</th>
          <th>Anomaly score</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        {sessions.slice(0, 15).map((s) => {
          const isAttack = s.true_label !== "normal";
          const state = s.alert ? "alert" : isAttack ? "missed" : "ok";
          const label = { alert: "ALERT", missed: "MISSED", ok: "ok" }[state];
          return (
            <tr key={s.id} className={state}>
              <td>{s.id}</td>
              <td>{s.true_label}</td>
              <td>{s.detection.predicted_label}</td>
              <td>{Math.round(s.detection.confidence * 100)}%</td>
              <td>{s.detection.anomaly_score.toFixed(2)}</td>
              <td><span className={`badge ${state}`}>{label}</span></td>
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}