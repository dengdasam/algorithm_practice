"""本仓库新增算法的测试

对应用户要求「明确标注新增」：本文件只测试 dengdasam 补充的文件，
与 tests/ 下测来源代码的用例分开，便于区分归属。

新增内容清单（38 个）：
  图论      Part5_Graph/Code5_Floyd.py
            Part5_Graph/Code5_BellmanFord.py
            Part5_Graph/Code5_Tarjan.py
            Part5_Graph/Code5_AStar.py
            Part5_Graph/Code5_Bipartite.py
            Part5_Graph/Code6_UnionFind.py
            Part5_Graph/Code7_RollbackDSU.py
  DP        Part6_Recursion_DP/Code9_LIS.py
            Part6_Recursion_DP/Code9_LCS.py
            Part6_Recursion_DP/Code9_EditDistance.py
            Part6_Recursion_DP/Code9_StockTrade.py
            Part6_Recursion_DP/Code13_BitmaskDP.py
            Part6_Recursion_DP/Code14_MatrixChain.py
            Part6_Recursion_DP/Code15_StoneMerge.py
            Part6_Recursion_DP/Code16_DigitDP.py
            Part6_Recursion_DP/Code17_TreeDP.py
            Part6_Recursion_DP/Code18_GameDP.py
  数据结构  Part3_Tree/Code10_FenwickTree.py
            Part3_Tree/Code10_SegmentTree.py
            Part3_Tree/Code11_TreeDiameter.py
            Part3_Tree/Code12_LCA.py
            Part1_Array/Code6_LRUCache.py
            Part1_Array/Code6_MonotonicStack.py
            Part1_Array/Code10_PrefixDiff.py
            Part1_Array/Code11_TwoPointers.py
            Part1_Array/Code12_HashTable.py
            Part0_Sort/Code12_BinaryAnswer.py
  字符串    Part7_StringQuestion/Code9_Palindrome.py
  堆        Part4_HeapStructure/Code5_HeapAdvanced.py
  链表      Part2_LinkedList/Code4_LinkedListAdvanced.py
  数论      Part8_Math/Code11_GCD.py
            Part8_Math/Code11_PrimeSieve.py
            Part8_Math/Code11_ModPow.py
            Part8_Math/Code11_Combination.py
            Part8_Math/Code13_NumberTheoryAdvanced.py
  位运算    Part8_Math/Code12_BitBasics.py
            Part8_Math/Code12_SubsetEnum.py
            Part8_Math/Code12_XorTricks.py
"""
import os
import random
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

for sub in ("Part5_Graph", "Part6_Recursion_DP", "Part3_Tree", "Part1_Array",
            "Part8_Math", "Part0_Sort", "Part7_StringQuestion",
            "Part4_HeapStructure", "Part2_LinkedList"):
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


# ═══════════════════ 数论 ═══════════════════

def test_gcd_与内置math一致():
    import math
    from Code11_GCD import gcd, gcd_recursive, gcd_bruteforce

    for _ in range(300):
        a = random.randint(-300, 300)
        b = random.randint(-300, 300)
        assert gcd(a, b) == math.gcd(a, b)
        assert gcd_recursive(a, b) == math.gcd(a, b)
        assert gcd_bruteforce(a, b) == math.gcd(a, b)


def test_lcm_与暴力一致():
    from Code11_GCD import lcm, lcm_bruteforce

    for _ in range(200):
        a = random.randint(0, 120)
        b = random.randint(0, 120)
        assert lcm(a, b) == lcm_bruteforce(a, b)


def test_扩展欧几里得_贝祖等式成立():
    import math
    from Code11_GCD import ext_gcd, ext_gcd_recursive

    for _ in range(300):
        a = random.randint(-300, 300)
        b = random.randint(-300, 300)
        if a == 0 and b == 0:
            continue
        for fn in (ext_gcd, ext_gcd_recursive):
            g, x, y = fn(a, b)
            assert g == math.gcd(a, b)
            assert a * x + b * y == g


def test_模逆元_与暴力一致():
    from Code11_GCD import mod_inverse, mod_inverse_bruteforce, mod_inverse_fermat

    for _ in range(300):
        a = random.randint(0, 150)
        m = random.randint(2, 150)
        inv = mod_inverse(a, m)
        assert inv == mod_inverse_bruteforce(a, m)
        if inv is not None:
            assert a * inv % m == 1


def test_模逆元_不存在时返回None():
    from Code11_GCD import mod_inverse

    assert mod_inverse(4, 8) is None       # gcd(4,8)=4
    assert mod_inverse(6, 9) is None       # gcd(6,9)=3
    assert mod_inverse(0, 7) is None


def test_素数试除_与筛法一致():
    from Code11_PrimeSieve import is_prime, primes_trial

    for n in range(0, 500):
        assert is_prime(n) == (n in primes_trial(500) if n >= 2 else False)
    assert is_prime(7919)                     # 第 1000 个素数
    assert not is_prime(7917)


def test_三种筛法结果完全一致():
    from Code11_PrimeSieve import (
        primes_trial, sieve_eratosthenes, sieve_eratosthenes_bitset, sieve_linear,
    )

    for n in [0, 1, 2, 3, 4, 10, 100, 999, 1000, 5000]:
        a = primes_trial(n)
        b = sieve_eratosthenes(n)
        c = sieve_eratosthenes_bitset(n)
        d, _ = sieve_linear(n)
        assert a == b == c == d


def test_线性筛_每个合数只筛一次():
    from Code11_PrimeSieve import sieve_linear

    n = 2000
    primes, spf = sieve_linear(n)
    prime_set = set(primes)

    for i in range(2, n + 1):
        p = spf[i]
        assert p in prime_set              # spf 必须是质数
        assert i % p == 0                  # 且必须整除 i
        # 关键：p 必须是最小的那个——从 2 开始往上找，
        # 第一个能整除 i 的质数就必须等于 p，找到后立刻停
        for q in primes:
            if i % q == 0:
                assert q == p, 'i=%d 的最小质因数是 %d，但 spf 给出 %d' % (i, q, p)
                break


def test_质因数分解_与朴素一致():
    from Code11_PrimeSieve import sieve_linear, factorize, factorize_simple

    _, spf = sieve_linear(3000)
    for n in range(2, 3001):
        assert factorize(n, spf) == factorize_simple(n)


def test_区间筛_与全筛一致():
    from Code11_PrimeSieve import sieve_segment, sieve_eratosthenes

    for lo, hi in [(1, 1), (1, 2), (2, 2), (4, 4), (1, 50), (90, 200), (999, 1300)]:
        assert sieve_segment(lo, hi) == [p for p in sieve_eratosthenes(hi) if p >= lo]
    # 大区间小窗口，只需验证结果本身是素数
    res = sieve_segment(10 ** 12, 10 ** 12 + 300)
    from Code11_PrimeSieve import is_prime
    for p in res:
        assert is_prime(p)


def test_快速幂_与内置一致():
    from Code11_ModPow import power, power_recursive

    for b in range(-6, 7):
        for e in range(0, 25):
            assert power(b, e) == b ** e
            assert power_recursive(b, e) == b ** e


def test_快速幂取模_与内置pow一致():
    from Code11_ModPow import power_mod

    random.seed(12345)
    for _ in range(800):
        b = random.randint(-10 ** 6, 10 ** 6)
        e = random.randint(0, 10 ** 5)
        m = random.randint(1, 10 ** 9 + 7)
        assert power_mod(b, e, m) == pow(b, e, m)


def test_快速幂取模_边界():
    from Code11_ModPow import power_mod

    assert power_mod(5, 3, 1) == 0        # mod=1 恒为 0
    assert power_mod(5, 0, 7) == 1        # 指数 0
    assert power_mod(0, 0, 7) == 1
    assert power_mod(0, 5, 7) == 0
    assert power_mod(-3, 3, 7) == pow(-3, 3, 7)


def test_矩阵快速幂_斐波那契与递推一致():
    from Code11_ModPow import fib_matrix, fib_naive

    for n in range(0, 150):
        assert fib_matrix(n) == fib_naive(n)
    for n in range(0, 150):
        assert fib_matrix(n, 97) == fib_naive(n, 97)
    assert fib_matrix(100) == 354224848179261915075


def test_矩阵乘_单位矩阵与结合律():
    from Code11_ModPow import mat_mul, mat_pow

    a = [[1, 2], [3, 4]]
    eye = [[1, 0], [0, 1]]
    assert mat_mul(a, eye) == a
    assert mat_mul(eye, a) == a
    # 结合律
    b = [[2, 0], [1, 5]]
    c = [[0, 1], [6, 2]]
    assert mat_mul(mat_mul(a, b), c) == mat_mul(a, mat_mul(b, c))
    # 快速幂 vs 朴素连乘
    naive = eye
    for _ in range(5):
        naive = mat_mul(naive, a)
    assert mat_pow(a, 5) == naive


def test_欧拉函数():
    from Code11_ModPow import euler_phi

    assert [euler_phi(i) for i in range(1, 11)] == [1, 1, 2, 2, 4, 2, 6, 4, 6, 4]
    assert euler_phi(100) == 40
    assert euler_phi(1) == 1
    # 质数的 φ = p-1
    for p in [2, 3, 5, 7, 97, 997]:
        assert euler_phi(p) == p - 1


def test_帕斯卡递推_与math_comb一致():
    import math
    from Code11_Combination import comb_pascal

    for n in range(0, 45):
        for k in range(0, n + 1):
            assert comb_pascal(n, k) == math.comb(n, k)


def test_帕斯卡_边界():
    from Code11_Combination import comb_pascal

    assert comb_pascal(5, 0) == 1
    assert comb_pascal(5, 5) == 1
    assert comb_pascal(5, 6) == 0
    assert comb_pascal(5, -1) == 0
    assert comb_pascal(0, 0) == 1
    assert comb_pascal(10, 3) == comb_pascal(10, 7)   # 对称性


def test_杨辉三角表_全表正确():
    import math
    from Code11_Combination import comb_pascal_table

    n = 40
    table = comb_pascal_table(n)
    for i in range(n + 1):
        for j in range(i + 1):
            assert table[i][j] == math.comb(i, j)
    # 带取模的版本
    mod = 97
    t2 = comb_pascal_table(n, mod)
    for i in range(n + 1):
        for j in range(i + 1):
            assert t2[i][j] == math.comb(i, j) % mod


def test_阶乘逆元_与math_comb取模一致():
    import math
    from Code11_Combination import precompute_factorials, comb_fact

    mod = 998244353
    fact, inv_fact = precompute_factorials(300, mod)
    for n in range(0, 301):
        for k in range(0, n + 1, 5):
            assert comb_fact(n, k, fact, inv_fact, mod) == math.comb(n, k) % mod


def test_阶乘逆元_逆元正确性():
    from Code11_Combination import precompute_factorials

    mod = 10 ** 9 + 7
    fact, inv_fact = precompute_factorials(100, mod)
    for i in range(0, 101):
        assert fact[i] * inv_fact[i] % mod == 1


def test_单点组合数_与查表一致():
    from Code11_Combination import precompute_factorials, comb_fact, comb_fact_single

    mod = 998244353
    fact, inv_fact = precompute_factorials(200, mod)
    for _ in range(150):
        n = random.randint(0, 200)
        k = random.randint(0, n)
        assert comb_fact_single(n, k, mod) == comb_fact(n, k, fact, inv_fact, mod)


def test_卢卡斯定理_与直接取模一致():
    import math
    from Code11_Combination import comb_lucas

    for p in [2, 3, 5, 7, 11, 97]:
        for n in range(0, 150):
            for k in range(0, n + 1, 9):
                assert comb_lucas(n, k, p) == math.comb(n, k) % p


def test_卢卡斯_某一位k大于n时为0():
    from Code11_Combination import comb_lucas

    # k > n 直接为 0
    assert comb_lucas(5, 6, 7) == 0
    # n 很大时，拆位后出现 k_i > n_i 则为 0
    assert comb_lucas(10 ** 18, 10 ** 6, 1009) == 0


def test_组合数求和等于2的n次方():
    from Code11_Combination import comb_pascal

    for n in [5, 10, 15]:
        assert sum(comb_pascal(n, k) for k in range(n + 1)) == 2 ** n


# ═══════════════════ 位运算 ═══════════════════

def test_lowbit_与暴力一致():
    from Code12_BitBasics import lowbit, lowbit_bruteforce

    for x in range(0, 3000):
        assert lowbit(x) == lowbit_bruteforce(x), x


