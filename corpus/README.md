# TD corpus

`run.py` applies the gateway translator (`gateway/translator.py`) to the TDs in [w3c/wot-testing](https://github.com/w3c/wot-testing) at commit `ceeed446f1775658d486db149b1129286a50c97a`. The rules are in `protocol.md`, section 13. The mapping is in `gateway/mapping.md`.

## Versions

- Python 3, standard library only
- Node.js 22
- [`@thing-description-playground/core`](https://www.npmjs.com/package/@thing-description-playground/core) 1.4.0, the validator of the [Eclipse Thingweb Playground](https://github.com/eclipse-thingweb/playground)

## Run

```sh
git clone https://github.com/w3c/wot-testing.git
git -C wot-testing checkout ceeed446f1775658d486db149b1129286a50c97a
cd corpus
npm ci
python3 run.py ../wot-testing
```

`run.py` stops if the checkout is not at the commit.

## Steps

1. Read each `.json` and `.jsonld` file. A file can hold one TD or a list of TDs.
2. Keep a TD if its `@context` has the TD 1.0 or TD 1.1 context and it has one or more properties, actions or events. Remove Thing Models (`@type` `tm:ThingModel`).
3. Remove TDs from the `sdf-wot-converter` folder.
4. Remove duplicates: the same `title` and the same property, action and event names. The first path in sorted order stays.
5. Remove TDs that the validator rejects. The validator rejects a TD if the JSON check or the JSON Schema check fails. The JSON-LD, defaults and TM checks are off.
6. Translate each TD and record the result of each affordance.
7. Take a random sample of 30 TDs with the seed 20261124 for the manual check.

## Results

- `results/summary.md`: counts for each exclusion cause and for each affordance group
- `results/tds.csv`: each candidate TD and its status
- `results/affordances.csv`: each affordance of the included TDs, with its group, result, missing aspects and MQTT form
- `results/sample.csv`: the affordances of the 30 sample TDs. The `manual` and `note` columns are empty. The check uses `results/rater.csv`.
- `results/rater.csv`: the result of the blind rater for each sample affordance, with the rule that decided it
- `results/check.md`: the agreement of the translator and the rater, from `check.py`
- `results/sensitivity.md`: the H3 values with the other reading of each case in `gateway/mapping.md`, section 9, from `sensitivity.py`

## Check

A second rater classified the 264 affordances of the sample (2026-11-25). The rater was an LLM agent (Claude Opus 5.5) with no access to the translator, its results or the measurements. It got only `gateway/mapping.md`, the 30 TD files and the sample with no `group` and no `translator` column. It classified each affordance by hand from the TD and the mapping table, and gave the rule that decided the result. It marked a case "AMBIGUOUS" if the table did not settle it.

```sh
python3 check.py
```

Result: the rater and the translator agree on 263 of 264 affordances (Cohen's kappa 0.991). See `results/check.md`.

We did not change the translator after the check.

## Sensitivity

The check found five cases that the mapping table does not settle (`gateway/mapping.md`, section 9). `sensitivity.py` translates the included TDs again with the other reading of each case, one at a time and then all five. It stops if the base run is not equal to `results/affordances.csv`.

```sh
python3 sensitivity.py ../wot-testing
```
