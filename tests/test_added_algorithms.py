"""本仓库新增算法的测试

对应用户要求「明确标注新增」：本文件只测试 dengdasam 补充的 12 个文件，
与 tests/ 下测来源代码的用例分开，便于区分归属。

新增内容清单：
  图论      Part5_Graph/Code5_Floyd.py
            Part5_Graph/Code5_BellmanFord.py
            Part5_Graph/Code5_Tarjan.py
            Part5_Graph/Code5_AStar.py
  DP        Part6_Recursion_DP/Code9_LIS.py
            Part6_Recursion_DP/Code9_LCS.py
            Part6_Recursion_DP/Code9_EditDistance.py
            Part6_Recursion_DP/Code9_StockTrade.py
  数据结构  Part3_Tree/Code10_FenwickTree.py
            Part3_Tree/Code10_SegmentTree.py
            Part1_Array/Code6_LRUCache.py
            Part1_Array/Code6_MonotonicStack.py
"""
import os
import random
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

for sub in ("Part5_Graph", "Part6_Recursion_DP", "Part3_Tree", "Part1_Array"):
    sys.path.insert(0, os.path.join(ROOT, sub))


# ═══════════════════ 图论 ═══════════════════

def test_Floyd_与Dijkstra在非负权图上一致():
    from Code5_Floyd import floyd, INF
    from Code5_Dijkstra import dijkstra1
    from Code5_DefineGraph import GraphGenerator

    for _ in range(30):
        n = random.randint(2, 6)
        edges = []
        for u in range(n):
            for v in range(n):
                if u != v and random.random() < 0.4:
                    edges.append((u, v, random.randint(1, 9)))

        # 建邻接矩阵
        mat = [[INF] * n for _ in range(n)]
        for i in range(n):
            mat[i][i] = 0
        for u, v, w in edges:
            mat[u][v] = min(mat[u][v], w)

        dist_f = floyd(n, mat)

        # 用 Dijkstra 逐个源点跑，对比
        matrix_rows = [[w, u, v] for u, v, w in edges]
        g = GraphGenerator().generateGraph(matrix_rows)

        for s in range(n):
            if s not in g.nodes:
                continue
            d = dijkstra1(g.nodes[s])
            for v in range(n):
                if v not in g.nodes:
                    continue
                # dijkstra1 返回的 dict 只含可达节点，不可达用 INF 兜底
                got = d.get(g.nodes[v], INF)
                assert dist_f[s][v] == got, \
                    f"Floyd[{s}][{v}]={dist_f[s][v]} Dijkstra={got}"


def test_Floyd_负权边正确():
    from Code5_Floyd import floyd, INF, has_negative_cycle

    m = [[0, 4, 5], [INF, 0, INF], [INF, -3, 0]]
    d = floyd(3, m)
    assert d[0][1] == 2, "负权绕路应被采用"
    assert not has_negative_cycle(d)


def test_Floyd_检出负权环():
    from Code5_Floyd import floyd, has_negative_cycle

    m = [[0, 1], [-2, 0]]
    d = floyd(2, m)
    assert has_negative_cycle(d)
    assert d[0][0] < 0


def test_BellmanFord_与Floyd一致():
    from Code5_BellmanFord import bellman_ford
    from Code5_Floyd import floyd, INF

    for _ in range(30):
        n = random.randint(2, 6)
        edges = []
        mat = [[INF] * n for _ in range(n)]
        for i in range(n):
            mat[i][i] = 0

        for _ in range(random.randint(0, n * 2)):
            u = random.randrange(n)
            v = random.randrange(n)
            if u == v:
                continue
            w = random.randint(-3, 9)
            edges.append((u, v, w))
            if w < mat[u][v]:
                mat[u][v] = w

        dist_f = floyd(n, mat)

        # 有负权环时两者都不该比较，跳过
        if any(dist_f[i][i] < 0 for i in range(n)):
            continue

        s = 0
        dist_b, neg = bellman_ford(n, edges, s)
        assert not neg

        for v in range(n):
            assert dist_b[v] == dist_f[s][v], \
                f"Bellman[{v}]={dist_b[v]} Floyd={dist_f[s][v]}"


