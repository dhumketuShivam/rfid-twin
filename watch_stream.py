import asyncio
import json

import websockets


async def main():
    url = "ws://127.0.0.1:8000/ws/stream?interval=0.5"
    async with websockets.connect(url) as ws:
        while True:
            msg = json.loads(await ws.recv())
            d = msg["detection"]
            flag = "ALERT" if msg["alert"] else "ok   "
            print(f"#{msg['id']:<4} {flag} true={msg['true_label']:9s} "
                  f"predicted={d['predicted_label']:9s} conf={d['confidence']:.2f}")


try:
    asyncio.run(main())
except KeyboardInterrupt:
    print("\nStopped.")