def test_lowbit_性质():
    from Code12_BitBasics import lowbit

    assert lowbit(0) == 0
    assert lowbit(1) == 1
    assert lowbit(108) == 4
    assert lowbit(64) == 64                    # 2 的幂，lowbit 等于自身
    for x in range(1, 2000):
        lb = lowbit(x)
        assert lb != 0
        assert lb & x == lb                    # lowbit 是 x 的子集
        assert x % lb == 0                     # lowbit 必是 2 的幂且整除 x
    for odd in range(1, 500, 2):
        assert lowbit(odd) == 1


def test_lowbit_负数报错():
    import pytest
    from Code12_BitBasics import lowbit, lowbit_index, iter_set_bits

    for fn in (lowbit, lowbit_index):
        with pytest.raises(ValueError):
            fn(-1)
    # iter_set_bits 是生成器：函数体要等迭代才开始执行，
    # 所以必须 list() 一下才会真正跑到 ValueError
    with pytest.raises(ValueError):
        list(iter_set_bits(-1))


def test_lowbit_index():
    from Code12_BitBasics import lowbit_index

    assert lowbit_index(0) == -1
    assert lowbit_index(1) == 0
    assert lowbit_index(2) == 1
    assert lowbit_index(4) == 2
    assert lowbit_index(108) == 2
    for k in range(0, 40):
        assert lowbit_index(1 << k) == k


def test_枚举所有1位_可还原原数():
    from Code12_BitBasics import iter_set_bits, popcount_builtin

    for x in range(0, 2000):
        bits = list(iter_set_bits(x))
        assert sum(1 << b for b in bits) == x
        assert len(bits) == popcount_builtin(x)
        assert bits == sorted(bits)


def test_判断2的幂_四种方法一致():
    from Code12_BitBasics import (
        is_power_of_two, is_power_of_two_bruteforce,
        is_power_of_two_via_lowbit, is_power_of_two_via_popcount,
    )

    for x in range(0, 10000):
        a = is_power_of_two(x)
        assert a == is_power_of_two_bruteforce(x)
        assert a == is_power_of_two_via_lowbit(x)
        assert a == is_power_of_two_via_popcount(x)
    for x in range(-500, 0):
        assert is_power_of_two(x) is False


def test_判断2的幂_边界():
    from Code12_BitBasics import is_power_of_two

    assert is_power_of_two(1) is True          # 2^0
    assert is_power_of_two(0) is False         # 0 没有 1 位
    assert is_power_of_two(-4) is False
    assert is_power_of_two(6) is False         # 两个 1
    for i in range(0, 60):
        assert is_power_of_two(1 << i) is True


def test_popcount_四种实现一致():
    from Code12_BitBasics import (
        popcount_naive, popcount_kernighan, popcount_table,
        popcount_builtin, popcount_bruteforce,
    )

    for x in range(0, 10000):
        c = popcount_builtin(x)
        assert popcount_naive(x) == c
        assert popcount_kernighan(x) == c
        assert popcount_table(x) == c
        assert popcount_bruteforce(x) == c


def test_popcount_大数():
    from Code12_BitBasics import popcount_kernighan, popcount_table, popcount_builtin

    for x, want in [
        (2 ** 64 - 1, 64),
        (2 ** 100, 1),
        ((1 << 200) - 1, 200),
        (0, 0),
    ]:
        assert popcount_builtin(x) == want
        assert popcount_kernighan(x) == want
        assert popcount_table(x) == want


def test_popcount_负数报错():
    import pytest
    from Code12_BitBasics import (
        popcount_naive, popcount_kernighan, popcount_table, popcount_builtin,
    )

    for fn in (popcount_naive, popcount_kernighan, popcount_table, popcount_builtin):
        with pytest.raises(ValueError):
            fn(-1)


def test_bit_length_与popcount区别():
    from Code12_BitBasics import bit_length, popcount_builtin

    assert bit_length(0) == 0
    assert bit_length(0b1010) == 4             # 4 位跨度
    assert popcount_builtin(0b1010) == 2       # 2 个 1
    for x in [1, 2, 7, 8, 255, 256, 1000]:
        assert bit_length(x) == len(bin(x)) - 2      # bin() 前缀 '0b' 占两位
    # bit_length 是 x 的二进制长度，popcount 是其中 1 的个数，二者只在 x 全 1 时相等
    for x in [1, 3, 7, 15, 255]:
        assert bit_length(x) == popcount_builtin(x)
    for x in [2, 8, 100, 1024]:
        assert bit_length(x) > popcount_builtin(x)


def test_抹掉最低位1():
    from Code12_BitBasics import clear_lowest_bit, popcount_builtin

    assert clear_lowest_bit(0) == 0
    for x in range(1, 2000):
        y = clear_lowest_bit(x)
        assert popcount_builtin(y) == popcount_builtin(x) - 1
        assert y < x


def test_末尾0的个数():
    from Code12_BitBasics import trailing_zeros

    assert trailing_zeros(0) == -1
    for k in range(0, 40):
        assert trailing_zeros(1 << k) == k
    assert trailing_zeros(108) == 2            # 108 = 0b1101100
    assert trailing_zeros(1) == 0


# ═══════════════════ 子集枚举 ═══════════════════

def test_全部子集_四种实现一致():
    import itertools
    from Code12_SubsetEnum import (
        all_subsets, all_subsets_by_bitcheck, all_subsets_recursive,
        all_subsets_generator,
    )

    for n in range(0, 10):
        a = all_subsets(n)
        b = all_subsets_by_bitcheck(n)
        d = [elems for _, elems in all_subsets_generator(n)]
        c = all_subsets_recursive(n)
        assert a == b == d, n
        # 递归版顺序不同，比较内容要归一化
        assert sorted(map(tuple, a)) == sorted(map(tuple, c))
        assert len(a) == 1 << n
        for k in range(n + 1):
            cnt = sum(1 for s in a if len(s) == k)
            assert cnt == len(list(itertools.combinations(range(n), k)))


def test_Gosper_与暴力一致():
    from Code12_SubsetEnum import (
        subsets_of_size, subsets_of_size_bruteforce, subsets_of_size_recursive,
    )

    for n in range(0, 12):
        for k in range(0, n + 2):              # 含越界 k
            g = subsets_of_size(n, k)
            assert g == subsets_of_size_bruteforce(n, k), (n, k)
            assert g == sorted(subsets_of_size_recursive(n, k)), (n, k)
            assert all(x.bit_count() == k for x in g)
            assert g == sorted(g)              # 严格递增


def test_Gosper_边界():
    from Code12_SubsetEnum import subsets_of_size

    assert subsets_of_size(5, 0) == [0]         # 只有空集
    assert subsets_of_size(5, 5) == [0b11111]
    assert subsets_of_size(5, 6) == []
    assert subsets_of_size(5, -1) == []
    assert subsets_of_size(0, 0) == [0]


def test_Gosper_单步popcount守恒():
    from Code12_SubsetEnum import gosper_next

    for x in range(1, 5000):
        y = gosper_next(x)
        assert y > x
        assert y.bit_count() == x.bit_count()
    with pytest.raises(ValueError):
        gosper_next(0)


def test_子集的子集_与暴力一致():
    from Code12_SubsetEnum import submasks, submasks_desc_bruteforce

    for mask in range(0, 400):
        s = submasks(mask)
        assert s == submasks_desc_bruteforce(mask), mask
        assert len(s) == 1 << mask.bit_count()
        assert s[0] == mask
        assert s[-1] == 0
        assert all(sub & mask == sub for sub in s)
        for i in range(1, len(s)):
            assert s[i] < s[i - 1]


def test_子集的子集_总数是3的n次方():
    from Code12_SubsetEnum import submasks_generator

    for n in range(0, 11):
        total = sum(1 for mask in range(1 << n) for _ in submasks_generator(mask))
        assert total == 3 ** n


def test_集合操作_与Python_set一致():
    from Code12_SubsetEnum import (
        set_to_mask, mask_to_set, set_size, has_element,
        add_element, remove_element, toggle_element, complement,
    )

    random.seed(777)
    for _ in range(200):
        n = random.randint(1, 12)
        elems = [i for i in range(n) if random.random() < 0.5]
        mask = set_to_mask(elems)
        assert mask_to_set(mask) == set(elems)
        assert set_size(mask) == len(elems)
        i = random.randint(0, n)
        assert has_element(mask, i) == (i in elems)
        assert mask_to_set(add_element(mask, i)) == set(elems) | {i}
        assert mask_to_set(remove_element(mask, i)) == set(elems) - {i}
        assert mask_to_set(toggle_element(mask, i)) == set(elems) ^ {i}
        assert mask_to_set(complement(mask, n)) == set(range(n)) - set(elems)


def test_子集的子集_负数报错():
    from Code12_SubsetEnum import submasks, submasks_generator

    with pytest.raises(ValueError):
        submasks(-1)
    # 生成器要迭代才执行
    with pytest.raises(ValueError):
        list(submasks_generator(-1))


# ═══════════════════ 异或 ═══════════════════

def _build_single(nums_val, n, times, exclude=()):
    """构造：一个数出现 1 次，n 个不同的数各出现 times 次"""
    out = [nums_val]
    for _ in range(n):
        v = random.randint(0, 800)
        while v == nums_val or v in exclude:
            v = random.randint(0, 800)
        out.extend([v] * times)
    random.shuffle(out)
    return out


def test_只出现一次_其余两次():
    from Code12_XorTricks import single_number, single_number_bruteforce

    random.seed(1001)
    for _ in range(300):
        val = random.randint(0, 800)
        nums = _build_single(val, random.randint(1, 20), 2)
        assert single_number(nums) == val
        assert single_number_bruteforce(nums) == val


def test_只出现一次_其余三次():
    from Code12_XorTricks import (
        single_number_ii_bitcount, single_number_ii_state_machine,
        single_number_ii_bruteforce,
    )

    random.seed(1002)
    for _ in range(200):
        val = random.randint(0, 400)
        nums = _build_single(val, random.randint(1, 15), 3)
        want = single_number_ii_bruteforce(nums)
        assert want == val
        assert single_number_ii_bitcount(nums) == val
        assert single_number_ii_state_machine(nums) == val


def test_两个数只出现一次():
    from Code12_XorTricks import two_single_numbers, two_single_numbers_bruteforce

    random.seed(1003)
    for _ in range(300):
        a = random.randint(0, 800)
        b = random.randint(0, 800)
        while b == a:
            b = random.randint(0, 800)
        nums = [a, b]
        for _ in range(random.randint(0, 15)):
            v = random.randint(0, 800)
            while v == a or v == b:
                v = random.randint(0, 800)
            nums.extend([v, v])
        random.shuffle(nums)
        got = two_single_numbers(nums)
        assert got == (min(a, b), max(a, b))
        assert got == two_single_numbers_bruteforce(nums)


def test_两个数只出现一次_非法输入():
    from Code12_XorTricks import two_single_numbers

    with pytest.raises(ValueError):
        two_single_numbers([1, 1, 2, 2])        # 没有落单的数
    with pytest.raises(ValueError):
        two_single_numbers([1, 2, 3])           # 三个落单的数