def test_BellmanFord_检出负权环():
    from Code5_BellmanFord import bellman_ford

    edges = [(0, 1, 4), (1, 2, 1), (2, 3, -2), (3, 1, -1)]
    _, neg = bellman_ford(4, edges, 0)
    assert neg


def test_Tarjan_与暴力一致():
    from Code5_Tarjan import tarjan, brute_force_scc

    for _ in range(40):
        n = random.randint(1, 7)
        adj = [[] for _ in range(n)]
        for u in range(n):
            for v in range(n):
                if u != v and random.random() < 0.3:
                    adj[u].append(v)

        mine = sorted([sorted(c) for c in tarjan(n, adj)], key=lambda c: min(c))
        bf = brute_force_scc(n, adj)
        assert mine == bf, f"adj={adj} tarjan={mine} brute={bf}"


def test_Tarjan_缩点后是DAG():
    from Code5_Tarjan import tarjan, condense, _is_dag

    for _ in range(30):
        n = random.randint(1, 8)
        adj = [[] for _ in range(n)]
        for u in range(n):
            for v in range(n):
                if u != v and random.random() < 0.35:
                    adj[u].append(v)

        sccs = tarjan(n, adj)
        new_adj, _ = condense(n, adj, sccs)
        assert _is_dag(new_adj), f"缩点后不是 DAG：adj={adj}"


def test_Tarjan_强连通判定():
    from Code5_Tarjan import is_strongly_connected

    assert is_strongly_connected(3, [[1], [2], [0]])
    assert not is_strongly_connected(3, [[1], [2], []])
    assert is_strongly_connected(0, [])


def test_AStar_代价与Dijkstra一致():
    from Code5_AStar import astar, dijkstra_grid

    for _ in range(30):
        rows = random.randint(2, 8)
        cols = random.randint(2, 8)
        grid = [[1 if random.random() < 0.25 else 0 for _ in range(cols)]
                for _ in range(rows)]
        grid[0][0] = 0
        grid[rows - 1][cols - 1] = 0

        _, c1 = astar(grid, (0, 0), (rows - 1, cols - 1))
        _, c2 = dijkstra_grid(grid, (0, 0), (rows - 1, cols - 1))
        assert c1 == c2, f"grid={grid} A*={c1} Dijkstra={c2}"


def test_AStar_不可达返回None():
    from Code5_AStar import astar

    grid = [[0, 1, 0], [0, 1, 0], [0, 1, 0]]
    p, c = astar(grid, (0, 0), (0, 2))
    assert p is None
    assert c == float('inf')


# ═══════════════════ DP ═══════════════════

def test_LIS_三种解法一致():
    from Code9_LIS import lis_bruteforce, lis_dp, lis_greedy

    for _ in range(80):
        n = random.randint(0, 10)
        arr = [random.randint(-8, 8) for _ in range(n)]

        a = lis_bruteforce(arr)
        b = lis_dp(arr)
        c = lis_greedy(arr)
        assert a == b == c, f"{arr}: 暴力={a} dp={b} 贪心={c}"


def test_LIS_还原的路径合法():
    from Code9_LIS import lis_dp_with_path, lis_dp

    for _ in range(50):
        n = random.randint(0, 12)
        arr = [random.randint(-5, 5) for _ in range(n)]

        length, path = lis_dp_with_path(arr)
        assert length == lis_dp(arr)
        assert len(path) == length
        # 必须严格递增
        for i in range(len(path) - 1):
            assert path[i] < path[i + 1]


