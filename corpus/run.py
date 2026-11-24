#!/usr/bin/env python3
import argparse
import csv
import json
import os
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "gateway"))
from translator import translate

COMMIT = "ceeed446f1775658d486db149b1129286a50c97a"
SEED = 20261124
SAMPLE = 30
KINDS = ("properties", "actions", "events")
H3_GROUPS = [
    ("simple-type properties", {"simple"}),
    ("actions with input", {"action-input"}),
    ("events", {"event"}),
    ("object / array properties", {"object-flat", "object", "array"}),
    ("  of which flat objects", {"object-flat"}),
    ("other properties", {"other"}),
    ("actions with no input", {"action-no-input"}),
]


def as_list(value):
    return value if isinstance(value, list) else [value]


def is_td_context(td):
    for v in as_list(td.get("@context")):
        if isinstance(v, str) and ("w3.org/2019/wot/td" in v or "w3.org/2022/wot/td" in v):
            return True
    return False


def has_affordance(td):
    return any(isinstance(td.get(k), dict) and td.get(k) for k in KINDS)


def candidates(root, counts):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d != ".git")
        for name in sorted(filenames):
            if not name.endswith((".json", ".jsonld")):
                continue
            path = Path(dirpath, name)
            rel = path.relative_to(root).as_posix()
            try:
                data = json.loads(path.read_text(encoding="utf-8-sig"))
            except (ValueError, UnicodeDecodeError):
                continue
            items = data if isinstance(data, list) else [data]
            for i, td in enumerate(items):
                if not isinstance(td, dict) or not is_td_context(td):
                    continue
                if "tm:ThingModel" in as_list(td.get("@type")):
                    counts["Thing Model"] += 1
                    continue
                if not has_affordance(td):
                    counts["no affordance"] += 1
                    continue
                key = rel if len(items) == 1 else "%s#%d" % (rel, i)
                if "sdf-wot-converter" in rel:
                    counts["sdf-wot-converter"] += 1
                    continue
                yield key, td


def dedup_key(td):
    names = tuple(tuple(sorted((td.get(k) or {}).keys())) for k in KINDS)
    return json.dumps([td.get("title"), names], ensure_ascii=False, sort_keys=True)


def validate(tds):
    lines = "".join(json.dumps({"key": k, "td": td}, ensure_ascii=False) + "\n" for k, td in tds)
    out = subprocess.run(["node", str(HERE / "validate.js")], input=lines, capture_output=True,
                         text=True, check=True).stdout
    return {r["key"]: r for r in map(json.loads, out.splitlines())}


def pct(part, whole):
    return "%.1f" % (100 * part / whole) if whole else "-"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("wot_testing")
    ap.add_argument("--out", default=str(HERE / "results"))
    args = ap.parse_args()
    root = Path(args.wot_testing)
    head = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    if head != COMMIT:
        sys.exit("wot-testing is at %s, expected %s" % (head or "unknown", COMMIT))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    excluded = Counter()
    found = list(candidates(root, excluded))
    seen = {}
    unique = []
    tds_rows = []
    for key, td in found:
        dk = dedup_key(td)
        if dk in seen:
            excluded["duplicate"] += 1
            tds_rows.append([key, td.get("title", ""), "excluded: duplicate of " + seen[dk], ""])
            continue
        seen[dk] = key
        unique.append((key, td))

    checks = validate(unique)
    included = []
    for key, td in unique:
        check = checks[key]
        if not check["valid"]:
            excluded["validator"] += 1
            tds_rows.append([key, td.get("title", ""), "excluded: validator", "; ".join(check["failed"])])
            continue
        included.append((key, td))
        tds_rows.append([key, td.get("title", ""), "included", ""])

    aff_rows = []
    for key, td in included:
        _, report = translate(td)
        for r in report:
            aff_rows.append([key, r["affordance"], r["group"], r["description"], " ".join(r["missing"]),
                             "yes" if r["protocol"] else "no"])

    with open(out / "tds.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["td", "title", "status", "validator"])
        w.writerows(sorted(tds_rows))
    with open(out / "affordances.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["td", "affordance", "group", "description", "missing", "protocol"])
        w.writerows(aff_rows)

    rng = random.Random(SEED)
    sample = sorted(rng.sample([k for k, _ in included], min(SAMPLE, len(included))))
    sample_rows = [r for r in aff_rows if r[0] in sample]
    with open(out / "sample.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["td", "affordance", "group", "translator", "manual", "note"])
        for r in sample_rows:
            w.writerow([r[0], r[1], r[2], r[3], "", ""])

    lines = [
        "# TD corpus results",
        "",
        "wot-testing commit `%s`. Sample seed %d." % (COMMIT, SEED),
        "",
        "## TDs",
        "",
        "| Count | TDs |",
        "|---|---|",
        "| Candidates with a TD context and at least one affordance | %d |" % (len(found) + excluded["sdf-wot-converter"]),
        "| Excluded: sdf-wot-converter | %d |" % excluded["sdf-wot-converter"],
        "| Excluded: duplicate | %d |" % excluded["duplicate"],
        "| Excluded: validator | %d |" % excluded["validator"],
        "| Included | %d |" % len(included),
        "",
        "Not counted as candidates: %d Thing Models, %d TDs with no affordance." % (
            excluded["Thing Model"], excluded["no affordance"]),
        "",
        "## Affordances, description level",
        "",
        "| Group | Total | No loss | Partial | Lost | No loss % | MQTT form |",
        "|---|---|---|---|---|---|---|",
    ]
    for label, groups in H3_GROUPS:
        rows = [r for r in aff_rows if r[2] in groups]
        c = Counter(r[3] for r in rows)
        mqtt = sum(1 for r in rows if r[5] == "yes")
        lines.append("| %s | %d | %d | %d | %d | %s | %d |" % (
            label, len(rows), c["no loss"], c["partial"], c["lost"], pct(c["no loss"], len(rows)), mqtt))
    lossy = [r for r in aff_rows if r[2] in {"action-input", "event", "object-flat", "object", "array"}]
    c = Counter(r[3] for r in lossy)
    lines.append("| H3 second group: actions with input, events, object / array | %d | %d | %d | %d | %s | %d |" % (
        len(lossy), c["no loss"], c["partial"], c["lost"], pct(c["no loss"], len(lossy)),
        sum(1 for r in lossy if r[5] == "yes")))
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