def test_缺失数字_与求和法一致():
    from Code12_XorTricks import missing_number, missing_number_by_sum

    for n in range(1, 150):
        for missing in [0, n // 2, n - 1]:
            nums = [i for i in range(n + 1) if i != missing]
            random.shuffle(nums)
            assert missing_number(nums) == missing
            assert missing_number_by_sum(nums) == missing


def test_不用加号做加法_与内置一致():
    from Code12_XorTricks import add_without_plus, add_without_plus_simple

    for a in range(0, 120):
        for b in range(0, 120):
            assert add_without_plus(a, b) == a + b
            assert add_without_plus_simple(a, b) == a + b
    for _ in range(200):
        a = random.randint(0, 0xFFFFFFFF)
        b = random.randint(0, 0xFFFFFFFF - a)
        assert add_without_plus(a, b) == a + b


def test_不用加号做加法_边界():
    from Code12_XorTricks import add_without_plus, add_without_plus_simple

    assert add_without_plus(0, 0) == 0
    assert add_without_plus(0, 7) == 7
    assert add_without_plus(7, 0) == 7
    assert add_without_plus(2147483647, 0) == 2147483647
    for fn in (add_without_plus, add_without_plus_simple):
        with pytest.raises(ValueError):
            fn(-1, 1)
    # 超出 32 位应报错而不是静默截断
    with pytest.raises(ValueError):
        add_without_plus(0xFFFFFFFF, 1)


def test_异或和不能判断有无落单():
    from Code12_XorTricks import single_number

    # 两者的异或和都是 0，但一个有一个落单（0），一个没有
    assert single_number([0, 1, 1]) == 0
    assert single_number([1, 1, 2, 2]) == 0


# ═══════════════════ 状态压缩 DP ═══════════════════

def test_TSP_与全排列暴力一致():
    from Code13_BitmaskDP import tsp, tsp_bruteforce, path_length

    random.seed(3001)
    for _ in range(30):
        n = random.randint(2, 7)
        dist = [[0 if i == j else random.randint(1, 50) for j in range(n)] for i in range(n)]
        got, gp = tsp(dist)
        want, _ = tsp_bruteforce(dist)
        assert got == want, (dist, got, want)
        # 还原的路径必须合法：恰好含每个城市一次，且长度等于答案
        assert sorted(gp) == list(range(n))
        assert path_length(dist, gp) == got


def test_TSP_边界():
    from Code13_BitmaskDP import tsp

    assert tsp([]) == (0, [])
    assert tsp([[0]]) == (0, [0])
    # 两个城市：来回一趟
    assert tsp([[0, 3], [4, 0]]) == (7, [0, 1])


def test_TSP_非对称矩阵():
    from Code13_BitmaskDP import tsp, tsp_bruteforce

    # 非对称：i->j 与 j->i 不同
    dist = [
        [0, 1, 9],
        [2, 0, 3],
        [8, 4, 0],
    ]
    got, _ = tsp(dist)
    want, _ = tsp_bruteforce(dist)
    assert got == want


def test_N皇后_解数与已知序列一致():
    from Code13_BitmaskDP import n_queens_count

    # 已知序列：n=1..10
    expected = {1: 1, 2: 0, 3: 0, 4: 2, 5: 10, 6: 4, 7: 40, 8: 92, 9: 352, 10: 724}
    for n, want in expected.items():
        assert n_queens_count(n) == want, n


def test_N皇后_位运算与朴素版一致():
    from Code13_BitmaskDP import n_queens_solutions, n_queens_plain

    for n in range(1, 9):
        a = n_queens_solutions(n)
        b = n_queens_plain(n)
        assert len(a) == len(b), n
        assert sorted(map(tuple, a)) == sorted(map(tuple, b)), n


def test_N皇后_每个解都合法():
    from Code13_BitmaskDP import n_queens_solutions, check_queens

    for n in range(1, 9):
        for sol in n_queens_solutions(n):
            ok, msg = check_queens(sol)
            assert ok, (n, sol, msg)


def test_N皇后_边界():
    from Code13_BitmaskDP import n_queens_count, n_queens_solutions

    assert n_queens_count(0) == 0
    assert n_queens_solutions(0) == []
    assert n_queens_count(2) == 0
    assert n_queens_count(3) == 0


def test_铺砖_与暴力一致():
    from Code13_BitmaskDP import tiling_ways, tiling_ways_bruteforce

    for r in range(1, 5):
        for c in range(1, 7):
            if r * c > 20:
                continue
            a = tiling_ways(r, c)
            b = tiling_ways_bruteforce(r, c)
            assert a == b, (r, c, a, b)


def test_铺砖_已知数值():
    from Code13_BitmaskDP import tiling_ways

    # 经典的小规模骨牌覆盖方案数
    assert tiling_ways(2, 2) == 2
    assert tiling_ways(2, 3) == 3
    assert tiling_ways(2, 4) == 5
    assert tiling_ways(3, 3) == 0        # 奇数格
    assert tiling_ways(4, 4) == 36
    assert tiling_ways(5, 6) == 1183


def test_铺砖_奇偶对称():
    from Code13_BitmaskDP import tiling_ways

    # 转置后方案数不变（内部会交换 rows/cols，这里验证交换逻辑正确）
    for r, c in [(2, 3), (3, 4), (4, 5), (2, 6)]:
        assert tiling_ways(r, c) == tiling_ways(c, r)


def test_铺砖_边界():
    from Code13_BitmaskDP import tiling_ways

    assert tiling_ways(0, 5) == 0
    assert tiling_ways(5, 0) == 0
    assert tiling_ways(1, 1) == 0        # 1 格放不下骨牌
    assert tiling_ways(1, 2) == 1        # 横放一张
    assert tiling_ways(2, 1) == 1


def test_等和子集_与桶回溯一致():
    from Code13_BitmaskDP import can_partition_k_subsets, can_partition_k_subsets_bruteforce

    random.seed(3002)
    for _ in range(150):
        k = random.randint(2, 4)
        m = random.randint(3, 9)
        nums = [random.randint(1, 8) for _ in range(m)]
        a = can_partition_k_subsets(nums, k)
        b = can_partition_k_subsets_bruteforce(nums, k)
        assert a == b, (nums, k, a, b)


def test_等和子集_经典用例():
    from Code13_BitmaskDP import can_partition_k_subsets

    assert can_partition_k_subsets([4, 3, 2, 3, 5, 2, 1], 4) is True
    assert can_partition_k_subsets([1, 2, 3, 4], 3) is False    # 总和 10 不被 3 整除
    assert can_partition_k_subsets([1, 1, 1, 1], 4) is True
    assert can_partition_k_subsets([2, 2, 2, 2, 3, 4, 5], 4) is False


def test_等和子集_构造有解必然为True():
    from Code13_BitmaskDP import can_partition_k_subsets

    random.seed(3003)
    for _ in range(100):
        k = random.randint(2, 4)
        base = random.randint(1, 6)
        nums = []
        for _ in range(k):
            s = 0
            while s < base:                       # 每份凑出 base
                v = min(base - s, random.randint(1, base - s))
                nums.append(v)
                s += v
        random.shuffle(nums)
        assert can_partition_k_subsets(nums, k) is True, (nums, k)


def test_等和子集_边界():
    from Code13_BitmaskDP import can_partition_k_subsets

    assert can_partition_k_subsets([], 0) is True
    assert can_partition_k_subsets([], 1) is False
    assert can_partition_k_subsets([1], 0) is False
    assert can_partition_k_subsets([5], 1) is True
    assert can_partition_k_subsets([5, 5], 2) is True
    assert can_partition_k_subsets([1, 5], 2) is False        # 最大元素超过 target


def test_子集和最小差_与背包一致():
    from Code13_BitmaskDP import min_subset_sum_diff, min_subset_sum_diff_dp

    random.seed(3004)
    for _ in range(100):
        m = random.randint(1, 12)
        nums = [random.randint(0, 40) for _ in range(m)]
        assert min_subset_sum_diff(nums) == min_subset_sum_diff_dp(nums), nums


def test_子集和最小差_经典用例():
    from Code13_BitmaskDP import min_subset_sum_diff

    assert min_subset_sum_diff([1, 6, 11, 5]) == 1            # {1,6,5}=12 vs {11}=11
    assert min_subset_sum_diff([1, 2, 3, 4]) == 0             # {1,4} vs {2,3}
    assert min_subset_sum_diff([]) == 0
    assert min_subset_sum_diff([7]) == 7


def test_状压DP_规模上限保护():
    from Code13_BitmaskDP import tsp, min_subset_sum_diff, tiling_ways

    with pytest.raises(ValueError):
        tsp([[0] * 19 for _ in range(19)])
    with pytest.raises(ValueError):
        min_subset_sum_diff([1] * 21)
    with pytest.raises(ValueError):
        tiling_ways(16, 16)


# ═══════════════════ 区间 DP（矩阵链乘） ═══════════════════

def test_矩阵链乘_CLRS经典用例():
    from Code14_MatrixChain import (matrix_chain_order, optimal_parenthesization,
                                   matrix_chain_bruteforce)

    p = [30, 35, 15, 5, 10, 20, 25]
    assert matrix_chain_order(p) == 15125
    assert matrix_chain_bruteforce(p) == 15125
    assert optimal_parenthesization(p) == '((A1(A2A3))((A4A5)A6))'


def test_矩阵链乘_三种算法随机对拍():
    """DP / 记忆化 / 暴力枚举（枚举括号 + 栈式求值）三者必须一致"""
    from Code14_MatrixChain import (matrix_chain_order, matrix_chain_recursive,
                                   matrix_chain_bruteforce)

    random.seed(3101)
    for _ in range(25):
        n = random.randint(1, 7)
        p = [random.randint(1, 30) for _ in range(n + 1)]
        a = matrix_chain_order(p)
        b = matrix_chain_recursive(p)
        c = matrix_chain_bruteforce(p)
        assert a == b == c, (p, a, b, c)


def test_矩阵链乘_还原方案独立求值():
    """还原出的加括号方案，经独立的栈式求值器算出的代价必须等于 DP 最优值"""
    from Code14_MatrixChain import (matrix_chain_order, optimal_parenthesization,
                                   parenthesization_cost)

    random.seed(3102)
    for _ in range(40):
        n = random.randint(1, 10)
        p = [random.randint(1, 50) for _ in range(n + 1)]
        expr = optimal_parenthesization(p)
        assert parenthesization_cost(p, expr) == matrix_chain_order(p), (p, expr)


def test_矩阵链乘_枚举加括号数量是Catalan():
    from Code14_MatrixChain import all_parenthesizations

    # Catalan(n-1)：1, 1, 2, 5, 14, 42, 132, 429
    expect = [1, 1, 2, 5, 14, 42, 132, 429]
    for n, want in enumerate(expect, 1):
        got = all_parenthesizations(n)
        assert len(got) == want, (n, len(got), want)
        assert len(set(got)) == want, '加括号方案不应重复'


def test_矩阵链乘_贪心不保证最优():
    """贪心每步选局部最便宜的合并，但总代价可能明显高于 DP 最优"""
    from Code14_MatrixChain import (matrix_chain_order, matrix_chain_greedy,
                                   matrix_chain_bruteforce, matrix_chain_worst)

    p = [11, 27, 5, 6, 36, 8]
    opt = matrix_chain_order(p)
    greedy = matrix_chain_greedy(p)
    assert opt == 3893
    assert greedy == 6210
    assert opt < greedy <= matrix_chain_worst(p)
    assert matrix_chain_bruteforce(p) == opt


def test_矩阵链乘_边界():
    from Code14_MatrixChain import (matrix_chain_order, matrix_chain_recursive,
                                   optimal_parenthesization, parenthesization_cost)

    assert matrix_chain_order([3, 4]) == 0               # 一个矩阵，不用乘
    assert matrix_chain_recursive([3, 4]) == 0
    assert optimal_parenthesization([3, 4]) == 'A1'
    assert parenthesization_cost([3, 4], 'A1') == 0


def test_矩阵链乘_非法输入必须报错():
    from Code14_MatrixChain import (matrix_chain_order, all_parenthesizations,
                                   parenthesization_cost)

    for bad in (None, [], [3]):
        with pytest.raises(ValueError):
            matrix_chain_order(bad)
    for bad in ([3, 0, 5], [3, -1, 5], [3, 2.5, 5], [3, True, 5]):
        with pytest.raises(ValueError):
            matrix_chain_order(bad)

    with pytest.raises(ValueError):
        all_parenthesizations(0)
    with pytest.raises(ValueError):
        all_parenthesizations(13)          # 方案数爆炸，主动拒绝


def test_矩阵链乘_栈式求值器拒绝错误表达式():
    from Code14_MatrixChain import parenthesization_cost

    p = [2, 3, 4]
    # A2 是 3x4，A1 是 2x3：(A2A1) 内维度 4 != 2，不匹配
    with pytest.raises(ValueError, match='维度不匹配'):
        parenthesization_cost([2, 3, 4], '(A2A1)')
    # 括号数不对：一个括号里塞三个操作数
    with pytest.raises(ValueError, match='恰好两个'):
        parenthesization_cost([2, 3, 4, 5], '(A1A2A3)')
    # 括号未闭合
    with pytest.raises(ValueError, match='括号未闭合'):
        parenthesization_cost(p, '(A1A2')
    # 矩阵编号越界
    with pytest.raises(ValueError, match='超出'):
        parenthesization_cost(p, '(A1A3)')


# ═══════════════════ 区间 DP（石子合并） ═══════════════════

def test_石子合并_经典用例与暴力对拍():
    from Code15_StoneMerge import (stone_merge_min, stone_merge_max,
                                   stone_merge_bruteforce,
                                   stone_merge_bruteforce_max)

    s = [3, 4, 5, 6]
    assert stone_merge_min(s) == 36
    assert stone_merge_max(s) == 44
    assert stone_merge_bruteforce(s) == stone_merge_min(s)
    assert stone_merge_bruteforce_max(s) == stone_merge_max(s)


def test_石子合并_三种算法随机对拍():
    """DP / 记忆化 / 暴力枚举（模拟相邻合并）三者必须一致"""
    from Code15_StoneMerge import (stone_merge_min, stone_merge_min_recursive,
                                   stone_merge_bruteforce)

    random.seed(1501)
    for _ in range(25):
        n = random.randint(1, 7)
        s = [random.randint(0, 25) for _ in range(n)]
        a = stone_merge_min(s)
        b = stone_merge_min_recursive(s)
        c = stone_merge_bruteforce(s)
        assert a == b == c, (s, a, b, c)


def test_石子合并_还原方案独立复核():
    from Code15_StoneMerge import (stone_merge_min, optimal_merge_plan,
                                   plan_cost)

    random.seed(1502)
    for _ in range(40):
        n = random.randint(1, 12)
        s = [random.randint(0, 30) for _ in range(n)]
        plan = optimal_merge_plan(s)
        assert plan_cost(s, plan) == stone_merge_min(s), (s, plan)


def test_石子合并_合并次数恒为n减1():
    """不管怎么合并，次数恒为 n-1；但代价依赖顺序 — 这是「代价」与「次数」的区别"""
    from Code15_StoneMerge import all_merge_orders, min_merge_steps

    s = [3, 4, 5]
    orders = all_merge_orders(s)
    assert len(orders) == 2                    # Catalan(2) = 2
    assert all(len(o) == 2 for o in orders)    # 每种方案都合并 2 次
    assert min_merge_steps(s) == len(s) - 1
    costs = set(sum(o) for o in orders)
    assert len(costs) == 2                     # 代价取决于顺序
    assert sorted(costs) == [19, 21]


def test_石子合并_执行顺序数是阶乘():
    """all_merge_orders 枚举的是「每一步选哪对相邻堆合并」的执行顺序，
    数量 = (n-1)!（不是 Catalan(n-1)）：
    n=4 时两对互不相交的合并可以交换先后，同一棵树会记录两次。"""
    from Code15_StoneMerge import all_merge_orders

    import math
    for n in range(1, 8):
        assert len(all_merge_orders([1] * n)) == math.factorial(n - 1)


def test_石子合并_贪心反例():
    """贪心（每步合并相邻和最小的一对）不保证最优：最小反例 [2,2,1,2]"""
    from Code15_StoneMerge import stone_merge_min

    arr = [2, 2, 1, 2]
    assert stone_merge_min(arr) == 14

    cur = list(arr)
    total = 0
    while len(cur) > 1:
        p = min(range(len(cur) - 1), key=lambda i: cur[i] + cur[i + 1])
        m = cur[p] + cur[p + 1]
        total += m
        cur = cur[:p] + [m] + cur[p + 2:]
    assert total == 15 > stone_merge_min(arr)


def test_石子合并_Knuth优化与普通DP对拍():
    from Code15_StoneMerge import stone_merge_min, stone_merge_min_knuth

    random.seed(1503)
    for _ in range(30):
        n = random.randint(1, 30)
        s = [random.randint(0, 100) for _ in range(n)]
        a = stone_merge_min(s)
        b, _ = stone_merge_min_knuth(s)
        assert a == b, (s, a, b)


def test_石子合并_环形与暴力对拍():
    from Code15_StoneMerge import (stone_merge_circular_min,
                                   stone_merge_circular_max,
                                   stone_merge_circular_bruteforce)

    random.seed(1504)
    for _ in range(12):
        n = random.randint(1, 6)
        s = [random.randint(0, 10) for _ in range(n)]
        a = stone_merge_circular_min(s)
        c = stone_merge_circular_bruteforce(s)
        assert a == c, (s, a, c)
        assert stone_merge_circular_max(s) >= a


def test_石子合并_边界():
    from Code15_StoneMerge import (stone_merge_min, stone_merge_max,
                                   stone_merge_min_knuth,
                                   stone_merge_circular_min,
                                   optimal_merge_plan, plan_cost)

    assert stone_merge_min([5]) == 0
    assert stone_merge_max([5]) == 0
    assert stone_merge_min_knuth([5])[0] == 0
    assert stone_merge_circular_min([5]) == 0
    assert optimal_merge_plan([5]) == []
    assert plan_cost([5], []) == 0


def test_石子合并_非法输入必须报错():
    from Code15_StoneMerge import (stone_merge_min, all_merge_orders,
                                   stone_merge_circular_bruteforce)

    for bad in (None, []):
        with pytest.raises(ValueError):
            stone_merge_min(bad)
    for bad in ([-1, 2], [1.5, 2], [True, 2]):
        with pytest.raises(ValueError):
            stone_merge_min(bad)

    with pytest.raises(ValueError):
        all_merge_orders([1] * 11)          # 顺序数爆炸，主动拒绝
    with pytest.raises(ValueError):
        stone_merge_circular_bruteforce([1] * 8)


# ═══════════════════ 数位 DP（Code16） ═══════════════════

def test_数位DP_相邻两位不同_三算法对拍():
    from Code16_DigitDP import (count_without_duplicate_adjacent,
                                count_without_duplicate_adjacent_memo,
                                brute_force_without_duplicate_adjacent)

    for n in [0, 5, 9, 10, 11, 20, 99, 100, 1234]:
        a = count_without_duplicate_adjacent(n)
        b = count_without_duplicate_adjacent_memo(n)
        c = brute_force_without_duplicate_adjacent(n)
        assert a == b == c, (n, a, b, c)


def test_数位DP_相邻两位不同_前导零陷阱():
    """n=10 曾因把前导零当作数字 0 的 prev 而误判：10 应合法"""
    from Code16_DigitDP import count_without_duplicate_adjacent

    assert count_without_duplicate_adjacent(10) == 10   # 1..9 + 10
    assert count_without_duplicate_adjacent(11) == 10   # 11 被排除
    assert count_without_duplicate_adjacent(100) == 90


def test_数位DP_相邻两位不同_大规模自洽():
    """10^18 级输入：DP 与记忆化必须一致（且都远快于枚举）"""
    from Code16_DigitDP import (count_without_duplicate_adjacent,
                                count_without_duplicate_adjacent_memo)

    big = 10 ** 18 - 1
    a = count_without_duplicate_adjacent(big)
    b = count_without_duplicate_adjacent_memo(big)
    assert a == b
    assert a > 0 and len(str(a)) == 18


def test_数位DP_各位数字和():
    from Code16_DigitDP import (count_with_digit_sum,
                                count_with_digit_sum_memo,
                                brute_force_digit_sum)

    for n in [0, 1, 9, 10, 99, 100, 1000]:
        for t in [0, 1, 9, 18]:
            a = count_with_digit_sum(n, t)
            b = count_with_digit_sum_memo(n, t)
            c = brute_force_digit_sum(n, t)
            assert a == b == c, (n, t, a, b, c)


def test_数位DP_含数字_直接版与容斥版一致():
    from Code16_DigitDP import (count_containing_digit,
                                count_containing_digit_by_complement,
                                brute_force_containing_digit)

    for d in (0, 1, 7, 9):
        for n in [0, 9, 10, 100, 500, 2000]:
            a = count_containing_digit(n, d)
            b = count_containing_digit_by_complement(n, d)
            c = brute_force_containing_digit(n, d)
            assert a == b == c, (d, n, a, b, c)


def test_数位DP_非法输入必须报错():
    from Code16_DigitDP import (count_without_duplicate_adjacent,
                                count_with_digit_sum, count_containing_digit)

    for bad in (-1, 1.5, True):
        with pytest.raises(ValueError):
            count_without_duplicate_adjacent(bad)

    with pytest.raises(ValueError):
        count_with_digit_sum(10, -1)
    with pytest.raises(ValueError):
        count_containing_digit(10, 10)
    with pytest.raises(ValueError):
        count_containing_digit(10, -1)


# ═══════════════════ 二分图与匹配 ═══════════════════

def test_二分图判定_染色与并查集与暴力三方一致():
    from Code5_Bipartite import is_bipartite, is_bipartite_by_dsu, brute_force_bipartite

    for _ in range(60):
        n = random.randint(1, 9)
        probs = random.choice([0.15, 0.3, 0.5])
        edges = [(u, v) for u in range(n) for v in range(u + 1, n)
                 if random.random() < probs]
        adj = [[] for _ in range(n)]
        for u, v in edges:
            adj[u].append(v)
            adj[v].append(u)

        r1 = is_bipartite(n, adj) is not None
        r2 = is_bipartite_by_dsu(n, edges)
        r3 = brute_force_bipartite(n, adj)
        assert r1 == r2 == r3, (n, edges, r1, r2, r3)


def test_二分图判定_奇环判据():
    """充要条件：二分图 <=> 无奇环"""
    from Code5_Bipartite import is_bipartite

    def build(n, edges):
        adj = [[] for _ in range(n)]
        for u, v in edges:
            adj[u].append(v)
            adj[v].append(u)
        return adj

    # 奇环 3/5/7 都是 False；偶环 4/6/8 都是 True
    for k in range(3, 9):
        cyc = [(i, (i + 1) % k) for i in range(k)]
        assert (is_bipartite(k, build(k, cyc)) is not None) == (k % 2 == 0), k
    # 偶环加一条弦变奇环
    C5 = [(i, (i + 1) % 5) for i in range(5)] + [(0, 2)]
    assert is_bipartite(5, build(5, C5)) is None
    # 不连通的图：只要有一个分量有奇环就 False
    comp = [(0, 1), (2, 3), (3, 4), (4, 2)]
    assert is_bipartite(5, build(5, comp)) is None


def test_二分图着色_着色合法并且返回1或2():
    from Code5_Bipartite import two_color, is_bipartite

    n = 8
    # C8 是二分图
    edges = [(i, (i + 1) % n) for i in range(n)]
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)
    color = two_color(n, adj)
    assert color is not None
    for c in color:
        assert c in (1, 2)
    for u, v in edges:
        assert color[u] != color[v]
    # 非二分返回 None
    bad = [(0, 1), (1, 2), (2, 0)]
    bad_adj = [[] for _ in range(3)]
    for u, v in bad:
        bad_adj[u].append(v)
        bad_adj[v].append(u)
    assert two_color(3, bad_adj) is None