def test_LCS_与递归一致():
    from Code9_LCS import lcs_recursive, lcs_dp, lcs_dp_rolling

    for _ in range(80):
        a = "".join(random.choice("abc") for _ in range(random.randint(0, 6)))
        b = "".join(random.choice("abc") for _ in range(random.randint(0, 6)))

        r1 = lcs_recursive(a, b)
        r2 = lcs_dp(a, b)
        r3 = lcs_dp_rolling(a, b)
        assert r1 == r2 == r3, f"{a!r} vs {b!r}"


def test_LCS_还原的字符串合法():
    from Code9_LCS import lcs_with_string

    def is_subseq(part, whole):
        it = iter(whole)
        return all(ch in it for ch in part)

    for _ in range(50):
        a = "".join(random.choice("abc") for _ in range(random.randint(1, 8)))
        b = "".join(random.choice("abc") for _ in range(random.randint(1, 8)))

        length, sub = lcs_with_string(a, b)
        assert len(sub) == length
        assert is_subseq(sub, a) and is_subseq(sub, b)


def test_LCS_子串小于等于子序列():
    from Code9_LCS import lcs_dp, longest_common_substring

    for _ in range(50):
        a = "".join(random.choice("ab") for _ in range(random.randint(0, 6)))
        b = "".join(random.choice("ab") for _ in range(random.randint(0, 6)))
        assert longest_common_substring(a, b) <= lcs_dp(a, b)


def test_编辑距离_三种解法一致():
    from Code9_EditDistance import (
        edit_distance, edit_distance_recursive, edit_distance_rolling,
    )

    for _ in range(60):
        a = "".join(random.choice("abc") for _ in range(random.randint(0, 5)))
        b = "".join(random.choice("abc") for _ in range(random.randint(0, 5)))

        r1 = edit_distance_recursive(a, b)
        r2 = edit_distance(a, b)
        r3 = edit_distance_rolling(a, b)
        assert r1 == r2 == r3, f"{a!r} -> {b!r}: {r1}/{r2}/{r3}"


def test_编辑距离_对称性():
    from Code9_EditDistance import edit_distance

    for _ in range(40):
        a = "".join(random.choice("abc") for _ in range(random.randint(0, 5)))
        b = "".join(random.choice("abc") for _ in range(random.randint(0, 5)))
        assert edit_distance(a, b) == edit_distance(b, a)


def test_编辑距离_操作序列可还原():
    from Code9_EditDistance import edit_distance, edit_distance_with_ops

    for a, b in [("horse", "ros"), ("kitten", "sitting"), ("abc", "xyz")]:
        dist, ops = edit_distance_with_ops(a, b)
        assert dist == edit_distance(a, b)
        assert len(ops) >= dist or dist == 0


def test_股票_三类与暴力一致():
    from Code9_StockTrade import (
        max_profit_once, max_profit_unlimited, max_profit_twice,
        brute_force_best,
    )

    for _ in range(60):
        n = random.randint(1, 7)
        prices = [random.randint(1, 10) for _ in range(n)]

        assert max_profit_once(prices) == brute_force_best(prices, max_k=1)
        assert max_profit_unlimited(prices) == brute_force_best(prices, max_k=None)
        assert max_profit_twice(prices) == brute_force_best(prices, max_k=2)


def test_股票_冷冻期经典用例():
    from Code9_StockTrade import max_profit_with_cooldown

    assert max_profit_with_cooldown([1, 2, 3, 0, 2]) == 3
    assert max_profit_with_cooldown([1]) == 0
    assert max_profit_with_cooldown([2, 1, 4]) == 3
    assert max_profit_with_cooldown([]) == 0


# ═══════════════════ 数据结构 ═══════════════════

def test_树状数组_随机操作与朴素一致():
    from Code10_FenwickTree import FenwickTree

    for _ in range(20):
        n = random.randint(1, 30)
        arr = [random.randint(-10, 10) for _ in range(n)]
        bit = FenwickTree(arr)

        for _ in range(80):
            if random.random() < 0.5:
                i = random.randrange(n)
                v = random.randint(-10, 10)
                bit.update(i, v)
                arr[i] = v
            else:
                l = random.randrange(n)
                r = random.randint(l, n - 1)
                assert bit.range_sum(l, r) == sum(arr[l:r + 1])


