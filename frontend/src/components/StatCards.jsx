export default function StatCards({ sessions }) {
  const attacks = sessions.filter((s) => s.true_label !== "normal");
  const normals = sessions.filter((s) => s.true_label === "normal");
  const pct = (part, whole) =>
    whole === 0 ? "–" : `${Math.round((100 * part) / whole)}%`;

  const cards = [
    { label: "Sessions (last 200)", value: sessions.length },
    { label: "Alerts raised", value: sessions.filter((s) => s.alert).length },
    { label: "Attacks detected", value: pct(attacks.filter((s) => s.alert).length, attacks.length) },
    { label: "False alarms", value: pct(normals.filter((s) => s.alert).length, normals.length) },
  ];

  return (
    <div className="cards">
      {cards.map((c) => (
        <div className="card" key={c.label}>
          <div className="card-value">{c.value}</div>
          <div className="card-label">{c.label}</div>
        </div>
      ))}
    </div>
  );
}