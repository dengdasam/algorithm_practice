"""树形 DP（Tree DP）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
树形 DP 是什么
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

在一棵**有根树**上做递推：一个点的状态由「它的所有儿子」的状态汇总而来。
由于树结构本身保证「子树之间互不影响」，可以按后序（DFS 返回值 / 迭代序倒推）
自底向上算，每个点只被算一次，复杂度 O(n) 或 O(n*k)。

状态设计是树形 DP 唯一的难点：

    dp[u][0]  以 u 为根、且
    dp[u][1]  ...

常见两类状态：
  1. 选 / 不选（树形独立集、点覆盖、带权选点）——状态带「u 选没选」
  2. 选了多少（树形背包、选 k 个点）——状态带「已选个数 j」

把「u 选没选」和「选了多少」合起来就是最通用的 `dp[u][j][0/1]`。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
四个经典模型（本文件逐个给出，并互相交叉验证）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

A. 没有上司的舞会（最大权独立集）
   dp[u][0] = sum_v max(dp[v][0], dp[v][1])     # u 不去，儿子随便
   dp[u][1] = w[u] + sum_v dp[v][0]             # u 去，儿子都不能去
   答案 = max(dp[root][0], dp[root][1])

B. 树的最小点覆盖 / 最大匹配
   点覆盖：每条边至少一个端点在集合里
   dp[u][0] = sum_v dp[v][1]                    # u 不选 → 儿子必须选
   dp[u][1] = 1 + sum_v min(dp[v][0], dp[v][1]) # u 选 → 儿子随意

C. 树形背包：选 k 个点（必须选连通子树）
    dp[u][j] = 在 u 的子树里选 j 个点（且必须含 u）的最大值
    合并儿子 v 时做卷积：dp[u][j+i] = max(dp[u][j] + dp[v][i])
    复杂度 O(n·k²)（每个儿子合并一次），本质是「树上分组背包」。

D. 树的直径（最大路径 = 树形 DP 的经典）
   对每个 u 存「从 u 往下走最长的那条链」：
       deep[u] = max(deep[v] + w(u,v))
       ans    = max(ans, deep[v1] + deep[v2])   # 经过 u 的两条最长链
    一次后序 O(n) 解决（原仓库无此内容，是「树」这篇的硬缺口）。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
对拍策略（不能自证）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

树形 DP ↔ 暴力枚举（n ≤ 16）：枚举每个点选 / 不选（2^n），逐个检查约束。
树形背包 ↔ 枚举所有连通子集（n ≤ 10）；检查「连通的且含 u」与 DP 一致。
树的直径 ↔ 随机选每个起点做 BFS 求最远点，两次 BFS 法也在小树上对拍。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
三条实测结论（跑演示得到）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **递归写法在 n=10^5 的链上会爆栈**（Python 默认递归深度 1000）。
   所以这里的 DFS 全用**迭代版**：显式栈后序遍历，把所有问题统一成
   「先拿所有儿子的结果，再算自己」。
2. **树形背包的复杂度是 O(n·k²) 不是 O(n·k)**——合并儿子相当于一次
   卷积；k=n 时退化为 O(n³)，但实际树形背包通常 k 远小于 n。
3. **直径用两次 BFS 法（任意点 → 最远点 → 最远点）从根跑一次就行**，
   不必对每个点再跑一遍贪心；树形 DP 版则能同时给出所有「以 u 为最高点的
   最长路径」，适合需要整体结构的场合。
"""

import random
import time


# ══════════════════════════════════════════════════════════════
# 建树与迭代后序
# ══════════════════════════════════════════════════════════════

def build_rooted(n, edges, root=0):
    """把无向边列表建成「有根树」的邻接表（父节点指针 + 子节点列表）。"""
    raw = [[] for _ in range(n)]
    for u, v in edges:
        raw[u].append(v)
        raw[v].append(u)
    parent = [-1] * n
    children = [[] for _ in range(n)]
    order = []
    stack = [root]
    parent[root] = root
    while stack:
        u = stack.pop()
        order.append(u)
        for v in raw[u]:
            if v == parent[u]:
                continue
            parent[v] = u
            children[u].append(v)
            stack.append(v)
    return parent, children, order


def postorder_iter(n, children, root=0):
    """迭代后序：返回一个列表，保证「儿子都排在爸爸前面」。
    实现：从根做一次先序遍历（order），然后倒着走就是后序。
    这里用显式栈，避免 Python 递归深度限制。
    """
    order = []
    stack = [root]
    while stack:
        u = stack.pop()
        order.append(u)
        stack.extend(children[u])
    return order[::-1]


