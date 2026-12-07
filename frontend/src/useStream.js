import { useEffect, useState } from "react";

export const API = "http://127.0.0.1:8000";
const WS_URL = "ws://127.0.0.1:8000/ws/stream?interval=1";
const MAX_SESSIONS = 200;

// Rows from GET /sessions are flat; reshape them like the WebSocket messages.
function fromDb(row) {
  return {
    id: row.id,
    true_label: row.true_label,
    alert: row.is_anomaly === 1 || row.predicted_label !== "normal",
    detection: {
      predicted_label: row.predicted_label,
      confidence: row.confidence,
      is_anomaly: row.is_anomaly === 1,
      anomaly_score: row.anomaly_score,
    },
  };
}

// Merge sessions by id, newest first, capped at MAX_SESSIONS.
function merge(current, incoming) {
  const byId = new Map();
  [...current, ...incoming].forEach((s) => byId.set(s.id, s));
  return [...byId.values()].sort((a, b) => b.id - a.id).slice(0, MAX_SESSIONS);
}

export function useStream() {
  const [sessions, setSessions] = useState([]);
  const [status, setStatus] = useState("connecting");

  const addSession = (session) => setSessions((cur) => merge(cur, [session]));

  useEffect(() => {
    let socket;
    let retryTimer;
    let closedByUs = false;

    fetch(`${API}/sessions?limit=50`)
      .then((response) => response.json())
      .then((rows) => setSessions((cur) => merge(cur, rows.map(fromDb))))
      .catch(() => {});

    function connect() {
      setStatus("connecting");
      socket = new WebSocket(WS_URL);
      socket.onopen = () => setStatus("live");
      socket.onmessage = (event) => addSession(JSON.parse(event.data));
      socket.onclose = () => {
        if (closedByUs) return;
        setStatus("disconnected");
        retryTimer = setTimeout(connect, 2000);
      };
    }

    connect();
    return () => {
      closedByUs = true;
      clearTimeout(retryTimer);
      if (socket) socket.close();
    };
  }, []);

  return { sessions, status, addSession };
}