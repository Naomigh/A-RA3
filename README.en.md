<div align="center">

# A-RA3

### Finding people you may know, even with just a few friends. 🧑‍🤝‍🧑

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Method](https://img.shields.io/badge/Method-Training--free-7C3AED)
![Course](https://img.shields.io/badge/SJTU-AI3602-0F766E)

[中文](README.md) · [Poster](docs/assets/poster.pdf) · [Quick start](#quick-start) · [Reproduction guide](docs/REPRODUCING.md)

*Recovering Friendship Links for Low-Degree Users with Three-Hop Paths*

Ruiqi Yang · Xiang Li · Minghao Fang  
Shanghai Jiao Tong University · AI3602 Data Mining Course Project

</div>

---

## What if you have only added one friend?

You have just joined a social platform. Your friend list has one or two names, and you would like to find classmates, colleagues, or friends you already know.

“You have mutual friends” is a useful clue. But when your friend list is short, that clue can leave out people you know.

**A-RA3 looks one step further when mutual friends offer too little evidence.** It then adjusts the weight of those extra connections so that popular people do not dominate the suggestions.

The method uses a user's few known friendships together with the visible network. It requires no model training. “Few” refers to the target user's known friends: the method still needs other connections in the visible graph.

## Four steps from connections to recommendations

```mermaid
flowchart LR
    A["① Collect<br/>Known friends + visible links"] --> B["② Build the graph<br/>Degrees + clustering"]
    B --> C["③ Score<br/>Adaptive two-hop + three-hop evidence"]
    C --> D["④ Rank<br/>Top-10 suggestions"]
    style A fill:#DBEAFE,stroke:#60A5FA,color:#172554
    style B fill:#EDE9FE,stroke:#A78BFA,color:#2E1065
    style C fill:#FFEDD5,stroke:#FB923C,color:#431407
    style D fill:#DCFCE7,stroke:#4ADE80,color:#052E16
```

| Step | What happens | The everyday version |
| :--- | :--- | :--- |
| **① Collect** | Gather user IDs, known friends, and visible friendship links | Start with the clues already available |
| **② Build** | Make people nodes and friendships edges; compute degrees and mean clustering | How many people does each person know? Do their friends know one another? |
| **③ Score** | Adaptively combine degree-normalized two-hop and three-hop scores | Use mutual friends, then look one step further |
| **④ Recommend** | Exclude the user and existing friends, then rank candidates | Put the strongest suggestions first |

This is the proposed social-platform workflow. The repository implements offline algorithms and evaluation on public networks; its data scripts download, clean, and split those datasets.

## Why look one step further?

```text
You -- Lin -- Zhou           Two hops: you and Zhou share a friend
You -- Lin -- Zhou -- Chen   Three hops: Chen may also be someone you know
```

Chen may have no mutual friends with you, yet still be connected through another step. Three-hop paths make that evidence available.

However, many paths can simply mean that a highly connected person sits in the middle. A-RA3 handles this in two ways:

- **Discount popular intermediaries.** Each path through a person receives less weight when that person has many friends.
- **Adapt to the available evidence.** Give three-hop evidence more weight when the target has few friends or the network has weak clustering; reduce its weight when two-hop evidence is plentiful.

<details>
<summary><b>The formula: two signals and one global parameter</b></summary>

$$s(u,v)=\mathrm{RA}_2(u,v)+\frac{\beta}{1+Ck_u}\mathrm{RA}_3(u,v)$$

$$\mathrm{RA}_2(u,v)=\sum_x\frac{a_{ux}a_{xv}}{k_x},\qquad
\mathrm{RA}_3(u,v)=\sum_{x,y}\frac{a_{ux}a_{xy}a_{yv}}{k_xk_y}$$

Here $k_u$ is the target's visible degree, $C$ is the mean local clustering coefficient over visible nodes with degree greater than one, and $a_{uv}$ indicates a visible edge. All three datasets share $\beta=3$, selected on validation splits.

See [`src/methods.py`](src/methods.py). Scores use sparse matrix operations in user blocks, with a shared fixed random priority for ties.

</details>

## What did we find?

We hide existing links in three real networks, then ask the algorithms to recover them.

| Dataset | Network | Nodes | Edges |
| :--- | :--- | ---: | ---: |
| [Facebook](https://snap.stanford.edu/data/ego-Facebook.html) | Social | 4,039 | 88,234 |
| [LastFM Asia](https://snap.stanford.edu/data/feather-lastfm-social.html) | Social | 7,624 | 27,806 |
| [ca-GrQc](https://snap.stanford.edu/data/ca-GrQc.html) | Scientific co-authorship | 5,241 | 14,484 |

### 🎯 Better rankings

A-RA3 significantly improves **49 of 54 NDCG@10 comparisons** with six classical local baselines after Holm correction: three datasets × three degree groups × six baselines. NDCG@10 rewards placing correct suggestions near the top of the first ten results.

![NDCG@10 by dataset and known-friend group](figures/main_ndcg_by_dataset.png)

### 🔎 Evidence beyond mutual friends

For users with one known friend, most net additional correct recommendations over “CN + popularity” come from candidates with no mutual friends: 26/39 on Facebook and 189/212 on LastFM. On GrQc, zero-mutual-friend hits increase by 318 while other hits decrease by 11.

![Three-hop gains decrease as known friendships increase](figures/cold_start_curve.png)

### ⚡ Fast scoring and ranking

Archived timings measure **scoring + Top-20 selection**, in one process with 512-user blocks on seed 52. They exclude downloading, graph construction, and end-to-end service latency.

| Dataset | A-RA3 | Personalized PageRank | Relative speed |
| :--- | ---: | ---: | ---: |
| Facebook | 0.19 ms/user | 3.91 ms/user | ~20× |
| LastFM Asia | 0.29 ms/user | 4.43 ms/user | ~15× |
| ca-GrQc | 0.25 ms/user | 2.86 ms/user | ~11× |

These are implementation- and environment-specific measurements. [Full runtime records](results/analysis/runtime.csv)

**There are limits.** A-RA3 does not win everywhere: PPR leads by 0.54 percentage points in NDCG@10 for LastFM's one-friend random splits. Raw three-hop tie-breaking performs best for LastFM's controlled cold-start targets with at most five visible friends. The experiments simulate missing links in static graphs; live recommendation performance remains to be tested.

## Quick start

Use Python 3.10+ and run commands from the repository root. A CPU is sufficient; no GPU, model weights, or API key is needed.

```bash
git clone https://github.com/Naomigh/A-RA3.git
cd A-RA3
python -m venv .venv
```

Activate with `.\.venv\Scripts\Activate.ps1` in Windows PowerShell, or `source .venv/bin/activate` on macOS / Linux.

```bash
python -m pip install -r requirements.txt

# See two-hop and three-hop scores on a tiny graph
python -B -m examples.toy_recommendation

# Run the 240-user Facebook pilot using the included split
python -B -m src.run_baseline --dataset facebook --seed 42 --cohort pilot
```

Outputs go to [`results/facebook/pilot/seed_42/`](results/facebook/pilot/seed_42/). Inspect `recommendations.csv` for ranked candidates and their graph features, or `summary.csv` for metrics by degree group.

> Just browsing? Datasets, splits, result tables, and figures are included, so you can explore the findings without running the full experiment.

## Explore the repository

| Location | Contents |
| :--- | :--- |
| [`examples/`](examples/) | Runnable toy recommendation example |
| [`src/`](src/) | Data preparation, 11 methods, evaluation, analysis, and plotting |
| [`tests/`](tests/) | Algorithm checks and archived-result verification |
| [`data/`](data/) | Original SNAP archives, random splits, and cold-start manifests |
| [`results/`](results/) | Per-user metrics, summaries, statistical tests, and settings |
| [`figures/`](figures/) | Result figures |
| [`docs/`](docs/) | Detailed experiments, reproduction instructions, data sources, and poster |

[Poster PDF](docs/assets/poster.pdf) · [High-resolution PNG](docs/assets/poster.png) · [Reproduction guide](docs/REPRODUCING.md) · [Data notes](docs/DATA.md) · [Detailed experiments (Chinese)](docs/EXPERIMENTS.zh-CN.md)

## Give it a try 💬

With only one or two friends added, would you prefer suggestions based on mutual friends, or help finding familiar people a little further away?

Try the example and our algorithm, and share questions or suggestions through [Issues](https://github.com/Naomigh/A-RA3/issues). If you find the project interesting or useful, a Star would be much appreciated!

## Acknowledgments

Thanks to Stanford SNAP for the public network datasets. Baselines include Common Neighbors, Adamic–Adar, Resource Allocation, Local Path, and Personalized PageRank. See the [experiment notes](docs/EXPERIMENTS.zh-CN.md) and [poster](docs/assets/poster.pdf) for context and references. Third-party datasets remain subject to their original terms.
