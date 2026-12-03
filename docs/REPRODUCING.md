# 复现指南 / Reproducing A-RA3

Run all commands from the repository root. The archive includes input datasets, prepared splits, selected parameters, and saved results. Commands below regenerate the corresponding files.

## Environment

Use Python 3.10+ and install dependencies:

```bash
python -m pip install -r requirements.txt
```

The publication-preparation checks on 2026-12-03 used Python 3.12, NumPy 2.5.3, SciPy 1.18.1, and Matplotlib 3.11.2. Dependency minimums are compatibility targets, not a claim that every version combination was tested. The archived runtime measurements predate these checks and are not new measurements on this environment.

## 1. Try the method

```bash
python -B -m examples.toy_recommendation
python -B -m src.run_baseline --dataset facebook --seed 42 --cohort pilot
```

The toy example uses six nodes. Chen and Tao have no mutual friends with the target but receive positive three-hop scores. It demonstrates evidence coverage, not recommendation accuracy.

The pilot evaluates 240 users across all 11 methods. Outputs are in [`results/facebook/pilot/seed_42/`](../results/facebook/pilot/seed_42/).

## 2. Prepare validation data and select parameters

```bash
python -B -m src.prepare_data --dataset facebook --seed 42
python -B -m src.prepare_data --dataset lastfm --seed 42
python -B -m src.prepare_data --dataset grqc --seed 42
python -B -m src.run_validation
```

Raw archives are in `data/raw/`; if missing, preparation downloads them from SNAP. Validation uses seed 42 only. A-RA3 shares one beta across datasets; the chosen value is 3. The saved parameter selection and grid are in [`results/validation/`](../results/validation/).

## 3. Run the main and cold-start experiments

```bash
python -B -m src.run_formal --workers 4
python -B -m src.run_cold_start --workers 4
```

Adjust the worker count to the available CPU and memory.

| Protocol | Setup | Output |
| :--- | :--- | :--- |
| Random splits | Hide 20% of edges; seeds 52–61; known-degree groups 1, 2–5, 6+ | `results/formal/` and per-dataset `formal/seed_*/` |
| Controlled cold start | Same targets retain 1, 2, 3, 5, 10 friends; seeds 52–54; at most 400 targets/seed | `results/cold_start/` |

Only visible links enter scoring and clustering calculations. Hidden links are used for evaluation. Metrics include Recall@10, NDCG@10, Hit@10, MRR@10, and Recall@20. Full statistical details are in the [experiment notes](EXPERIMENTS.zh-CN.md).

To rebuild summaries from saved per-user/split results:

```bash
python -B -m src.run_formal --aggregate-only
python -B -m src.run_cold_start --aggregate-only
```

## 4. Regenerate diagnostics and figures

```bash
python -B -m src.analysis
python -B -m src.plot_results
```

`src.analysis` recomputes zero-mutual-friend hit decomposition, degree diagnostics, and runtime measurements. Runtime results depend on hardware, library versions, and system load.

The original exploratory figures can be regenerated separately:

```bash
python -B -m src.plot_pilot
python -B -m src.plot_formal
python -B -m src.draw_pipeline
```

`figures/poster_pipeline.png` describes the earlier exploratory comparison. The four-step social recommendation story is illustrated in the README and final poster.

## 5. Verify the implementation and archived results

```bash
python -B -m unittest discover -s tests -v
```

Existing tests cover data splitting and integrity, brute-force score comparisons, PPR against a closed-form reference, tie-breaking, ranking metrics, pilot recommendations, test split completeness, aggregate statistics, and validation-only parameter selection.

## Reading the evidence

- [Formal summary](../results/formal/summary.csv) and [significance tests](../results/formal/significance.csv)
- [Controlled cold-start summary](../results/cold_start/summary.csv)
- [Runtime](../results/analysis/runtime.csv) and [zero-mutual-friend decomposition](../results/analysis/cn0_decomposition.csv)
- [Detailed experiments and limitations](EXPERIMENTS.zh-CN.md)

Earlier pilot results are retained for traceability. The final method and poster use the complete three-dataset experiment, described as the fourth stage in the original notes.
