import "./App.css";
import { API, useStream } from "./useStream";
import StatCards from "./components/StatCards";
import LiveFeed from "./components/LiveFeed";
import ScenarioChart from "./components/ScenarioChart";

const ATTACKS = ["relay", "replay", "skimming"];

export default function App() {
  const { sessions, status, addSession } = useStream();

  async function inject(scenario) {
    try {
      const response = await fetch(`${API}/simulate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ scenario }),
      });
      addSession(await response.json());
    } catch {
      // backend unreachable: the status badge already says so
    }
  }

  return (
    <div className="app">
      <header>
        <div>
          <h1>RFID-Twin</h1>
          <p className="subtitle">Live attack detection on simulated NFC traffic</p>
        </div>
        <span className={`status ${status}`}>{status}</span>
      </header>

      <StatCards sessions={sessions} />

      <section className="panel">
        <h2>Inject an attack</h2>
        <div className="controls">
          {ATTACKS.map((name) => (
            <button key={name} onClick={() => inject(name)}>{name}</button>
          ))}
        </div>
      </section>

      <section className="panel">
        <h2>Alert rate per scenario</h2>
        <ScenarioChart sessions={sessions} />
      </section>

      <section className="panel">
        <h2>Live feed</h2>
        <LiveFeed sessions={sessions} />
      </section>
    </div>
  );
}