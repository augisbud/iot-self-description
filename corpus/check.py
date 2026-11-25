import csv
import collections
import sys
from pathlib import Path

res = Path(__file__).parent / "results"
tr = list(csv.DictReader(open(res / "sample.csv", encoding="utf-8")))
ra = list(csv.DictReader(open(res / "rater.csv", encoding="utf-8")))
if len(tr) != len(ra):
    sys.exit("row counts differ")
n = len(tr)
agree = 0
conf = collections.Counter()
groups = collections.defaultdict(lambda: [0, 0])
dis = []
for t, r in zip(tr, ra):
    if (t["td"], t["affordance"]) != (r["td"], r["affordance"]):
        sys.exit("row order differs")
    a, b = t["translator"], r["result"]
    conf[(a, b)] += 1
    groups[t["group"]][1] += 1
    if a == b:
        agree += 1
        groups[t["group"]][0] += 1
    else:
        dis.append((t["td"], t["affordance"], t["group"], a, b, r["reason"]))
ta = collections.Counter(t["translator"] for t in tr)
rb = collections.Counter(r["result"] for r in ra)
po = agree / n
pe = sum(ta[c] * rb[c] for c in set(ta) | set(rb)) / n / n
kappa = (po - pe) / (1 - pe)
cats = ["no loss", "partial", "lost"]
lines = [
    "# Sample check",
    "",
    "Translator against the blind rater, %d affordances in 30 TDs." % n,
    "",
    "| Agreement | Cohen's kappa |",
    "|---|---|",
    "| %d/%d (%.1f %%) | %.3f |" % (agree, n, 100 * po, kappa),
    "",
    "## Confusion (rows: translator, columns: rater)",
    "",
    "| | " + " | ".join(cats) + " |",
    "|---|---|---|---|",
]
for a in cats:
    lines.append("| %s | " % a + " | ".join(str(conf[(a, b)]) for b in cats) + " |")
lines += ["", "## Agreement for each group", "", "| Group | Agree |", "|---|---|"]
for g, v in sorted(groups.items()):
    lines.append("| %s | %d/%d |" % (g, v[0], v[1]))
lines += ["", "## Disagreements", "", "| TD | Affordance | Group | Translator | Rater | Rater reason |", "|---|---|---|---|---|---|"]
for d in dis:
    lines.append("| `%s` | `%s` | %s | %s | %s | %s |" % d)
(res / "check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines))