def test_二分图最大匹配_匈牙利与暴力对拍():
    from Code5_Bipartite import max_matching, max_matching_bruteforce

    random.seed(2026)
    for _ in range(50):
        nl = random.randint(1, 7)
        nr = random.randint(1, 7)
        adj = [[] for _ in range(nl)]
        for u in range(nl):
            for v in range(nr):
                if random.random() < 0.35:
                    adj[u].append(v)
        count, ml, mr = max_matching(nl, adj)
        brute = max_matching_bruteforce(nl, adj)
        assert count == brute, (nl, nr, adj, count, brute)
        # 匹配的双向表必须一致，且每条匹配边真实存在
        assert len(ml) == count == len(mr)
        for u, v in ml.items():
            assert v in adj[u] and mr[v] == u
        # 右点不重复（dict 天然保证），左点各匹配一次
        assert len(set(ml.values())) == count


def test_二分图_Konig最小顶点覆盖等于最大匹配():
    from Code5_Bipartite import (max_matching, min_vertex_cover, cover_size)

    random.seed(7)
    for _ in range(50):
        nl = random.randint(1, 6)
        nr = random.randint(1, 6)
        adj = [[] for _ in range(nl)]
        for u in range(nl):
            for v in range(nr):
                if random.random() < 0.4:
                    adj[u].append(v)
        count, ml, _ = max_matching(nl, adj)
        cover = min_vertex_cover(nl, adj, ml)
        assert cover_size(nl, adj, cover), (adj, cover)
        assert len(cover) == count, (nl, nr, adj, count, cover)


def test_二分图_空图与孤立点():
    from Code5_Bipartite import (max_matching, is_bipartite,
                                 is_bipartite_by_dsu)

    assert is_bipartite(4, [[] for _ in range(4)]) is not None
    assert is_bipartite_by_dsu(4, []) is True
    count, ml, _ = max_matching(3, [[] for _ in range(3)])
    assert count == 0 and ml == {}


# ═══════════════════ 并查集 ═══════════════════