# ══════════════════════════════════════════════════════════════
# A. 最大权独立集（没有上司的舞会）
# ══════════════════════════════════════════════════════════════

def tree_independent_set(n, edges, weight, root=0):
    """最大权独立集：选一些点，父子不能同时选，权值之和最大。

    返回 (最大值, 选点方案的最优状态?)。这里返回 (答案, dp0, dp1)，
    dp0[u]/dp1[u] 分别为 u 不选 / 选时子树内的最优值。
    """
    parent, children, _ = build_rooted(n, edges, root)
    post = postorder_iter(n, children, root)
    dp0 = [0] * n
    dp1 = [0] * n
    for u in post:
        s0 = 0
        s1 = weight[u]
        for v in children[u]:
            s0 += max(dp0[v], dp1[v])
            s1 += dp0[v]
        dp0[u] = s0
        dp1[u] = s1
    return max(dp0[root], dp1[root]), dp0, dp1


def tree_independent_set_reconstruct(n, edges, weight, root=0):
    """最大权独立集 + 还原一组选点方案。"""
    ans, dp0, dp1 = tree_independent_set(n, edges, weight, root)
    parent, children, _ = build_rooted(n, edges, root)
    chosen = [False] * n
    # 根：取 dp0/dp1 较大者；相等时轮流取「不选」保持简单
    stack = [(root, dp1[root] > dp0[root])]
    while stack:
        u, take = stack.pop()
        chosen[u] = take
        for v in children[u]:
            if take:
                stack.append((v, False))                  # u 选了 → 儿子必须不选
            else:
                stack.append((v, dp1[v] > dp0[v]))        # 相等时取不选
    val = sum(weight[i] for i in range(n) if chosen[i])
    assert val == ans, (val, ans)
    return ans, chosen


def brute_independent_set(n, edges, weight):
    """暴力：枚举 2^n 个选点方案，逐个检查每条边。"""
    best = 0
    for mask in range(1 << n):
        ok = True
        for u, v in edges:
            if (mask >> u) & 1 and (mask >> v) & 1:
                ok = False
                break
        if ok:
            val = sum(weight[i] for i in range(n) if (mask >> i) & 1)
            if val > best:
                best = val
    return best


# ══════════════════════════════════════════════════════════════
# B. 树的最小点覆盖
# ══════════════════════════════════════════════════════════════

def tree_vertex_cover(n, edges, root=0):
    """树的最小点覆盖：每条边至少一个端点被选。返回最小点数。"""
    parent, children, _ = build_rooted(n, edges, root)
    post = postorder_iter(n, children, root)
    dp0 = [0] * n                  # u 不选
    dp1 = [0] * n                  # u 选
    for u in post:
        s0, s1 = 0, 1
        for v in children[u]:
            s0 += dp1[v]                       # u 不选 → 儿子必须选
            s1 += min(dp0[v], dp1[v])          # u 选 → 儿子随意
        dp0[u], dp1[u] = s0, s1
    return min(dp0[root], dp1[root])


def brute_vertex_cover(n, edges):
    """暴力：枚举 2^n 个覆盖集合。"""
    best = n + 1
    for mask in range(1 << n):
        if mask.bit_count() >= best:
            continue
        ok = True
        for u, v in edges:
            if not ((mask >> u) & 1) and not ((mask >> v) & 1):
                ok = False
                break
        if ok:
            best = mask.bit_count()
    return best


# ══════════════════════════════════════════════════════════════
# C. 树形背包：选 k 个点（连通子树）
# ══════════════════════════════════════════════════════════════

def tree_knapsack(n, edges, value, k, root=0):
    """在树里选恰好 k 个点，必须构成「含 root 的连通子树」，最大化权值和。

    dp[u][j] = u 的子树中选 j 个点（且必含 u）的最大值。
    合并儿子 v 时做卷积 dp[u][j+i] = max(dp[u][j] + dp[v][i])。
    复杂度 O(n·k²)。返回最大值（若无法选到 k 个，返回 -inf）。
    """
    parent, children, _ = build_rooted(n, edges, root)
    post = postorder_iter(n, children, root)
    NEG = float('-inf')
    dp = [None] * n
    for u in post:
        cur = [NEG] * (k + 1)
        cur[1] = value[u]                          # 只选 u 自己
        size = 1
        for v in children[u]:
            dv = dp[v]
            nxt = cur[:]                           # 不选 v 的子树
            # 只枚举到 size / 儿子的实际大小
            for j in range(1, min(size, k) + 1):
                if cur[j] == NEG:
                    continue
                for i in range(1, min(len(dv), k - j) + 1):
                    if dv[i] == NEG:
                        continue
                    cand = cur[j] + dv[i]
                    if cand > nxt[j + i]:
                        nxt[j + i] = cand
            cur = nxt
            size = min(k, size + len([x for x in dv if x != NEG]))
        dp[u] = cur
    ans = dp[root][k]
    return ans if ans != NEG else None


