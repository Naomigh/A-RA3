"""Run a small, training-free example with python -B -m examples.toy_recommendation.

This illustrates scores and three-hop reach, not real-world accuracy.
"""

from src.methods import Features, Graph, PROPOSED, make_priority, method_keys, rank_users


def main():
    names = ["You", "Lin", "Zhou", "Chen", "Mei", "Tao"]
    edges = [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5)]
    graph = Graph.from_edges(len(names), edges)
    methods = ("resource_allocation", PROPOSED)
    rankings, common = rank_users(
        graph, [0], methods, make_priority(len(names), seed=42), k=4
    )
    print("Visible edges: You--Lin, Lin--Zhou, Zhou--Chen, Lin--Mei, Mei--Tao")
    print(f"Known friends: {int(graph.degree[0])}; mean clustering: {graph.clustering:.2f}")
    features = Features(graph, [0])
    for method in methods:
        scores, _ = method_keys(features, method)
        print(f"\n{method}: candidate / score / mutual friends")
        for rank, candidate in enumerate(rankings[method][0], 1):
            print(
                f"  {rank}. {names[candidate]:5s} / {scores[0, candidate]:.4f}"
                f" / {common[method][0, rank - 1]}"
            )
    print("\nChen and Tao gain positive A-RA3 scores despite having no mutual friends.")
    print("This illustrates reach; see the archived experiments for accuracy.")


if __name__ == "__main__":
    main()