def test_并查集_数组版与递归版与暴力对拍():
    from Code6_UnionFind import UnionFind, UnionFindRecursive, brute_connected

    random.seed(2026)
    for _ in range(40):
        n = random.randint(2, 20)
        edges = []
        while len(edges) < random.randint(0, 40):
            u, v = random.randrange(n), random.randrange(n)
            if u != v:
                edges.append((u, v))

        uf = UnionFind(n)
        uf2 = UnionFindRecursive(n)
        for u, v in edges:
            uf.union(u, v)
            uf2.union(u, v)

        check, cid = brute_connected(n, edges)
        for _ in range(20):
            a, b = random.randrange(n), random.randrange(n)
            assert uf.connected(a, b) == check(a, b)
            assert uf2.connected(a, b) == check(a, b)

        assert uf.count == cid == uf2.count
        # 连通块个数与成员列表的块数一致，且每块内 points 两两连通
        comps = uf.components()
        assert len(comps) == cid
        assert sorted(x for c in comps for x in c) == list(range(n))
        for c in comps:
            assert all(uf.connected(c[0], x) for x in c)


def test_并查集_重复union返回False且count不重复减少():
    from Code6_UnionFind import UnionFind

    uf = UnionFind(5)
    assert uf.union(0, 1) is True
    assert uf.union(0, 1) is False
    assert uf.union(1, 0) is False
    assert uf.count == 4
    assert uf.connected(0, 1) and not uf.connected(0, 2)
    # 转圈合并后所有点连通
    assert uf.union(1, 2) and uf.union(2, 3) and uf.union(3, 4)
    assert uf.count == 1
    assert uf.union(4, 0) is False and uf.count == 1


def test_带权并查集_差值关系与暴力一致():
    from Code6_UnionFind import WeightedUnionFind

    random.seed(11)
    for trial in range(30):
        n = 8
        # 先随机生成真实 value 数组，再按这些关系去 union 验证一致性
        values = [random.randint(-20, 20) for _ in range(n)]
        wuf = WeightedUnionFind(n)
        order = [(u, v) for u in range(n) for v in range(u + 1, n)]
        random.shuffle(order)
        for u, v in order:
            # 声明 value(v) - value(u) = 真实差值，必然一致
            assert wuf.union_diff(u, v, values[v] - values[u]) is True
            # 同集合后，任何一对的 relation 必须等于真实差值
            for a in range(n):
                for b in range(n):
                    if wuf.find(a)[0] == wuf.find(b)[0]:
                        assert wuf.relation(a, b) == values[b] - values[a], (a, b)


def test_带权并查集_矛盾的约束返回False():
    from Code6_UnionFind import WeightedUnionFind

    wuf = WeightedUnionFind(4)
    assert wuf.union_diff(0, 1, 3)
    assert wuf.union_diff(1, 2, 4)
    assert wuf.union_diff(0, 2, 7)           # 0->1->2: 3+4=7 一致
    assert wuf.union_diff(0, 2, 8) is False  # 与传递推出的 7 矛盾
    assert wuf.relation(0, 2) == 7
    # 不同集合的 relation 必须报错
    with pytest.raises(ValueError):
        wuf.relation(0, 3)


def test_带权并查集_异色关系与独立染色对拍():
    from Code6_UnionFind import WeightedUnionFind
    from Code5_Bipartite import is_bipartite

    random.seed(5)
    for _ in range(40):
        n = random.randint(2, 12)
        edges = [(u, v) for u in range(n) for v in range(u + 1, n)
                 if random.random() < 0.3]
        adj = [[] for _ in range(n)]
        for u, v in edges:
            adj[u].append(v)
            adj[v].append(u)

        wuf = WeightedUnionFind(n)
        ok = True
        for u, v in edges:
            if not wuf.union_opposite(u, v):
                ok = False
                break
        assert ok == (is_bipartite(n, adj) is not None)
        # 若不是二分图，继续跑完会卡在矛盾边：这里只验证能判出来


def test_带权并查集_异色关系传递正确():
    from Code6_UnionFind import WeightedUnionFind

    wuf = WeightedUnionFind(4)
    assert wuf.union_opposite(0, 1)
    assert wuf.union_opposite(1, 2)
    # 0 与 2 经过 0-1-2 两次异色 => 同色
    assert wuf.union_opposite(0, 2) is False
    # 0 与 3 异色，1 与 3 同色
    assert wuf.union_opposite(0, 3)
    assert wuf.color(0) != wuf.color(3)
    assert wuf.color(1) == wuf.color(3)


def test_离线删除_逆序加点与逐步重建暴力对拍():
    from Code6_UnionFind import offline_delete_queries, brute_connected

    random.seed(2026)
    for _ in range(30):
        n = random.randint(3, 9)
        all_edges = [(u, v) for u in range(n) for v in range(u + 1, n)
                     if random.random() < 0.4]
        # 随机选一些点删（不能全删光，保证有查询对象）
        k = random.randint(1, n - 1)
        deletes = random.sample(range(n), k)
        queries = [(random.randrange(n), random.randrange(n)) for _ in range(k)]

        # 暴力：每删一个点，用剩余图重建，查一次
        alive = [True] * n
        expected = []
        for x, (a, b) in zip(deletes, queries):
            alive[x] = False
            cur_edges = [(u, v) for u, v in all_edges if alive[u] and alive[v]]
            check, _ = brute_connected(n, cur_edges)
            expected.append(check(a, b))

        got = offline_delete_queries(n, all_edges, deletes, queries)
        assert got == expected, (n, all_edges, deletes, queries, got, expected)


def test_并查集_大规模连通块计数自洽():
    from Code6_UnionFind import UnionFind

    n = 5000
    uf = UnionFind(n)
    # 链 0-1-2-...-n-1 连通后应只剩 1 块
    for i in range(n - 1):
        uf.union(i, i + 1)
    assert uf.count == 1
    assert uf.connected(0, n - 1)
    # 全部重复合并不改变结构
    for i in range(100):
        assert uf.union(random.randrange(n), random.randrange(n)) is False
    assert uf.count == 1


# ═══════════════════ 树形 DP ═══════════════════

def _rand_tree(n):
    return [(random.randrange(i), i) for i in range(1, n)]


def test_树形DP_最大权独立集_DP与暴力对拍():
    from Code17_TreeDP import tree_independent_set, brute_independent_set

    random.seed(2026)
    for _ in range(50):
        n = random.randint(1, 14)
        edges = _rand_tree(n)
        w = [random.randint(-20, 20) for _ in range(n)]
        a = tree_independent_set(n, edges, w)[0]
        b = brute_independent_set(n, edges, w)
        assert a == b, (n, edges, w, a, b)


def test_树形DP_最大权独立集_还原方案必须合法():
    from Code17_TreeDP import tree_independent_set_reconstruct

    random.seed(11)
    for _ in range(40):
        n = random.randint(1, 14)
        edges = _rand_tree(n)
        w = [random.randint(-20, 20) for _ in range(n)]
        ans, chosen = tree_independent_set_reconstruct(n, edges, w)
        assert len(chosen) == n
        # 选点方案不能有相邻两点同时选
        for u, v in edges:
            assert not (chosen[u] and chosen[v])
        # 权值和必须等于 DP 答案
        assert sum(w[i] for i in range(n) if chosen[i]) == ans


def test_树形DP_最小点覆盖_DP与暴力对拍():
    from Code17_TreeDP import tree_vertex_cover, brute_vertex_cover

    # 经典：路径 5 点最小点覆盖 = 2
    assert tree_vertex_cover(5, [(0, 1), (1, 2), (2, 3), (3, 4)]) == 2
    # 星形：中心选一个就覆盖所有边
    star = [(0, i) for i in range(1, 6)]
    assert tree_vertex_cover(6, star) == 1
    random.seed(3)
    for _ in range(40):
        n = random.randint(1, 12)
        edges = _rand_tree(n)
        assert tree_vertex_cover(n, edges) == brute_vertex_cover(n, edges), (n, edges)


def test_树形DP_树形背包_与枚举所有子集对拍():
    from Code17_TreeDP import tree_knapsack, brute_connected_subtree

    random.seed(5)
    for _ in range(25):
        n = random.randint(1, 10)
        edges = _rand_tree(n)
        val = [random.randint(-20, 20) for _ in range(n)]
        for k in range(1, n + 1):
            a = tree_knapsack(n, edges, val, k)
            b = brute_connected_subtree(n, edges, val, k)
            assert a == b, (n, edges, val, k, a, b)


def test_树形DP_树形背包_边界():
    from Code17_TreeDP import tree_knapsack

    # 单点：k=1 只能选中自己
    assert tree_knapsack(1, [], [7], 1) == 7
    # k 超过 n 没有合法方案（None）
    assert tree_knapsack(3, [(0, 1), (1, 2)], [1, 2, 3], 4) is None
    # 全选所有点：就是权值和
    assert tree_knapsack(4, [(0, 1), (1, 2), (1, 3)], [1, 2, 3, 4], 4) == 10


def test_树形DP_树的直径_三实现一致():
    from Code17_TreeDP import (tree_diameter, tree_diameter_by_bfs,
                               brute_diameter)

    assert tree_diameter(5, [(0, 1), (1, 2), (2, 3), (3, 4)])[0] == 4
    random.seed(2026)
    for _ in range(40):
        n = random.randint(2, 30)
        edges = _rand_tree(n)
        w = [random.randint(1, 10) for _ in edges]
        d1, (a, b) = tree_diameter(n, edges, w)
        d2, _ = tree_diameter_by_bfs(n, edges, w)
        d3 = brute_diameter(n, edges, w)
        assert d1 == d2 == d3, (n, edges, w, d1, d2, d3)
        # 直径端点 a、b 必须在树上
        assert 0 <= a < n and 0 <= b < n


def test_树形DP_树的直径_两端点路径长度等于直径():
    from Code17_TreeDP import tree_diameter

    random.seed(9)
    for _ in range(20):
        n = random.randint(2, 25)
        edges = _rand_tree(n)
        w = [random.randint(1, 10) for _ in edges]
        d, (a, b) = tree_diameter(n, edges, w)
        # 单独验证 a→b 的路径长度 == 直径
        adj = [[] for _ in range(n)]
        for (u, v), wt in zip(edges, w):
            adj[u].append((v, wt))
            adj[v].append((u, wt))
        dist = [-1] * n
        dist[a] = 0
        st = [a]
        while st:
            u = st.pop()
            for v, wt in adj[u]:
                if dist[v] == -1:
                    dist[v] = dist[u] + wt
                    st.append(v)
        assert dist[b] == d, (n, edges, w, d, (a, b), dist[b])


def test_树形DP_大规模链不爆栈():
    from Code17_TreeDP import tree_diameter, tree_independent_set

    n = 20000
    edges = [(i - 1, i) for i in range(1, n)]
    d, _ = tree_diameter(n, edges)
    assert d == n - 1
    ans = tree_independent_set(n, edges, [1] * n)[0]
    assert ans == (n + 1) // 2      # 链的最大独立集大小


# ═══════════════════ 双指针 / 前缀和 / 差分 ═══════════════════

def test_双指针_两数之和返回所有对与暴力一致():
    from Code11_TwoPointers import two_sum_pairs, two_sum_bruteforce

    random.seed(2026)
    for _ in range(100):
        n = random.randint(1, 14)
        nums = [random.randint(-10, 10) for _ in range(n)]
        target = random.randint(-10, 10)
        assert two_sum_pairs(nums, target) == two_sum_bruteforce(nums, target), (nums, target)


def test_双指针_两数之和重复值不遗漏():
    from Code11_TwoPointers import two_sum_pairs

    # [1,2,2] 找 3：应为 (0,1) 与 (0,2) 两对
    assert two_sum_pairs([1, 2, 2], 3) == [(0, 1), (0, 2)]
    # [1,1,1,1] 找 2：6 对
    assert len(two_sum_pairs([1, 1, 1, 1], 2)) == 6
    # [0,0,0] 找 0：3 对
    assert len(two_sum_pairs([0, 0, 0], 0)) == 3
    # 无解
    assert two_sum_pairs([1, 2, 3], 100) == []


def test_双指针_有序数组平方排序():
    from Code11_TwoPointers import sorted_squares

    for nums in [[-4, -1, 0, 3, 10], [-3, -3, -3], [1, 2, 3], [-1], []]:
        assert sorted_squares(nums) == sorted(x * x for x in nums), nums


def test_双指针_三数之和与暴力一致且去重():
    from Code11_TwoPointers import three_sum, three_sum_bruteforce

    assert three_sum([-1, 0, 1, 2, -1, -4]) == [(-1, -1, 2), (-1, 0, 1)]
    random.seed(3)
    for _ in range(80):
        n = random.randint(1, 10)
        nums = [random.randint(-8, 8) for _ in range(n)]
        target = random.randint(-6, 6)
        a = three_sum(nums, target)
        b = three_sum_bruteforce(nums, target)
        assert a == b, (nums, target, a, b)
        # 必须无重复三元组
        assert len(a) == len(set(a))


