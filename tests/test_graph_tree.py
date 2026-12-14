"""图与树算法测试：MST、MaxTree、LCA、最短路径"""
import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
GRAPH_DIR = os.path.join(ROOT, "Part5_Graph")
TREE_DIR = os.path.join(ROOT, "Part3_Tree")

sys.path.insert(0, GRAPH_DIR)
sys.path.insert(0, TREE_DIR)

from Code5_DefineGraph import GraphGenerator            # noqa: E402
from Code5_Kruskal import kruskalMSI                    # noqa: E402
from Code5_Prim import primMSI                          # noqa: E402
from Code5_Dijkstra import dijkstra1 as dijkstra           # noqa: E402


def _undirected_matrix(edges):
    """把无向边表转成 GraphGenerator 需要的矩阵（正反各一条）"""
    m = []
    for w, a, b in edges:
        m.append([w, a, b])
        m.append([w, b, a])
    return m


def _mst_weight(edge_set):
    """无向图正反各一条边，去重后按无向边计权"""
    seen = set()
    total = 0
    for e in edge_set:
        key = tuple(sorted((e.start.value, e.end.value)))
        if key in seen:
            continue
        seen.add(key)
        total += e.weight
    return total


# ------------------------- 最小生成树 -------------------------

MST_CASES = [
    ([(1, 1, 2), (2, 1, 3), (3, 1, 4), (4, 2, 3), (5, 2, 4), (6, 3, 4)], 6),
    ([(1, 1, 2), (2, 2, 3), (3, 3, 4)], 6),
    ([(5, 1, 2), (5, 1, 3), (5, 2, 3)], 10),   # 三角形等权
]


@pytest.mark.parametrize("edges,expect", MST_CASES)
def test_Kruskal与Prim结果一致(edges, expect):
    """两种 MST 算法必须给出相同的总权重"""
    g1 = GraphGenerator().generateGraph(_undirected_matrix(edges))
    g2 = GraphGenerator().generateGraph(_undirected_matrix(edges))

    w_k = _mst_weight(kruskalMSI(g1))
    w_p = _mst_weight(primMSI(g2))

    assert w_k == w_p == expect, f"Kruskal={w_k} Prim={w_p} 期望={expect}"


@pytest.mark.parametrize("edges,expect", MST_CASES)
def test_MST边数等于n减1(edges, expect):
    """生成树边数必须是 n-1（无向边去重后）"""
    g = GraphGenerator().generateGraph(_undirected_matrix(edges))
    mst = kruskalMSI(g)

    keys = {tuple(sorted((e.start.value, e.end.value))) for e in mst}
    n = len(g.nodes)
    assert len(keys) == n - 1, f"边数 {len(keys)}，应为 {n - 1}"


# ------------------------- 最短路径 -------------------------

def test_Dijkstra松弛正确():
    """直接边权重 10，但绕路只要 6，松弛必须选 6"""
    matrix = [
        [1, 1, 2],
        [2, 2, 3],
        [3, 3, 4],
        [10, 1, 4],   # 直连边更贵
    ]
    g = GraphGenerator().generateGraph(matrix)
    dist = dijkstra(g.nodes[1])

    assert dist[g.nodes[1]] == 0
    assert dist[g.nodes[2]] == 1
    assert dist[g.nodes[3]] == 3
    assert dist[g.nodes[4]] == 6, f"应为 6（绕路），实际 {dist[g.nodes[4]]}"


# ------------------------- 树 -------------------------

def test_MaxTree根是最大值():
    from Code8_MaxTreeOfArray import getMaxTree

    for _ in range(30):
        n = __import__("random").randint(1, 12)
        arr = __import__("random").sample(range(1, 100), n)
        tree = getMaxTree(arr)

        assert tree.value == max(arr)

        # 每个节点都必须是其子树里的最大值
        def walk(node):
            if node is None:
                return float("-inf")
            lmax = walk(node.left)
            rmax = walk(node.right)
            assert node.value >= lmax and node.value >= rmax
            return max(node.value, lmax, rmax)

        walk(tree)


def test_LCA与暴力一致():
    from lowestAncestor import build_tree, find, brute_force_lca, lowestAncestor

    values = [1, 2, 3, 4, 5, 6, 7, None, None, 8]
    tree = build_tree(values)

    nodes = [n for n in range(1, 9)]
    for a in nodes:
        for b in nodes:
            n1, n2 = find(tree, a), find(tree, b)
            assert lowestAncestor(tree, n1, n2) is brute_force_lca(tree, n1, n2), \
                f"LCA({a},{b}) 不一致"


def test_平衡判断与暴力一致():
    from Code9_IsBalance import build_tree, isBalance, brute_force_balance

    cases = [
        [1, 2, 3],
        [1, 2, None, 3],
        [1, 2, 3, 4, 5, 6, 7],
        [1, 2, 3, 4],
        [1, 2, 3, 4, None, None, None, 5],
    ]
    for values in cases:
        tree = build_tree(values)
        assert isBalance(tree) == brute_force_balance(tree)


def test_回文链表三种方法一致():
    from Part2_LinkedList import Code3_LinkedListIsPalindrome as m

    cases = [[1, 2, 3, 2, 1], [1, 2, 2, 1], [1, 2, 3], [1], [1, 1], [1, 2]]
    for values in cases:
        p = m.isPalindrome(m.build_linked(values))
        r1 = p.isPalindrome1()
        r2 = p.isPalindrome2()

        p3 = m.isPalindrome(m.build_linked(values))
        before = m.to_list(p3.head)
        r3 = p3.isPalindrome3()
        after = m.to_list(p3.head)

        assert r1 == r2 == r3, f"{values} 三种方法结果不同"
        assert before == after, f"{values} 方法三未还原链表"
