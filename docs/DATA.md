# 数据来源与目录 / Data sources and layout

This repository includes the public SNAP archives supplied with the course project, prepared graph splits, and derived evaluation results. It does not collect live accounts or connect to a social-platform API.

## Sources

| Dataset | Official page | Bundled archive | Clean graph |
| :--- | :--- | :--- | :--- |
| Facebook | [SNAP ego-Facebook](https://snap.stanford.edu/data/ego-Facebook.html) | `data/raw/facebook_combined.txt.gz` | 4,039 nodes; 88,234 edges |
| LastFM Asia | [SNAP LastFM Asia](https://snap.stanford.edu/data/feather-lastfm-social.html) | `data/raw/lastfm_asia.zip` | 7,624 nodes; 27,806 edges |
| ca-GrQc | [SNAP ca-GrQc](https://snap.stanford.edu/data/ca-GrQc.html) | `data/raw/ca-GrQc.txt.gz` | 5,241 nodes; 14,484 edges |

These links are also recorded by [`src/prepare_data.py`](../src/prepare_data.py) and split manifests. Refer to the official dataset pages for attribution, source publications, and applicable terms. Including a dataset here does not relicense it.

Only the edge data is used in this project's scoring. Other files that may exist inside the original source archives are not model inputs. Graphs are undirected; self-loops and duplicate edges are removed, and IDs are remapped to consecutive integers.

## Random splits

`data/baseline/<dataset>/seed_<seed>/` contains:

| File | Role |
| :--- | :--- |
| `users.csv` | All nodes and visible-degree groups |
| `visible_edges.csv` | Connections available to the ranking algorithm |
| `heldout_edges.csv` | Hidden answers for evaluation |
| `eligible_users.csv` | Users with visible friends and held-out positives |
| `pilot_users.csv` | Smaller exploratory cohort |
| `manifest.json` | Dataset source, split settings, counts, and SHA-256 checksums |

Seed 42 is used for validation. Seeds 52–61 are used for testing. About 20% of edges are hidden per random split; visible and hidden edge sets are disjoint.

## Controlled cold start

`data/cold_start/<dataset>/seed_<seed>/` stores a `friend_order.csv` and a `manifest.json`. The same target users retain nested sets of 1, 2, 3, 5, or 10 friends. Seeds are 52, 53, and 54. Target selection requires at least 15 original friends, so these are active users with artificially hidden links; this differs from naturally low-degree users.

## Results and traceability

Per-user metrics are compressed as `.csv.gz`; summaries are ordinary CSV files. Each run's `run.json` records its parameters and split checksums. The original results are included so that aggregate tables and statistical tests can be checked without rerunning every ranking experiment.

The repository preserves the supplied numerical data and source code. Original experiment prose is archived in [`EXPERIMENTS.zh-CN.md`](EXPERIMENTS.zh-CN.md), with only whitespace and moved links normalized. Poster preparation notes are retained in [`POSTER_NOTES.zh-CN.md`](POSTER_NOTES.zh-CN.md).
