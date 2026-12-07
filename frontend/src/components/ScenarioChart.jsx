import {
  Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";

const SCENARIOS = ["normal", "relay", "replay", "skimming"];

export default function ScenarioChart({ sessions }) {
  const data = SCENARIOS.map((name) => {
    const group = sessions.filter((s) => s.true_label === name);
    const alerted = group.filter((s) => s.alert).length;
    return {
      name,
      alertRate: group.length ? Math.round((100 * alerted) / group.length) : 0,
    };
  });

  return (
    <div className="chart-box">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
          <XAxis dataKey="name" stroke="#94a3b8" />
          <YAxis domain={[0, 100]} unit="%" stroke="#94a3b8" />
          <Tooltip />
          <Bar dataKey="alertRate" name="Alert rate (%)" fill="#38bdf8" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}