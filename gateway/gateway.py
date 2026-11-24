#!/usr/bin/env python3
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote, unquote

import paho.mqtt.client as mqtt

from translator import translate

DATA = Path(os.environ.get("DATA_DIR", "/data"))
MQTT_HOST = os.environ.get("MQTT_HOST", "mosquitto")
MQTT_PORT = int(os.environ.get("MQTT_PORT", "1883"))
HTTP_PORT = int(os.environ.get("HTTP_PORT", "8088"))
TD_TYPE = "application/td+json"

lock = threading.Lock()
things = {}
published = {}

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="iot-self-description-gateway")


def store_path(thing_id):
    return DATA / (quote(thing_id, safe="") + ".json")


def publish(thing_id, td):
    messages, report = translate(td) if td else ({}, [])
    for topic in published.get(thing_id, set()) - messages.keys():
        client.publish(topic, b"", qos=1, retain=True)
    for topic, cfg in messages.items():
        client.publish(topic, json.dumps(cfg, ensure_ascii=False), qos=1, retain=True)
    published[thing_id] = set(messages)
    for row in report:
        print(thing_id, json.dumps(row), flush=True)


def on_connect(c, userdata, flags, reason, properties):
    with lock:
        for thing_id, td in things.items():
            publish(thing_id, td)


class Handler(BaseHTTPRequestHandler):
    def thing_id(self):
        parts = self.path.split("?")[0].strip("/").split("/", 1)
        if parts[0] != "things":
            return None, False
        return (unquote(parts[1]) if len(parts) > 1 and parts[1] else None), True

    def send(self, code, body=None, ctype="application/json"):
        data = b"" if body is None else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Access-Control-Allow-Origin", "*")
        if body is not None:
            self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        thing_id, ok = self.thing_id()
        if not ok:
            return self.send(404)
        with lock:
            if thing_id is None:
                return self.send(200, list(things.values()), "application/ld+json")
            if thing_id not in things:
                return self.send(404)
            return self.send(200, things[thing_id], TD_TYPE)

    def do_PUT(self):
        thing_id, ok = self.thing_id()
        if not ok or thing_id is None:
            return self.send(404)
        try:
            td = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
        except ValueError:
            return self.send(400, {"title": "invalid JSON"})
        if not isinstance(td, dict):
            return self.send(400, {"title": "TD is not a JSON object"})
        td.setdefault("id", thing_id)
        with lock:
            created = thing_id not in things
            things[thing_id] = td
            store_path(thing_id).write_text(json.dumps(td, ensure_ascii=False), encoding="utf-8")
            publish(thing_id, td)
        self.send(201 if created else 204)

    def do_DELETE(self):
        thing_id, ok = self.thing_id()
        if not ok or thing_id is None:
            return self.send(404)
        with lock:
            if thing_id not in things:
                return self.send(404)
            del things[thing_id]
            store_path(thing_id).unlink(missing_ok=True)
            publish(thing_id, None)
        self.send(204)


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    for path in DATA.glob("*.json"):
        things[unquote(path.stem)] = json.loads(path.read_text(encoding="utf-8"))
    client.on_connect = on_connect
    client.connect_async(MQTT_HOST, MQTT_PORT)
    client.loop_start()
    ThreadingHTTPServer(("", HTTP_PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