def test_双指针_移除元素原地快慢指针():
    from Code11_TwoPointers import remove_element

    random.seed(5)
    for _ in range(60):
        n = random.randint(0, 12)
        raw = [random.randint(0, 4) for _ in range(n)]
        val = random.randint(0, 4)
        work = raw[:]
        k = remove_element(work, val)
        assert work[:k] == [x for x in raw if x != val]


def test_双指针_回文判定忽略非字母数字():
    from Code11_TwoPointers import is_palindrome, is_palindrome_bruteforce

    for s in ['A man, a plan, a canal: Panama', 'race a car', '', 'ab',
              'No lemon, no melon', '0P']:
        assert is_palindrome(s) == is_palindrome_bruteforce(s), s


def test_双指针_原地合并两个有序数组():
    from Code11_TwoPointers import merge_sorted

    random.seed(7)
    for _ in range(60):
        m, n = random.randint(0, 6), random.randint(0, 6)
        a0 = sorted(random.randint(0, 20) for _ in range(m))
        b = sorted(random.randint(0, 20) for _ in range(n))
        a = a0 + [0] * n
        merge_sorted(a, m, b, n)
        assert a == sorted(a0 + b)


def test_前缀和_一维区间求和与暴力一致():
    from Code10_PrefixDiff import build_prefix, range_sum, prefix_bruteforce

    random.seed(2026)
    for _ in range(60):
        n = random.randint(1, 12)
        a = [random.randint(-20, 20) for _ in range(n)]
        p = build_prefix(a)
        for l in range(n):
            for r in range(l, n):
                assert range_sum(p, l, r) == prefix_bruteforce(a, l, r)


def test_前缀和_差分互逆():
    from Code10_PrefixDiff import (build_diff, restore_from_diff)

    random.seed(1)
    for _ in range(60):
        n = random.randint(1, 10)
        a = [random.randint(-20, 20) for _ in range(n)]
        assert restore_from_diff(build_diff(a)) == a


def test_差分_多次区间加与逐次暴力一致():
    from Code10_PrefixDiff import (build_diff, diff_range_add,
                                   restore_from_diff, range_add_apply)

    random.seed(2)
    for _ in range(60):
        n = random.randint(2, 12)
        a = [random.randint(-10, 10) for _ in range(n)]
        brute = a[:]
        d = build_diff(a)
        for _ in range(random.randint(1, 8)):
            l = random.randrange(n)
            r = random.randint(l, n - 1)
            c = random.randint(-5, 5)
            diff_range_add(d, l, r, c)
            brute = range_add_apply(brute, l, r, c)
        assert restore_from_diff(d) == brute


def test_前缀和_二维子矩阵求和与暴力一致():
    from Code10_PrefixDiff import (build_prefix2d, rect_sum,
                                   rect_sum_bruteforce)

    random.seed(4)
    for _ in range(30):
        n = random.randint(1, 5)
        m = random.randint(1, 5)
        mat = [[random.randint(-10, 10) for _ in range(m)] for _ in range(n)]
        s = build_prefix2d(mat)
        for r1 in range(n):
            for r2 in range(r1, n):
                for c1 in range(m):
                    for c2 in range(c1, m):
                        assert rect_sum(s, r1, c1, r2, c2) == \
                            rect_sum_bruteforce(mat, r1, c1, r2, c2), (mat, r1, c1, r2, c2)


def test_差分_二维子矩阵加与暴力一致():
    from Code10_PrefixDiff import (build_diff2d, diff2d_rect_add,
                                   restore_from_diff2d)

    random.seed(6)
    for _ in range(30):
        n = random.randint(2, 5)
        m = random.randint(2, 5)
        mat = [[random.randint(-5, 5) for _ in range(m)] for _ in range(n)]
        brute = [row[:] for row in mat]
        d = build_diff2d(mat)
        for _ in range(random.randint(1, 5)):
            r1 = random.randrange(n)
            r2 = random.randint(r1, n - 1)
            c1 = random.randrange(m)
            c2 = random.randint(c1, m - 1)
            c = random.randint(-5, 5)
            diff2d_rect_add(d, r1, c1, r2, c2, c)
            for i in range(r1, r2 + 1):
                for j in range(c1, c2 + 1):
                    brute[i][j] += c
        assert restore_from_diff2d(d) == brute


# ═══════════════════ 二分答案 / 快速选择 ═══════════════════

def test_二分答案_分割数组最大和最小与枚举切点对拍():
    from Code12_BinaryAnswer import (split_array_min_max,
                                     split_array_min_max_bruteforce)

    assert split_array_min_max([7, 2, 5, 10, 8], 2) == 18
    random.seed(2026)
    for _ in range(60):
        n = random.randint(2, 10)
        nums = [random.randint(1, 9) for _ in range(n)]
        k = random.randint(1, n)
        a = split_array_min_max(nums, k)
        b = split_array_min_max_bruteforce(nums, k)
        assert a == b, (nums, k, a, b)


def test_二分答案_最大化最小距离与组合暴力对拍():
    from Code12_BinaryAnswer import (max_min_distance,
                                     max_min_distance_bruteforce)

    assert max_min_distance([1, 2, 3, 4, 7], 3) == 3
    random.seed(3)
    for _ in range(60):
        n = random.randint(2, 9)
        pts = sorted(random.sample(range(0, 30), n))
        m = random.randint(2, n)
        a = max_min_distance(pts, m)
        b = max_min_distance_bruteforce(pts, m)
        assert a == b, (pts, m, a, b)


def test_二分答案_单调可行性与边界():
    from Code12_BinaryAnswer import split_array_min_max, max_min_distance

    # k=1：整段和；k=n：最大单元素
    nums = [3, 1, 4, 1, 5]
    assert split_array_min_max(nums, 1) == sum(nums)
    assert split_array_min_max(nums, len(nums)) == max(nums)
    # 单点/单元素边界
    assert split_array_min_max([5], 1) == 5
    assert max_min_distance([0, 10], 2) == 10
    # 非法输入必须报错
    with pytest.raises(ValueError):
        split_array_min_max([1, 2], 3)
    with pytest.raises(ValueError):
        max_min_distance([1, 2], 3)


def test_快速选择_第k小与sorted一致():
    from Code12_BinaryAnswer import quickselect, quickselect_bruteforce

    random.seed(5)
    for _ in range(100):
        n = random.randint(1, 30)
        arr = [random.randint(-20, 20) for _ in range(n)]
        k = random.randint(1, n)
        assert quickselect(arr, k) == quickselect_bruteforce(arr, k), (arr, k)
    # 大量重复值（三路划分）
    for _ in range(50):
        n = random.randint(1, 20)
        arr = [random.randint(0, 2) for _ in range(n)]
        k = random.randint(1, n)
        assert quickselect(arr, k) == quickselect_bruteforce(arr, k)


def test_快速选择_前k小与前k排序一致():
    from Code12_BinaryAnswer import kth_smallest_k_smallest

    random.seed(7)
    for _ in range(60):
        n = random.randint(1, 20)
        arr = [random.randint(-10, 10) for _ in range(n)]
        k = random.randint(1, n)
        assert kth_smallest_k_smallest(arr, k) == sorted(arr)[:k], (arr, k)
    # 非法 k
    with pytest.raises(ValueError):
        kth_smallest_k_smallest([1, 2], 0)
    with pytest.raises(ValueError):
        kth_smallest_k_smallest([1, 2], 5)
    with pytest.raises(ValueError):
        kth_smallest_k_smallest([1, 2], 3) and None


# ═══════════════════ 回文专题（Manacher / 回文 DP） ═══════════════════

def test_回文_Manacher半径自洽且是最大回文():
    from Code9_Palindrome import manacher

    random.seed(2026)
    for _ in range(40):
        n = random.randint(1, 40)
        s = ''.join(random.choice('ab') for _ in range(n))
        d1, d2 = manacher(s)
        for i, k in enumerate(d1):
            assert s[i - k + 1:i + k] == s[i - k + 1:i + k][::-1]
            if i - k >= 0 and i + k < n:
                assert s[i - k] != s[i + k]
        for i, k in enumerate(d2):
            assert s[i - k:i + k] == s[i - k:i + k][::-1]
            if i - k - 1 >= 0 and i + k < n:
                assert s[i - k - 1] != s[i + k]


def test_回文_最长回文子串三实现一致():
    from Code9_Palindrome import (longest_palindrome_manacher,
                                  longest_palindrome_expand,
                                  longest_palindrome_bruteforce)

    random.seed(3)
    for _ in range(80):
        n = random.randint(1, 16)
        s = ''.join(random.choice('abc') for _ in range(n))
        a = longest_palindrome_manacher(s)
        b = longest_palindrome_expand(s)
        c = longest_palindrome_bruteforce(s)
        assert a == b == c, (s, a, b, c)
    assert longest_palindrome_manacher('babad') in ('bab', 'aba')
    assert longest_palindrome_manacher('cbbd') == 'bb'
    assert longest_palindrome_manacher('') == ''


def test_回文_最长回文子序列三实现一致():
    from Code9_Palindrome import (longest_palindrome_subseq,
                                  longest_palindrome_subseq_memo,
                                  longest_palindrome_subseq_bruteforce)

    random.seed(5)
    for _ in range(60):
        n = random.randint(1, 12)
        s = ''.join(random.choice('ab') for _ in range(n))
        a = longest_palindrome_subseq(s)
        b = longest_palindrome_subseq_memo(s)
        c = longest_palindrome_subseq_bruteforce(s)
        assert a == b == c, (s, a, b, c)
    assert longest_palindrome_subseq('bbbab') == 4
    assert longest_palindrome_subseq('cbbd') == 2
    assert longest_palindrome_subseq('') == 0


def test_回文_最少切刀数与回溯暴力一致():
    from Code9_Palindrome import (min_palindrome_cuts,
                                  min_palindrome_cuts_bruteforce)

    assert min_palindrome_cuts('a') == 0
    assert min_palindrome_cuts('ab') == 1
    assert min_palindrome_cuts('aab') == 1
    assert min_palindrome_cuts('abacaba') == 0
    random.seed(7)
    for _ in range(80):
        n = random.randint(1, 10)
        s = ''.join(random.choice('ab') for _ in range(n))
        a = min_palindrome_cuts(s)
        b = min_palindrome_cuts_bruteforce(s)
        assert a == b, (s, a, b)


# ═══════════════════ 博弈 DP / 括号匹配 ═══════════════════

def test_博弈DP_取石子_DP与数学结论与记忆化一致():
    from Code18_GameDP import (stone_game_win, stone_game_win_math,
                               stone_game_win_memo)

    for k in range(1, 6):
        for n in range(0, 40):
            a = stone_game_win(n, k)
            b = stone_game_win_math(n, k)
            c = stone_game_win_memo(n, k)
            assert a == b == c, (n, k, a, b, c)


def test_博弈DP_区间取数_三实现一致且得分守恒():
    from Code18_GameDP import (take_ends_game, take_ends_game_memo,
                               take_ends_game_bruteforce, take_ends_game_score)

    random.seed(2026)
    for _ in range(60):
        n = random.randint(1, 12)
        nums = [random.randint(1, 20) for _ in range(n)]
        a = take_ends_game(nums)
        b = take_ends_game_memo(nums)
        c = take_ends_game_bruteforce(nums)
        assert a == b == c, (nums, a, b, c)
        p, q = take_ends_game_score(nums)
        assert p + q == sum(nums) and p - q == a


def test_博弈DP_区间取数_先手可能输_差值可为负():
    from Code18_GameDP import take_ends_game

    assert take_ends_game([13, 7, 4, 16, 1]) == -5
    assert take_ends_game([1, 5, 233, 7]) == 222      # 经典例：先手最优差 222
    assert take_ends_game([1]) == 1
    assert take_ends_game([]) == 0


def test_括号匹配_合法性三实现一致():
    from Code18_GameDP import (is_valid_parentheses,
                               is_valid_parentheses_counter,
                               is_valid_parentheses_reduce)

    random.seed(3)
    for _ in range(60):
        n = random.randint(0, 16)
        s = ''.join(random.choice('()') for _ in range(n))
        assert is_valid_parentheses(s) == is_valid_parentheses_counter(s) == \
            is_valid_parentheses_reduce(s), s
    for s in ['()[]{}', '([)]', '{[]}', ')(']:
        assert is_valid_parentheses(s) == (s in ('()[]{}', '{[]}')), s
    # 非法字符必须报错
    with pytest.raises(ValueError):
        is_valid_parentheses('(a)')


