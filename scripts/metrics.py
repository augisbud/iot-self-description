#!/usr/bin/env python3
import csv
import sys
from pathlib import Path

PARENT = {
    "Raspberry Pi": None,
    "OS (shell)": "Raspberry Pi",
    "Docker": "OS (shell)",
    "Mosquitto": "Docker",
    "Zigbee2MQTT": "Docker",
    "gateway": "Docker",
    "Home Assistant": "Docker",
    "openHAB": "Docker",
    "Node-RED": "Docker",
    "Laptop": None,
    "IDE (PlatformIO)": "Laptop",
    "firmware: sensor": "IDE (PlatformIO)",
    "firmware: relay": "IDE (PlatformIO)",
}

SCORE = {
    "internal": 0,
    "freeChoice": 1,
    "documentationDirect": 2,
    "documentationAdapted": 3,
    "bestPractice": 4,
    "environmentFixed": 5,
    "environmentConstrainedChoice": 6,
}

COLUMNS = [
    "run",
    "NumActions",
    "NumActionsWithCorrections",
    "ContextSwitchSum",
    "ParamCount",
    "ParamUseCount",
    "ParamSourceScore",
    "ParamCrossContext",
    "ParamAdaptCount",
    "Elements",
]


def path_to_root(container):
    if container not in PARENT:
        raise SystemExit(f"unknown container: {container}")
    path = [container]
    while PARENT[path[-1]] is not None:
        path.append(PARENT[path[-1]])
    path.append("(root)")
    return path


def distance(source, target):
    if source == target:
        return 0
    target_path = set(path_to_root(target))
    for edges, node in enumerate(path_to_root(source)):
        if node in target_path:
            return edges
    raise SystemExit(f"no common ancestor: {source}, {target}")


def read(path):
    if not path.exists():
        return []
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def is_correction(text):
    return "correction:" in text


def metrics(run):
    actions = read(run / "actions.csv")
    kept = [a for a in actions if not is_correction(a["action"])]
    container = {a["step"]: a["container"] for a in kept}
    params = [
        p
        for p in read(run / "parameters.csv")
        if p["step"] in container and not is_correction(p["name"])
    ]
    internal = [p for p in params if p["source"] == "internal"]
    elements = [
        e
        for a in kept
        for e in a["elements"].split(";")
        if e.strip() and not is_correction(e)
    ]
    return {
        "run": run.name,
        "NumActions": len(kept),
        "NumActionsWithCorrections": len(actions),
        "ContextSwitchSum": sum(
            distance(a["container"], b["container"]) for a, b in zip(kept, kept[1:])
        ),
        "ParamCount": len({(p["name"], p["value"]) for p in params}),
        "ParamUseCount": len(params),
        "ParamSourceScore": sum(SCORE[p["source"]] for p in params),
        "ParamCrossContext": sum(
            distance(p["produced_in"], container[p["step"]]) for p in internal
        ),
        "ParamAdaptCount": sum(int(p["adapted"] or 0) for p in internal),
        "Elements": len(elements),
    }


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / "measurements"
    runs = sorted(d for d in root.iterdir() if d.is_dir() and d.name != "pair-Z")
    writer = csv.DictWriter(sys.stdout, fieldnames=COLUMNS)
    writer.writeheader()
    for run in runs:
        writer.writerow(metrics(run))


if __name__ == "__main__":
    main()
