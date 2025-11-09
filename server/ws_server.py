import asyncio
import json
import logging
import argparse
from datetime import datetime
import threading
import time
from pynput import keyboard
from pynput.keyboard import Key, Controller
import math

import websockets

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

CONNECTED = set()  # track current connections (max 1)


class GameController:
    def __init__(self):
        self.keyboard = Controller()
        self.active_keys = set()
        self.left_keys = {'1': 1.0, '2': 0.8, '3': 0.6, '4': 0.4}  # Keys and their duty cycles
        self.right_keys = {'9': 1.0, '8': 0.8, '7': 0.6, '6': 0.4}  # Keys and their duty cycles
        self.left_pressed = False
        self.right_pressed = False
        # accelerate/brake mapping to keys 'w' and 's'
        self.accelerate_pressed = False
        self.brake_pressed = False
        self.space_pressed = False
        self.running = True
        # Start the duty cycle threads
        self.left_thread = threading.Thread(target=self._left_duty_cycle)
        self.right_thread = threading.Thread(target=self._right_duty_cycle)
        self.accel_thread = threading.Thread(target=self._accel_brake_loop)
        self.left_thread.daemon = True
        self.right_thread.daemon = True
        self.accel_thread.daemon = True
        self.left_thread.start()
        self.right_thread.start()
        self.accel_thread.start()
        self.duty_cycle = 0.0
        self.cycle_step = 0.2

    def _left_duty_cycle(self):
        while self.running:
            if self.left_pressed and self.duty_cycle!=0:
                self.keyboard.press(Key.left)
                time.sleep(self.cycle_step * self.duty_cycle)
                self.keyboard.release(Key.left)
                time.sleep(self.cycle_step * (1 - self.duty_cycle))
            else:
                self.keyboard.release(Key.left)
                time.sleep(0.1)
        self.keyboard.release(Key.left)

    def _right_duty_cycle(self):
        while self.running:
            if self.right_pressed and self.duty_cycle!=0:
                self.keyboard.press(Key.right)
                time.sleep(self.cycle_step * self.duty_cycle)
                self.keyboard.release(Key.right)
                time.sleep(self.cycle_step * (1 - self.duty_cycle))
            else:
                self.keyboard.release(Key.right)
                time.sleep(0.1)
        self.keyboard.release(Key.right)

    def _accel_brake_loop(self):
        """Hold/release 'w' for accelerate and 's' for brake based on flags.
        Simple loop that presses when flag is true and releases when false.
        """
        try:
            while self.running:
                # Accelerate -> hold 'w'
                if self.accelerate_pressed:
                    try:
                        self.keyboard.press('w')
                    except Exception:
                        pass
                else:
                    try:
                        self.keyboard.release('w')
                    except Exception:
                        pass

                # Brake -> hold 's'
                if self.brake_pressed:
                    try:
                        self.keyboard.press('s')
                    except Exception:
                        pass
                else:
                    try:
                        self.keyboard.release('s')
                    except Exception:
                        pass

                # Spacebar -> hold space when requested
                if self.space_pressed:
                    try:
                        self.keyboard.press(Key.space)
                    except Exception:
                        pass
                else:
                    try:
                        self.keyboard.release(Key.space)
                    except Exception:
                        pass

                time.sleep(0.05)
        finally:
            try:
                self.keyboard.release('w')
            except Exception:
                pass
            try:
                self.keyboard.release('s')
            except Exception:
                pass
            try:
                self.keyboard.release(Key.space)
            except Exception:
                pass

async def handle(ws):
    peer = ws.remote_address
    if len(CONNECTED) >= 1:
        logging.info("Refusing connection from %s — server full", peer)
        try:
            await ws.send(json.dumps({"error": "server full", "max_connections": 1}))
        except Exception:
            pass
        await ws.close(code=1013, reason="Server full")
        return

    logging.info("Accepted connection from %s", peer)
    controller = GameController()
    CONNECTED.add(ws)
    try:
        async for msg in ws:
            # Expect JSON messages (client sends rotations)
            try:
                data = json.loads(msg)
            except json.JSONDecodeError:
                logging.warning("Received non-JSON message from %s: %s", peer, msg)
                continue

            if isinstance(data, dict) and data.get("type") == "rotations":
                ts = data.get("timestamp") or datetime.utcnow().timestamp() * 1000
                alpha = data.get("alpha")
                beta = data.get("beta")
                gamma = data.get("gamma")
                controller.left_pressed = beta < 0
                controller.right_pressed = beta > 0
                controller.duty_cycle = math.pow(min(max(abs(beta) / 80.0, 0.0), 1.0), 0.8)
                # accept optional accelerate/brake booleans
                controller.accelerate_pressed = bool(data.get('accelerate'))
                controller.brake_pressed = bool(data.get('brake'))
                controller.space_pressed = bool(data.get('space'))
                # logging.info("rotations from %s beta=%s duty_cycle=%.2f left=%s right=%s",
                #              peer, beta, controller.duty_cycle, controller.left_pressed, controller.right_pressed)
            else:
                logging.info("Unhandled message from %s: %s", peer, data)
    except websockets.ConnectionClosed:
        logging.info("Connection closed: %s", peer)
    except Exception as e:
        logging.exception("Error handling connection %s: %s", peer, e)
    finally:
        CONNECTED.discard(ws)
        controller.left_pressed = False
        controller.right_pressed = False
        controller.running = False
        try:
            await ws.close()
        except Exception:
            pass
        logging.info("Cleaned up connection %s", peer)

def parse_args():
    p = argparse.ArgumentParser(description="Simple WebSocket rotation logger (max 1 connection)")
    p.add_argument("--host", default="0.0.0.0", help="Host to bind (default: 0.0.0.0)")
    p.add_argument("--port", type=int, default=8765, help="Port to bind (default: 8765)")
    return p.parse_args()

def main():
    args = parse_args()
    async def _run():
        logging.info("Starting WebSocket server on %s:%d (max 1 connection)", args.host, args.port)
        async with websockets.serve(handle, args.host, args.port, max_size=2**20):
            # run forever until cancelled (Ctrl+C)
            await asyncio.Future()

    try:
        asyncio.run(_run())
    except KeyboardInterrupt:
        logging.info("Shutting down server")

if __name__ == "__main__":
    main()