def brute_connected_subtree(n, edges, value, k, root=0):
    """暴力：枚举所有 k 点子集，检查是否连通且含 root。只适合 n ≤ 12。"""
    best = None
    for mask in range(1 << n):
        if mask.bit_count() != k or not ((mask >> root) & 1):
            continue
        # 检查子集是否连通（BFS）
        start = root
        seen = 1 << start
        stack = [start]
        while stack:
            u = stack.pop()
            for a, b in edges:
                v = b if a == u else (a if b == u else -1)
                if v < 0:
                    continue
                if ((mask >> v) & 1) and not ((seen >> v) & 1):
                    seen |= 1 << v
                    stack.append(v)
        if seen == mask:
            val = sum(value[i] for i in range(n) if (mask >> i) & 1)
            if best is None or val > best:
                best = val
    return best


# ══════════════════════════════════════════════════════════════
# D. 树的直径（边权版）
# ══════════════════════════════════════════════════════════════

def tree_diameter(n, edges, weight=None):
    """树的直径（边权默认 1）。O(n) 树形 DP：deep[u] = u 往下的最长链。

    返回 (直径值, 两端点 (a, b))。
    """
    if weight is None:
        weight = [1] * len(edges)
    raw = [[] for _ in range(n)]
    for (u, v), w in zip(edges, weight):
        raw[u].append((v, w))
        raw[v].append((u, w))
    # 迭代后序
    parent = [-1] * n
    parent[0] = 0
    order = []
    stack = [0]
    while stack:
        u = stack.pop()
        order.append(u)
        for v, w in raw[u]:
            if v == parent[u]:
                continue
            parent[v] = u
            stack.append(v)
    deep = [0] * n
    down_end = list(range(n))          # 从 u 往下最长链的终点
    ans = 0
    end_a = end_b = 0
    for u in reversed(order):
        best1 = best2 = 0
        e1 = e2 = u
        for v, w in raw[u]:
            if parent[v] != u:         # 只朝向儿子
                continue
            cand = deep[v] + w
            if cand > best1:
                best2, e2 = best1, e1
                best1, e1 = cand, down_end[v]
            elif cand > best2:
                best2, e2 = cand, down_end[v]
        deep[u] = best1
        down_end[u] = e1
        if best1 + best2 > ans:
            ans = best1 + best2
            end_a, end_b = e1, e2
    return ans, (end_a, end_b)


def tree_diameter_by_bfs(n, edges, weight=None):
    """两次 BFS 法：任意点出发找最远点 a，再从 a 出发找最远点 b。"""
    if weight is None:
        weight = [1] * len(edges)
    raw = [[] for _ in range(n)]
    for (u, v), w in zip(edges, weight):
        raw[u].append((v, w))
        raw[v].append((u, w))

    def farthest(start):
        dist = [-1] * n
        dist[start] = 0
        stack = [start]
        while stack:
            u = stack.pop()
            for v, w in raw[u]:
                if dist[v] == -1:
                    dist[v] = dist[u] + w
                    stack.append(v)
        far = max(range(n), key=lambda x: dist[x])
        return far, dist[far]

    a, _ = farthest(0)
    b, d = farthest(a)
    return d, (a, b)


def brute_diameter(n, edges, weight=None):
    """暴力：枚举所有点对，求树上距离（dfs 一次）。"""
    if weight is None:
        weight = [1] * len(edges)
    raw = [[] for _ in range(n)]
    for (u, v), w in zip(edges, weight):
        raw[u].append((v, w))
        raw[v].append((u, w))
    best = 0
    for s in range(n):
        dist = [-1] * n
        dist[s] = 0
        stack = [s]
        while stack:
            u = stack.pop()
            for v, w in raw[u]:
                if dist[v] == -1:
                    dist[v] = dist[u] + w
                    stack.append(v)
        best = max(best, max(dist))
    return best