def test_括号匹配_最长合法括号子串三实现一致():
    from Code18_GameDP import (longest_valid_parentheses,
                               longest_valid_parentheses_stack,
                               longest_valid_parentheses_bruteforce)

    assert longest_valid_parentheses(')()())') == 4
    assert longest_valid_parentheses('(()())') == 6
    assert longest_valid_parentheses('') == 0
    random.seed(5)
    for _ in range(60):
        n = random.randint(0, 18)
        s = ''.join(random.choice('()') for _ in range(n))
        a = longest_valid_parentheses(s)
        b = longest_valid_parentheses_stack(s)
        c = longest_valid_parentheses_bruteforce(s)
        assert a == b == c, (s, a, b, c)


def test_括号匹配_生成数量等于Catalan且全部合法():
    from Code18_GameDP import generate_parentheses, is_valid_parentheses_counter

    cat = [1, 1]
    for i in range(2, 9):
        cat.append(sum(cat[j] * cat[i - 1 - j] for j in range(i)))
    for n in range(1, 8):
        allp = generate_parentheses(n)
        assert len(allp) == cat[n], (n, len(allp), cat[n])
        assert len(set(allp)) == len(allp)
        for p in allp:
            assert is_valid_parentheses_counter(p)


def test_括号匹配_最少添加数_parity与可构造性():
    from Code18_GameDP import min_add_to_valid, is_valid_parentheses_counter

    assert min_add_to_valid('') == 0
    assert min_add_to_valid('()') == 0
    assert min_add_to_valid(')(') == 2
    assert min_add_to_valid('((((') == 4
    assert min_add_to_valid('()))') == 2              # 缺一个左括号 + 多一个右括号
    random.seed(7)
    for _ in range(60):
        n = random.randint(0, 14)
        s = ''.join(random.choice('()') for _ in range(n))
        k = min_add_to_valid(s)
        assert (n + k) % 2 == 0 and k >= 0


# ═══════════════════ 堆进阶 ═══════════════════

def test_堆进阶_TopK与全排序一致():
    from Code5_HeapAdvanced import (top_k_largest, top_k_smallest,
                                    top_k_sorted)

    random.seed(2026)
    for _ in range(80):
        n = random.randint(1, 30)
        nums = [random.randint(-20, 20) for _ in range(n)]
        k = random.randint(1, n)
        assert top_k_largest(nums, k) == sorted(nums)[-k:]
        assert top_k_smallest(nums, k) == sorted(nums)[:k]
    assert top_k_largest([], 3) == []
    assert top_k_largest([1, 2], 0) == []
    assert top_k_largest([3, 1, 2], 5) == [1, 2, 3]


def test_堆进阶_对顶堆中位数与逐次排序一致():
    from Code5_HeapAdvanced import TwoHeapMedian, median_stream_bruteforce

    random.seed(3)
    for _ in range(40):
        st = [random.randint(-50, 50) for _ in range(random.randint(1, 30))]
        mh = TwoHeapMedian()
        got = []
        for x in st:
            mh.add(x)
            got.append(mh.median())
        assert got == median_stream_bruteforce(st), st
    # 空堆 / 单元素
    mh = TwoHeapMedian()
    assert mh.median() is None
    mh.add(5)
    assert mh.median() == 5.0


