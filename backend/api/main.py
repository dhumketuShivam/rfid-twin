import asyncio
from contextlib import asynccontextmanager
from typing import Literal

import numpy as np
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

from backend.api.db import init_db, insert_session, list_sessions, stats_by_label
from backend.api.detection import Detector
from backend.simulation.scenarios import FEATURES, make_session

# How often each scenario appears in the live stream.
SCENARIO_WEIGHTS = {"normal": 0.85, "relay": 0.05, "replay": 0.05, "skimming": 0.05}


class SimulateRequest(BaseModel):
    scenario: Literal["normal", "relay", "replay", "skimming"] = "normal"


def create_app(db_path="data/rfid_twin.db", n_per_class=500):
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        init_db(db_path)
        app.state.detector = Detector(n_per_class=n_per_class)
        app.state.rng = np.random.default_rng()
        yield

    app = FastAPI(title="RFID-Twin API", lifespan=lifespan)

    # Lets the React dev server (a different origin) call the REST endpoints.
    app.add_middleware(
        CORSMiddleware,
                allow_origins=[
            "http://localhost:5173", "http://127.0.0.1:5173",
            "http://localhost:8080", "http://127.0.0.1:8080",
        ],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    def process(scenario):
        """Simulate one session, analyse it, store it, return the result."""
        row = make_session(scenario, app.state.rng)
        features = {name: row[name] for name in FEATURES}
        detection = app.state.detector.analyze(features)
        session_id = insert_session(db_path, features, detection, scenario)
        return {
            "id": session_id,
            "true_label": scenario,
            "features": features,
            "detection": detection,
            # Alert if EITHER model flags the session.
            "alert": detection["is_anomaly"] or detection["predicted_label"] != "normal",
        }

    @app.get("/", include_in_schema=False)
    async def root():
        return RedirectResponse("/docs")

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    @app.post("/simulate")
    async def simulate(request: SimulateRequest):
        return process(request.scenario)

    @app.get("/sessions")
    async def sessions(limit: int = 20):
        return list_sessions(db_path, limit=max(1, min(limit, 200)))

    @app.get("/stats")
    async def stats():
        return stats_by_label(db_path)

    @app.websocket("/ws/stream")
    async def stream(websocket: WebSocket, interval: float = 1.0, count: int = 0):
        await websocket.accept()
        interval = max(0.05, min(interval, 5.0))
        names = list(SCENARIO_WEIGHTS)
        weights = list(SCENARIO_WEIGHTS.values())
        sent = 0
        try:
            while count == 0 or sent < count:
                scenario = str(app.state.rng.choice(names, p=weights))
                await websocket.send_json(process(scenario))
                sent += 1
                await asyncio.sleep(interval)
            await websocket.close()
        except (WebSocketDisconnect, RuntimeError):
            pass  # the client went away

    return app


app = create_app()