def test_树状数组_前缀和边界():
    from Code10_FenwickTree import FenwickTree

    bit = FenwickTree([1, 2, 3, 4, 5])
    assert bit.prefix_sum(0) == 1
    assert bit.prefix_sum(4) == 15
    assert bit.prefix_sum(-1) == 0
    assert bit.prefix_sum(100) == 15     # 越界应截断


def test_线段树_区间加与区间和():
    from Code10_SegmentTree import SegmentTree

    for _ in range(20):
        n = random.randint(1, 25)
        arr = [random.randint(-10, 10) for _ in range(n)]
        st = SegmentTree(arr)

        for _ in range(80):
            l = random.randrange(n)
            r = random.randint(l, n - 1)

            if random.random() < 0.45:
                d = random.randint(-5, 5)
                st.update(l, r, d)
                for i in range(l, r + 1):
                    arr[i] += d
            else:
                assert st.query(l, r) == sum(arr[l:r + 1])


def test_线段树_区间最大值():
    from Code10_SegmentTree import SegmentTreeMax

    for _ in range(15):
        n = random.randint(1, 20)
        arr = [random.randint(-10, 10) for _ in range(n)]
        st = SegmentTreeMax(arr)

        for _ in range(60):
            l = random.randrange(n)
            r = random.randint(l, n - 1)

            if random.random() < 0.45:
                d = random.randint(-3, 3)
                st.update(l, r, d)
                for i in range(l, r + 1):
                    arr[i] += d
            else:
                assert st.query_max(l, r) == max(arr[l:r + 1])


def test_LRU_两种实现一致():
    from Code6_LRUCache import LRUCache, LRUCacheOrderedDict

    for _ in range(50):
        cap = random.randint(1, 4)
        a = LRUCache(cap)
        b = LRUCacheOrderedDict(cap)

        for _ in range(50):
            key = random.randint(1, 7)
            if random.random() < 0.5:
                val = random.randint(1, 50)
                a.put(key, val)
                b.put(key, val)
            else:
                assert a.get(key) == b.get(key)

            assert a.keys_in_order() == b.keys_in_order()


def test_LRU_淘汰策略():
    from Code6_LRUCache import LRUCache

    c = LRUCache(2)
    c.put(1, 1)
    c.put(2, 2)
    c.get(1)              # 1 变成最近使用
    c.put(3, 3)           # 淘汰 2
    assert c.get(2) == -1
    assert c.get(1) == 1
    assert c.get(3) == 3


def test_LRU_容量非法():
    from Code6_LRUCache import LRUCache

    with pytest.raises(ValueError):
        LRUCache(0)


def test_单调栈_下一个更大与暴力一致():
    from Code6_MonotonicStack import next_greater, brute_force_next_greater

    for _ in range(80):
        n = random.randint(0, 20)
        arr = [random.randint(0, 10) for _ in range(n)]
        assert next_greater(arr) == brute_force_next_greater(arr)


def test_单调栈_下一个更小与暴力一致():
    from Code6_MonotonicStack import next_smaller, brute_force_next_smaller

    for _ in range(80):
        n = random.randint(0, 20)
        arr = [random.randint(0, 10) for _ in range(n)]
        assert next_smaller(arr) == brute_force_next_smaller(arr)


def test_单调栈_最大矩形与暴力一致():
    from Code6_MonotonicStack import largest_rectangle, brute_force_largest_rectangle

    for _ in range(60):
        n = random.randint(0, 12)
        hs = [random.randint(0, 10) for _ in range(n)]
        assert largest_rectangle(hs) == brute_force_largest_rectangle(hs)


def test_单调栈_每日温度():
    from Code6_MonotonicStack import daily_temperatures

    temps = [73, 74, 75, 71, 69, 72, 76, 73]
    assert daily_temperatures(temps) == [1, 1, 4, 2, 1, 1, -1, -1]