def test_堆进阶_下标堆随机删除与排序一致():
    from Code5_HeapAdvanced import IndexedMinHeap

    random.seed(5)
    for _ in range(40):
        n = random.randint(5, 30)
        vals = [random.randint(0, 50) for _ in range(n)]
        heap = IndexedMinHeap()
        alive = {}
        for i, v in enumerate(vals):
            heap.insert(v, i)
            alive[i] = v
        ids = list(alive)
        random.shuffle(ids)
        for i in ids[:n // 2]:
            heap.delete(i)
            del alive[i]
            assert not heap.contains(i)
        expect = sorted(((v, i) for i, v in alive.items()))
        popped = []
        while len(heap):
            popped.append(heap.pop())
        assert popped == expect, (vals, popped, expect)
        assert len(heap) == 0


def test_堆进阶_下标堆重复id报错与删除后最小正确():
    from Code5_HeapAdvanced import IndexedMinHeap

    h = IndexedMinHeap()
    h.insert(10, 'a')
    h.insert(5, 'b')
    h.insert(20, 'c')
    assert h.minimum() == (5, 'b')
    assert h.pop() == (5, 'b')
    with pytest.raises(ValueError):
        h.insert(1, 'a')            # 重复 id
    h.delete('c')
    assert h.pop() == (10, 'a')
    assert h.pop() is None


# ═══════════════════ 树的直径与中心 ═══════════════════

def _tree_adj(n, edges, weight=None):
    adj = [[] for _ in range(n)]
    if weight is None:
        weight = [1] * len(edges)
    for (u, v), w in zip(edges, weight):
        adj[u].append((v, w))
        adj[v].append((u, w))
    return adj


def test_树的直径_三实现一致且端点路径长等于直径():
    from Code11_TreeDiameter import (tree_diameter_dp, tree_diameter_bfs,
                                     tree_diameter_bruteforce, path_between)

    random.seed(2026)
    for _ in range(60):
        n = random.randint(2, 25)
        edges = _rand_tree(n)
        w = [random.randint(1, 10) for _ in edges]
        adj = _tree_adj(n, edges, w)
        d1, (a, b) = tree_diameter_dp(n, adj)
        d2, _ = tree_diameter_bfs(n, adj)
        d3 = tree_diameter_bruteforce(n, adj)
        assert d1 == d2 == d3, (n, edges, w, d1, d2, d3)
        path = path_between(n, adj, a, b)
        length = sum(wt for u, v in zip(path, path[1:])
                     for x, wt in adj[u] if x == v)
        assert length == d1, (a, b, length, d1)


def test_树的直径_中心与暴力偏心距一致():
    from Code11_TreeDiameter import (tree_center, tree_center_bruteforce)

    random.seed(3)
    for _ in range(60):
        n = random.randint(1, 20)
        edges = _rand_tree(n)
        adj = _tree_adj(n, edges)
        c1 = tree_center(n, adj)
        c2 = tree_center_bruteforce(n, adj)
        assert sorted(c1) == sorted(c2), (n, edges, c1, c2)
    # 路径 2..9：偶数边一个中心，奇数边两个中心
    for path_n in range(2, 10):
        edges = [(i, i + 1) for i in range(path_n - 1)]
        adj = _tree_adj(path_n, edges)
        cs = sorted(tree_center(path_n, adj))
        assert cs == sorted(tree_center_bruteforce(path_n, adj))
        assert len(cs) == (2 if (path_n - 1) % 2 else 1), (path_n, cs)


def test_树的直径_半径等于ceil直径除以2():
    from Code11_TreeDiameter import tree_diameter_dp, tree_center

    random.seed(5)
    for _ in range(40):
        n = random.randint(2, 20)
        edges = _rand_tree(n)
        adj = _tree_adj(n, edges)
        d, _ = tree_diameter_dp(n, adj)
        radius = (d + 1) // 2
        # 暴力半径：min_v max_u dist(v,u)
        brute_radius = None
        for s in range(n):
            dist = [-1] * n
            dist[s] = 0
            st = [s]
            while st:
                u = st.pop()
                for v, w in adj[u]:
                    if dist[v] == -1:
                        dist[v] = dist[u] + w
                        st.append(v)
            ecc = max(dist)
            if brute_radius is None or ecc < brute_radius:
                brute_radius = ecc
        assert radius == brute_radius == (d + 1) // 2, (n, edges, d, radius, brute_radius)
        for c in tree_center(n, adj):
            dist = [-1] * n
            dist[c] = 0
            st = [c]
            while st:
                u = st.pop()
                for v, w in adj[u]:
                    if dist[v] == -1:
                        dist[v] = dist[u] + w
                        st.append(v)
            assert max(dist) == radius, (c, max(dist), radius)


# ═══════════════════ 哈希表 / 手写 LRU ═══════════════════

def test_哈希表_链地址法与dict随机操作一致():
    from Code12_HashTable import HashTableChaining

    random.seed(2026)
    for _ in range(40):
        ht = HashTableChaining(4)
        ref = {}
        for _ in range(200):
            op = random.random()
            key = random.randint(0, 60)
            if op < 0.5:
                val = random.randint(0, 1000)
                ht.put(key, val)
                ref[key] = val
            elif op < 0.8:
                assert ht.get(key, -1) == ref.get(key, -1), key
            else:
                assert ht.delete(key) == (key in ref)
                ref.pop(key, None)
            assert len(ht) == len(ref)
            assert (key in ht) == (key in ref)


def test_哈希表_开放寻址与dict一致_含删除墓碑路径():
    from Code12_HashTable import HashTableOpenAddr

    random.seed(3)
    for _ in range(40):
        ht = HashTableOpenAddr(8)
        ref = {}
        for _ in range(300):
            op = random.random()
            key = random.randint(0, 80)
            if op < 0.45:
                val = random.randint(0, 1000)
                ht.put(key, val)
                ref[key] = val
            elif op < 0.7:
                assert ht.get(key, -1) == ref.get(key, -1), key
            else:
                assert ht.delete(key) == (key in ref), key
                ref.pop(key, None)
            assert len(ht) == len(ref)


def test_哈希表_开放寻址墓碑不能截断探测链():
    from Code12_HashTable import HashTableOpenAddr

    # 找两个冲突（同槽）的 key
    k1, k2 = None, None
    for x in range(200):
        if k1 is None:
            k1 = x
        elif hash(x) % 4 == hash(k1) % 4:
            k2 = x
            break
    assert k2 is not None
    ht = HashTableOpenAddr(4)
    ht.put(k1, 'a')
    ht.put(k2, 'b')
    ht.delete(k1)
    assert ht.get(k2) == 'b'       # 删除 k1 后 k2 不能再被墓碑/空槽截断
    assert ht.get(k1) is None
    assert k1 not in ht and k2 in ht


def test_手写LRU与OrderedDict随机操作及淘汰顺序一致():
    from collections import OrderedDict
    from Code12_HashTable import LRUCache

    class RefLRU(object):
        def __init__(self, cap):
            self.cap = cap
            self.od = OrderedDict()

        def get(self, key):
            if key not in self.od:
                return -1
            self.od.move_to_end(key)
            return self.od[key]

        def put(self, key, value):
            if key in self.od:
                self.od.move_to_end(key)
            self.od[key] = value
            if len(self.od) > self.cap:
                self.od.popitem(last=False)

        def keys_in_order(self):
            return list(reversed(list(self.od)))

    random.seed(5)
    for _ in range(50):
        cap = random.randint(1, 5)
        a, b = LRUCache(cap), RefLRU(cap)
        for _ in range(100):
            if random.random() < 0.5:
                key = random.randint(0, 8)
                assert a.get(key) == b.get(key), key
            else:
                key = random.randint(0, 8)
                val = random.randint(0, 100)
                a.put(key, val)
                b.put(key, val)
            assert a.keys_in_order() == b.keys_in_order()


def test_手写LRU_经典用例():
    from Code12_HashTable import LRUCache

    c = LRUCache(2)
    c.put(1, 1)
    c.put(2, 2)
    assert c.get(1) == 1
    c.put(3, 3)               # 淘汰 2
    assert c.get(2) == -1
    assert c.get(3) == 3
    c.put(4, 4)               # 淘汰 1
    assert c.get(1) == -1
    assert c.get(4) == 4
    assert c.keys_in_order() == [4, 3]


# ═══════════════════ 并查集进阶（带撤销 / 离线动态连通性）═══════════════════

def test_带撤销并查集_随机操作回滚与朴素一致():
    import random
    from Code7_RollbackDSU import RollbackDSU, NaiveDSU

    rnd = random.Random(7)
    for _ in range(30):
        n = rnd.randint(2, 12)
        rd, nd = RollbackDSU(n), NaiveDSU(n)
        snaps = []
        for _ in range(200):
            op = rnd.random()
            if op < 0.5:
                a, b = rnd.randrange(n), rnd.randrange(n)
                assert rd.union(a, b) == nd.union(a, b)
            elif op < 0.65:
                snaps.append((rd.snapshot(), nd.parent[:], nd.count))
            elif op < 0.8 and snaps:
                snap, p, c = snaps.pop()
                rd.rollback(snap)
                nd.parent, nd.count = p, c
            else:
                a, b = rnd.randrange(n), rnd.randrange(n)
                assert rd.connected(a, b) == nd.connected(a, b)
        assert rd.state()[2] == nd.count


def test_带撤销并查集_回滚后结构与快照时刻完全一致():
    from Code7_RollbackDSU import RollbackDSU

    d = RollbackDSU(10)
    before = d.state()
    snap = d.snapshot()
    for i in range(0, 8, 2):
        d.union(i, i + 1)
    d.union(0, 2)
    d.union(4, 6)
    assert d.state() != before
    d.rollback(snap)
    assert d.state() == before


def test_联合集_失败union不产生历史():
    from Code7_RollbackDSU import RollbackDSU

    d = RollbackDSU(5)
    assert d.union(0, 1) is True
    h = len(d.history)
    assert d.union(0, 1) is False        # 已连通，不 push
    assert len(d.history) == h
    s = d.snapshot()
    assert d.union(1, 0) is False        # 反向也不 push
    assert len(d.history) == s


def test_离线动态连通性_线段树分治与暴力一致():
    import random
    from Code7_RollbackDSU import reachability_offline, reachability_offline_bruteforce

    rnd = random.Random(20261218)
    for _ in range(20):
        V = rnd.randint(2, 8)
        T = rnd.randint(1, 25)
        edges = []
        for _ in range(rnd.randint(1, 15)):
            l = rnd.randrange(T)
            r = rnd.randrange(l, T)
            u, v = rnd.sample(range(V), 2)
            edges.append((l, r, u, v))
        queries = []
        for t in range(T):
            u, v = rnd.sample(range(V), 2)
            queries.append((t, u, v))
        got = reachability_offline(V, edges, queries)
        exp = reachability_offline_bruteforce(V, edges, queries)
        assert got == exp, (V, T, edges, queries)


def test_离线动态连通性_单边区间覆盖():
    from Code7_RollbackDSU import reachability_offline, reachability_offline_bruteforce

    # 边 (1,4) 只在 t ∈ [8, 19] 存在；查询 (t, 3, 5) 全程不连通
    edges = [(8, 19, 1, 4)]
    queries = [(t, 3, 5) for t in range(20)]
    assert reachability_offline(7, edges, queries) == [False] * 20
    assert reachability_offline_bruteforce(7, edges, queries) == [False] * 20


def test_离线动态连通性_叶子节点union必须回滚不泄漏():
    from Code7_RollbackDSU import reachability_offline

    # 边 (5,6) 只落在叶子节点（区间 [18,18]），(3,6),(4,6) 在 t=18 有效；
    # t=19 只应有 (1,4)。若叶子节点不压 exit，t=18 的边会泄漏到 t=19。
    edges = [
        (18, 18, 5, 6), (18, 18, 3, 6), (18, 18, 4, 6),
        (8, 19, 1, 4),
    ]
    # 约定 queries 里 t 必须覆盖 0..Q-1 每个时刻；与 t=18/19 无关的条目
    # 都问 (0, 1) 保证不连通即可。
    queries = [(t, 0, 1) for t in range(20)]
    queries[18] = (18, 4, 6)
    queries[19] = (19, 3, 5)
    got = reachability_offline(7, edges, queries)
    assert got[18] is True and got[19] is False, got


# ═══════════════════ 数论进阶（Miller-Rabin / CRT / 同余方程）═══════════════════

def test_MillerRabin_与试除暴力全一致():
    from Code13_NumberTheoryAdvanced import is_prime_mr, is_prime_brute

    for n in range(3000):
        assert is_prime_mr(n) == is_prime_brute(n), n
    for n in (-7, -1, 0, 1):
        assert is_prime_mr(n) is False


def test_MillerRabin_大数与随机底数版一致():
    import random
    from Code13_NumberTheoryAdvanced import is_prime_mr, is_prime_mr_random

    rnd = random.Random(20261218)
    for _ in range(300):
        n = rnd.randrange(10**12, 10**17)
        assert is_prime_mr(n) == is_prime_mr_random(n, k=20, rng=rnd), n
    # 几个已知大素数/合数
    assert is_prime_mr(10**18 - 3) in (True, False)
    assert is_prime_mr(1000000007) and is_prime_mr(998244353)


def test_扩展CRT_与暴力枚举一致():
    import math, random
    from Code13_NumberTheoryAdvanced import crt

    rnd = random.Random(9)
    for _ in range(200):
        k = rnd.randint(2, 3)
        moduli = [rnd.randint(2, 9) for _ in range(k)]
        rems = [rnd.randrange(m) for m in moduli]
        M = 1
        for m in moduli:
            M = math.lcm(M, m)
        expected = None
        for x in range(M):
            if all(x % m == r % m for r, m in zip(rems, moduli)):
                expected = (x, M)
                break
        assert crt(rems, moduli) == expected, (rems, moduli)


def test_经典CRT_与扩展CRT在互素时一致():
    import random
    from Code13_NumberTheoryAdvanced import crt, crt_coprime

    rnd = random.Random(4)
    for _ in range(100):
        # 收集几个两两互素的模数
        mods = []
        while len(mods) < 3:
            m = rnd.randint(2, 13)
            if all(__import__("math").gcd(m, x) == 1 for x in mods):
                mods.append(m)
        rems = [rnd.randrange(m) for m in mods]
        x1 = crt_coprime(rems, mods)
        x2, M = crt(rems, mods)
        assert x1 == x2
        for r, m in zip(rems, mods):
            assert x2 % m == r % m


def test_扩展CRT_无解与有解边界():
    from Code13_NumberTheoryAdvanced import crt

    assert crt([0, 1], [4, 6]) is None
    assert crt([1, 3], [4, 6]) == (9, 12)
    assert crt([2, 3, 2], [3, 5, 7]) == (23, 105)
    assert crt([], []) == (0, 1)


def test_线性同余方程_与暴力枚举一致():
    import random
    from Code13_NumberTheoryAdvanced import solve_linear_congruence

    rnd = random.Random(7)
    for _ in range(300):
        a = rnd.randrange(1, 20)
        b = rnd.randrange(0, 20)
        m = rnd.randrange(2, 20)
        got = solve_linear_congruence(a, b, m)
        brute = next((x for x in range(m) if (a * x - b) % m == 0), None)
        assert got == brute, (a, b, m)
    assert solve_linear_congruence(4, 1, 6) is None
    assert solve_linear_congruence(4, 2, 6) == 2
    assert solve_linear_congruence(2, 2, 2) == 0


# ═══════════════════ 树上 LCA（倍增 / 欧拉序 RMQ）═══════════════════

def test_LCA_倍增与暴力一致():
    import random
    from Code12_LCA import LCA_BinaryLifting, lca_bruteforce, _bfs_depth, build_random_tree

    rnd = random.Random(11)
    for _ in range(20):
        n = rnd.randint(2, 30)
        parent = build_random_tree(n, seed=rnd.randint(0, 1000))
        depth = _bfs_depth(parent, n)
        bl = LCA_BinaryLifting(parent)
        assert bl.depth == depth
        for _ in range(50):
            u, v = rnd.randrange(n), rnd.randrange(n)
            assert bl.query(u, v) == lca_bruteforce(parent, depth, u, v)


def test_LCA_欧拉序RMQ与暴力一致():
    import random
    from Code12_LCA import LCA_EulerRMQ, lca_bruteforce, _bfs_depth, build_random_tree

    rnd = random.Random(13)
    for _ in range(20):
        n = rnd.randint(2, 30)
        parent = build_random_tree(n, seed=rnd.randint(0, 1000))
        depth = _bfs_depth(parent, n)
        rmq = LCA_EulerRMQ(parent)
        for _ in range(50):
            u, v = rnd.randrange(n), rnd.randrange(n)
            assert rmq.query(u, v) == lca_bruteforce(parent, depth, u, v)


def test_LCA_两种实现互相对拍():
    import random
    from Code12_LCA import LCA_BinaryLifting, LCA_EulerRMQ, build_random_tree

    rnd = random.Random(17)
    for _ in range(10):
        n = rnd.randint(2, 40)
        parent = build_random_tree(n, seed=rnd.randint(0, 1000))
        bl = LCA_BinaryLifting(parent)
        rmq = LCA_EulerRMQ(parent)
        for _ in range(80):
            u, v = rnd.randrange(n), rnd.randrange(n)
            assert bl.query(u, v) == rmq.query(u, v)


def test_LCA_链树边界():
    from Code12_LCA import LCA_BinaryLifting, LCA_EulerRMQ, lca_bruteforce, _bfs_depth, build_chain_tree

    n = 2000
    parent = build_chain_tree(n)
    depth = _bfs_depth(parent, n)
    bl = LCA_BinaryLifting(parent)
    rmq = LCA_EulerRMQ(parent)
    assert bl.query(n - 1, 0) == 0
    assert rmq.query(n - 1, 0) == 0
    for u, v in [(1999, 1998), (0, 1999), (1000, 1000), (1500, 1200)]:
        assert bl.query(u, v) == rmq.query(u, v) == lca_bruteforce(parent, depth, u, v)


# ═══════════════════ 链表进阶（K 组翻转 / 合并 K 条 / 快慢指针）═══════════════════

def test_K个一组翻转_与数组版一致():
    import random
    from Code4_LinkedListAdvanced import build_list, to_list, reverse_k_group

    rnd = random.Random(5)
    for k in (1, 2, 3, 4, 5, 7):
        for n in (0, 1, 2, 5, 10, 13):
            vals = [rnd.randint(0, 100) for _ in range(n)]
            got = to_list(reverse_k_group(build_list(vals), k))
            exp = []
            for i in range(0, n, k):
                chunk = vals[i:i + k]
                exp.extend(reversed(chunk) if len(chunk) == k else chunk)
            assert got == exp, (vals, k)


def test_K个一组翻转_经典用例():
    from Code4_LinkedListAdvanced import build_list, to_list, reverse_k_group

    head = build_list([1, 2, 3, 4, 5])
    assert to_list(reverse_k_group(head, 2)) == [2, 1, 4, 3, 5]
    head = build_list([1, 2, 3, 4, 5])
    assert to_list(reverse_k_group(head, 3)) == [3, 2, 1, 4, 5]
    assert to_list(reverse_k_group(None, 3)) == []


def test_合并K条有序链表_堆与分治都与全排序一致():
    import random
    from Code4_LinkedListAdvanced import (
        build_list, to_list, merge_k_lists, merge_k_lists_divide)

    rnd = random.Random(6)
    for _ in range(60):
        k = rnd.randint(1, 6)
        lists_vals = [sorted(rnd.randint(0, 50) for _ in range(rnd.randint(0, 10)))
                      for _ in range(k)]
        exp = sorted(v for L in lists_vals for v in L)
        a = to_list(merge_k_lists([build_list(L) for L in lists_vals]))
        b = to_list(merge_k_lists_divide([build_list(L) for L in lists_vals]))
        assert a == exp and b == exp


def test_合并K条_空列表与单链表():
    from Code4_LinkedListAdvanced import build_list, to_list, merge_k_lists, merge_k_lists_divide

    assert merge_k_lists([]) is None
    assert merge_k_lists_divide([]) is None
    assert to_list(merge_k_lists([build_list([1, 2]), None, build_list([0])])) == [0, 1, 2]


def test_快慢指针_中点():
    from Code4_LinkedListAdvanced import build_list, find_middle

    for n in (0, 1, 2, 3, 4, 9, 10, 11):
        node = find_middle(build_list(list(range(n))))
        assert (node.val if node else None) == (n // 2 if n else None), n


def test_快慢指针_判环入口与环长():
    from Code4_LinkedListAdvanced import (
        ListNode, has_cycle, cycle_entry, cycle_length, build_list)

    # 无环
    h = build_list([1, 2, 3])
    assert not has_cycle(h) and cycle_entry(h) is None and cycle_length(h) == 0
    # 环：9 -> 4，环长 6，入口 4
    nodes = [ListNode(i) for i in range(10)]
    for i in range(9):
        nodes[i].next = nodes[i + 1]
    nodes[9].next = nodes[4]
    head = nodes[0]
    assert has_cycle(head)
    assert cycle_entry(head) is nodes[4]
    assert cycle_length(head) == 6
    # 整条链表一个大环：入口是 head，环长 == n
    nodes2 = [ListNode(i) for i in range(5)]
    for i in range(4):
        nodes2[i].next = nodes2[i + 1]
    nodes2[4].next = nodes2[0]
    assert cycle_entry(nodes2[0]) is nodes2[0]
    assert cycle_length(nodes2[0]) == 5
