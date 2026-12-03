<div align="center">

# A-RA3

### 好友不多，也能找到你可能认识的人 🧑‍🤝‍🧑

**Finding people you may know, even with just a few friends.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Method](https://img.shields.io/badge/Method-Training--free-7C3AED)
![Course](https://img.shields.io/badge/SJTU-AI3602-0F766E)

[English](README.en.md) · [项目海报](docs/assets/poster.pdf) · [快速开始](#快速开始) · [实验细节](docs/EXPERIMENTS.zh-CN.md)

*Recovering Friendship Links for Low-Degree Users with Three-Hop Paths*

Ruiqi Yang · Xiang Li · Minghao Fang  
Shanghai Jiao Tong University · AI3602 数据挖掘课程项目

</div>

---

## 如果你只加了一个好友……

刚注册社交账号，好友列表里只有一两个名字。你想找到熟悉的同学、同事或朋友，平台却还没有多少线索。

“你们有共同好友”是个不错的推荐理由。可当好友本来就很少时，只看共同好友，可能会错过不少你认识的人。

**A-RA3 的想法是：共同好友不够用，就多看一层关系。** 再根据网络结构调整权重，避免推荐名单总被热门用户占据。

我们利用用户少量已知好友和平台可见的关系图，无需训练模型，通过局部路径计算生成推荐。这里的“少量”指目标用户的已知好友较少；方法仍需要可见网络中的其他连接。

## 四步，从几条关系到一份推荐

```mermaid
flowchart LR
    A["① 采集数据<br/>已知好友 + 可见关系"] --> B["② 构建关系图<br/>好友数 + 小圈子程度"]
    B --> C["③ 自适应评分<br/>二跳线索 + 三跳线索"]
    C --> D["④ 排序推荐<br/>选出 Top-10"]
    style A fill:#DBEAFE,stroke:#60A5FA,color:#172554
    style B fill:#EDE9FE,stroke:#A78BFA,color:#2E1065
    style C fill:#FFEDD5,stroke:#FB923C,color:#431407
    style D fill:#DCFCE7,stroke:#4ADE80,color:#052E16
```

| 步骤 | 做什么 | 可以怎样理解 |
| :--- | :--- | :--- |
| **① 采集** | 整理用户 ID、已知好友和可见好友边 | 收集手头已有的线索 |
| **② 构图** | 人是节点，好友关系是边；计算度数和平均聚类系数 | 每个人认识多少人？朋友们是否也互相认识？ |
| **③ 评分** | 融合二跳与三跳资源分配分数，按网络性质调节权重 | 既看共同好友，也往外多找一步 |
| **④ 推荐** | 排除自己和已有好友，按分数排序 | 把更有可能认识的人排在前面 |

上面是面向社交平台的应用流程；仓库实现的是公开网络数据上的离线算法与评测，数据准备脚本负责下载、清洗和划分数据。

## 多看一层，为什么有用？

想象你刚加了小林：

```text
你 ── 小林 ── 小周           二跳：你和小周有共同好友小林
你 ── 小林 ── 小周 ── 小陈    三跳：小陈也可能是你认识的人
```

小陈可能与你没有共同好友，却通过更远一层的关系与你相连。三跳让我们有机会看到这些人。

但路径多，也可能只是因为路上经过了一位“认识所有人”的热门用户。因此，A-RA3 做了两件事：

- **给热门中间人的路径降权。** 中间人的好友越多，经过他的每条路径分到的权重越小。
- **按证据多少调节三跳权重。** 用户好友少、网络中的小圈子不明显时，多用三跳；共同好友线索充足时，降低三跳的影响。

<details>
<summary><b>展开看公式：一个全局参数，融合两种线索</b></summary>

$$s(u,v)=\mathrm{RA}_2(u,v)+\frac{\beta}{1+Ck_u}\mathrm{RA}_3(u,v)$$

$$\mathrm{RA}_2(u,v)=\sum_x\frac{a_{ux}a_{xv}}{k_x},\qquad
\mathrm{RA}_3(u,v)=\sum_{x,y}\frac{a_{ux}a_{xy}a_{yv}}{k_xk_y}$$

$k_u$ 是目标用户的可见好友数；$C$ 是可见图中度数大于 1 的节点的平均局部聚类系数；$a_{uv}$ 表示是否有可见连接。三个数据集共用验证集选出的 $\beta=3$。

实现见 [`src/methods.py`](src/methods.py)。方法用稀疏矩阵按用户块计算，分数相同时使用固定随机优先级排序。

</details>

## 实验告诉了我们什么？

我们在三种结构不同的真实网络上隐藏部分已有连接，再测试算法能否找回它们。

| 数据集 | 网络类型 | 用户 / 节点 | 连接 / 边 |
| :--- | :--- | ---: | ---: |
| [Facebook](https://snap.stanford.edu/data/ego-Facebook.html) | 社交网络 | 4,039 | 88,234 |
| [LastFM Asia](https://snap.stanford.edu/data/feather-lastfm-social.html) | 社交网络 | 7,624 | 27,806 |
| [ca-GrQc](https://snap.stanford.edu/data/ca-GrQc.html) | 科研合著网络 | 5,241 | 14,484 |

### 🎯 推荐排序更好

在 **3 个数据集 × 3 个好友数组 × 6 种经典局部基线 = 54 项 NDCG@10 比较**中，A-RA3 在 **49 项**中取得 Holm 多重比较校正后显著的提升。NDCG@10 同时考虑前十名中是否推荐正确，以及正确的人是否排得靠前。

![不同网络与好友数组的推荐排序结果](figures/main_ndcg_by_dataset.png)

### 🔎 找到共同好友之外的线索

对只有一个已知好友的用户，相比“共同好友 + 热门度”，新增正确推荐大多来自**没有共同好友**的人：Facebook 为 26/39，LastFM 为 189/212。GrQc 中这类命中增加 318 个，同时有共同好友的命中减少 11 个。

![随着已知好友增加，三跳带来的增益逐渐减小](figures/cold_start_curve.png)

### ⚡ 轻量计算，快速排序

归档实验中，每用户的**评分 + Top-20 选择**耗时如下：单进程、每块 512 位用户、种子 52；不包含下载、构图和端到端服务耗时。

| 数据集 | A-RA3 | Personalized PageRank | 相对速度 |
| :--- | ---: | ---: | ---: |
| Facebook | 0.19 ms | 3.91 ms | 约 20× |
| LastFM Asia | 0.29 ms | 4.43 ms | 约 15× |
| ca-GrQc | 0.25 ms | 2.86 ms | 约 11× |

数字对应本项目实现与测试环境，其他设备上的耗时会不同。[完整耗时记录](results/analysis/runtime.csv)

**也有适用边界。** A-RA3 并非每种场景都最好：LastFM 的单好友随机划分中，PPR 的 NDCG@10 高 0.54 个百分点；在 LastFM 的受控冷启动实验中，原始三跳同分排序在已知好友数不超过 5 时表现最好。当前结果来自静态图上的藏边模拟，实际线上效果仍需验证。

## 快速开始

需要 Python 3.10+。在仓库根目录运行；CPU 即可，无需 GPU、模型权重或 API key。

```bash
git clone https://github.com/Naomigh/A-RA3.git
cd A-RA3
python -m venv .venv
```

激活环境：Windows PowerShell 使用 `.\.venv\Scripts\Activate.ps1`；macOS / Linux 使用 `source .venv/bin/activate`。

```bash
python -m pip install -r requirements.txt

# 用一个小网络看看二跳和三跳分别推荐了谁
python -B -m examples.toy_recommendation

# 在已附带的 Facebook 划分上运行 240 人试跑
python -B -m src.run_baseline --dataset facebook --seed 42 --cohort pilot
```

试跑结果写入 [`results/facebook/pilot/seed_42/`](results/facebook/pilot/seed_42/)。`recommendations.csv` 列出用户、方法、推荐排名、共同好友数和三跳路径数；`summary.csv` 提供分组指标。

> 想先看结果？数据、划分、结果表和图均已附带，可以直接浏览，无需先跑完整实验。

## 项目地图

```text
A-RA3/
├── README.md / README.en.md     中文 / English 项目介绍
├── examples/                   可直接运行的小网络示例
├── src/                        数据准备、11 种方法、评测、分析和作图
├── tests/                      算法与归档实验结果的校验
├── data/
│   ├── raw/                    SNAP 原始压缩数据
│   ├── baseline/               可见边、隐藏边与参评用户
│   └── cold_start/             受控冷启动的好友顺序与清单
├── results/                    逐用户指标、汇总、显著性检验和运行设置
├── figures/                    实验结果图
└── docs/                       实验细节、复现步骤、数据来源与海报
```

| 想做什么 | 从这里开始 |
| :--- | :--- |
| 看完整海报 | [PDF](docs/assets/poster.pdf) · [高清 PNG](docs/assets/poster.png) |
| 了解方法和全部实验 | [实验记录](docs/EXPERIMENTS.zh-CN.md) |
| 重跑验证、正式实验和冷启动 | [复现指南](docs/REPRODUCING.md) |
| 了解数据来源与划分 | [数据说明](docs/DATA.md) |
| 查看完整比较结果 | [汇总表](results/formal/summary.csv) · [显著性检验](results/formal/significance.csv) |

## 一起来试试 💬

如果只加了一两个好友，你希望平台先推荐共同好友多的人，还是帮你发现稍远一点、但可能认识的人？

欢迎运行示例、试试我们的算法，也欢迎通过 [Issues](https://github.com/Naomigh/A-RA3/issues) 分享问题和建议。如果觉得项目有趣或有帮助，欢迎点一颗 Star，让更多人看到它！

## 致谢

感谢 Stanford SNAP 提供公开网络数据。项目中的经典方法包括 Common Neighbors、Adamic–Adar、Resource Allocation、Local Path 与 Personalized PageRank；来源及实验细节见[实验记录](docs/EXPERIMENTS.zh-CN.md)和[项目海报](docs/assets/poster.pdf)。第三方数据的使用条件以原始来源为准。