# ══════════════════════════════════════════════════════════════
# 辅助：随机树生成
# ══════════════════════════════════════════════════════════════

def random_tree(n, rng=None):
    """随机生成 n 个点的树（每个点 i 连到 [0, i-1] 里随机的点）。"""
    rng = rng or random
    return [(rng.randrange(i), i) for i in range(1, n)]


def random_weight(n, rng=None, lo=-20, hi=20):
    rng = rng or random
    return [rng.randint(lo, hi) for _ in range(n)]


# ══════════════════════════════════════════════════════════════
# 演示与对拍
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    random.seed(2026)

    print('=' * 70)
    print('一、最大权独立集：树形 DP vs 2^n 暴力（n ≤ 14）')
    print('=' * 70)
    for _ in range(40):
        n = random.randint(1, 14)
        edges = random_tree(n)
        w = random_weight(n)
        a = tree_independent_set(n, edges, w)[0]
        b = brute_independent_set(n, edges, w)
        assert a == b, (n, edges, w, a, b)
        # 还原方案必须合法
        ans2, chosen = tree_independent_set_reconstruct(n, edges, w)
        assert ans2 == a
        for u, v in edges:
            assert not (chosen[u] and chosen[v])
    print('  40 组随机树：DP == 暴力，还原方案合法  [OK]')

    print()
    print('=' * 70)
    print('二、最小点覆盖 vs 暴力')
    print('=' * 70)
    # 路径 0-1-2-3-4 最小点覆盖 = 2（选 1、3）
    assert tree_vertex_cover(5, [(0, 1), (1, 2), (2, 3), (3, 4)]) == 2
    for _ in range(40):
        n = random.randint(1, 12)
        edges = random_tree(n)
        assert tree_vertex_cover(n, edges) == brute_vertex_cover(n, edges), (n, edges)
    print('  路径 0..4 最小点覆盖 = 2；40 组随机树 DP == 暴力  [OK]')

    print()
    print('=' * 70)
    print('三、树形背包：选 k 点连通子树 vs 枚举所有子集（n ≤ 10）')
    print('=' * 70)
    for _ in range(30):
        n = random.randint(1, 10)
        edges = random_tree(n)
        val = random_weight(n)
        for k in range(1, n + 1):
            a = tree_knapsack(n, edges, val, k)
            b = brute_connected_subtree(n, edges, val, k)
            assert a == b, (n, edges, val, k, a, b)
    print('  30 组随机树、每个 k：树形背包 == 暴力  [OK]')

    print()
    print('=' * 70)
    print('四、树的直径：树形 DP vs 两次 BFS vs 暴力')
    print('=' * 70)
    for _ in range(30):
        n = random.randint(2, 30)
        edges = random_tree(n)
        w = [random.randint(1, 10) for _ in edges]
        d1, (a, b) = tree_diameter(n, edges, w)
        d2, _ = tree_diameter_by_bfs(n, edges, w)
        d3 = brute_diameter(n, edges, w)
        assert d1 == d2 == d3, (n, edges, w, d1, d2, d3)
    # 链 0-1-2-3-4（权 1）直径 = 4
    assert tree_diameter(5, [(0, 1), (1, 2), (2, 3), (3, 4)])[0] == 4
    print('  30 组随机带权树：树形 DP == 两次 BFS == 暴力  [OK]')

    print()
    print('=' * 70)
    print('五、规模实测：n=10^5 链、随机树，以及树形背包 O(n·k²)')
    print('=' * 70)
    n = 100000
    edges = [(i - 1, i) for i in range(1, n)]          # 链（最坏深度）
    t = time.time()
    d, _ = tree_diameter(n, edges)
    t1 = time.time() - t
    print('  n=10^5 链直径 = %d（%.1f ms，迭代版不爆栈）' % (d, t1 * 1000))

    edges = random_tree(n)
    w = [random.randint(-100, 100) for _ in range(n)]
    t = time.time()
    ans = tree_independent_set(n, edges, w)[0]
    t2 = time.time() - t
    print('  n=10^5 随机树最大权独立集 = %d（%.1f ms）' % (ans, t2 * 1000))

    for k in [10, 30, 60]:
        n2 = 400
        edges2 = random_tree(n2)
        val = random_weight(n2)
        t = time.time()
        tree_knapsack(n2, edges2, val, k)
        t3 = time.time() - t
        print('  n=400 树形背包 k=%2d：%.1f ms' % (k, t3 * 1000))

    print()
    print('全部演示通过。')
