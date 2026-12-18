"""树的直径与树的中心（Tree Diameter & Centers）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
树的直径
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**直径** = 树上两点间距离的最大值（路径上的「点权之和」或「边权之和」）。

三种等价求法（都以无向树的邻接表 `adj[u] = [(v, w), ...]` 为输入）：

1. **两次 BFS / DFS（无权或非负边权）**：
   任取一点 s 跑到最远点 a → 从 a 跑到最远点 b，a→b 就是一条直径。
   正确性依赖「树里离任一点最远的点必是某条直径的端点」。
2. **树形 DP（带权、O(n)）**：
   后序遍历，`deep[u]` = u 往下走的最长链；经过 u 的直径 =
   两条最长儿子的链相加（允许一条为空）。O(n)，不用 BFS 两次。
3. **暴力**：对每个起点求一次最远距离，O(n²)。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
相关量：半径与「中心」
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

- **半径** = min_v max_d(u, v)，即离所有点「最远距离」最小的点对应的距离。
  树的半径 = ⌈直径 / 2⌉（无权）。
- **中心** = 使「到所有点最大距离」最小的点（1 个或 2 个）：
  就是直径路径的**中点**（⌊d/2⌋ 处，d 为偶数时唯一；d 奇数时两个中点）。

用法：**求树上「最远点对」「树的半径」「树的中心」** 是同一套东西；
用「两次 BFS 得到直径端点 a、b」后再取直径中点即可得中心。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
两条实测结论
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **两次 BFS 法对非负边权成立，但负权边会失效**（树里也可能有负权边，
   比如「最大收益路径」），这时必须用树形 DP 版。
2. **树的中心就在直径中点**： diameters 端点为 a、b 时，从 a 走到 d/2
   处的点就是中心；偶数是唯一中心，奇数是两个。
"""

import random


# ══════════════════════════════════════════════════════════════
# 树的直径：三种写法
# ══════════════════════════════════════════════════════════════

def tree_diameter_dp(n, adj):
    """树形 DP（带权边也可用，O(n)）。adj[u] = [(v, w), ...]。

    返回 (直径, (端点a, 端点b))。
    """
    parent = [-2] * n
    parent[0] = -1
    order = []
    stack = [0]
    while stack:
        u = stack.pop()
        order.append(u)
        for v, w in adj[u]:
            if v == parent[u]:
                continue
            parent[v] = u
            stack.append(v)

    deep = [0] * n
    down = list(range(n))
    ans = 0
    best_a = best_b = 0
    for u in reversed(order):
        b1 = b2 = 0
        e1 = e2 = u
        for v, w in adj[u]:
            if parent[v] != u:
                continue
            cand = deep[v] + w
            if cand > b1:
                b2, e2 = b1, e1
                b1, e1 = cand, down[v]
            elif cand > b2:
                b2, e2 = cand, down[v]
        deep[u] = b1
        down[u] = e1
        if b1 + b2 > ans:
            ans = b1 + b2
            best_a, best_b = e1, e2
    return ans, (best_a, best_b)


def tree_diameter_bfs(n, adj):
    """两次 BFS：任取一点找最远 a，再从 a 找最远 b。要求边权非负。"""
    def farthest(start):
        dist = [-1] * n
        dist[start] = 0
        stack = [start]
        while stack:
            u = stack.pop()
            for v, w in adj[u]:
                if dist[v] == -1:
                    dist[v] = dist[u] + w
                    stack.append(v)
        far = max(range(n), key=lambda i: dist[i])
        return far, dist[far]

    a, _ = farthest(0)
    b, d = farthest(a)
    return d, (a, b)


def tree_diameter_bruteforce(n, adj):
    """暴力：每个点当起点求最远距离，取最大。O(n²)。"""
    best = 0
    for s in range(n):
        dist = [-1] * n
        dist[s] = 0
        stack = [s]
        while stack:
            u = stack.pop()
            for v, w in adj[u]:
                if dist[v] == -1:
                    dist[v] = dist[u] + w
                    stack.append(v)
        best = max(best, max(dist))
    return best


def path_between(n, adj, a, b):
    """树上 a→b 的路径（顶点列表），用于取直径中点/还原。"""
    parent = [-1] * n
    parent[a] = a
    stack = [a]
    while stack:
        u = stack.pop()
        if u == b:
            break
        for v, w in adj[u]:
            if parent[v] == -1:
                parent[v] = u
                stack.append(v)
    if parent[b] == -1:
        return None
    path = []
    cur = b
    while cur != a:
        path.append(cur)
        cur = parent[cur]
    path.append(a)
    return path[::-1]


def tree_center(n, adj):
    """树的中心：使「到所有点的最远距离」最小的点（1 个或 2 个）。

    做法：取直径端点 a、b 的路径，返回路径中点（偶数长度 1 个，奇数 2 个）。
    """
    _, (a, b) = tree_diameter_bfs(n, adj)
    path = path_between(n, adj, a, b)
    L = len(path) - 1                       # 边数
    if L % 2 == 0:
        return [path[L // 2]]
    return [path[L // 2], path[L // 2 + 1]]


def tree_center_bruteforce(n, adj):
    """暴力：每个点求到其他点的最远距离，取最小的。"""
    best = None
    centers = []
    for s in range(n):
        dist = [-1] * n
        dist[s] = 0
        stack = [s]
        while stack:
            u = stack.pop()
            for v, w in adj[u]:
                if dist[v] == -1:
                    dist[v] = dist[u] + w
                    stack.append(v)
        ecc = max(dist)
        if best is None or ecc < best:
            best = ecc
            centers = [s]
        elif ecc == best:
            centers.append(s)
    return centers


# ══════════════════════════════════════════════════════════════
# 演示与对拍
# ══════════════════════════════════════════════════════════════

def _make_adj(n, edges, weight=None):
    adj = [[] for _ in range(n)]
    if weight is None:
        weight = [1] * len(edges)
    for (u, v), w in zip(edges, weight):
        adj[u].append((v, w))
        adj[v].append((u, w))
    return adj


def _random_tree(n, rng):
    return [(rng.randrange(i), i) for i in range(1, n)]


if __name__ == '__main__':
    random.seed(2026)

    print('=' * 70)
    print('一、直径三实现对拍（带权随机树）')
    print('=' * 70)
    for _ in range(60):
        n = random.randint(2, 25)
        edges = _random_tree(n, random)
        w = [random.randint(1, 10) for _ in edges]
        adj = _make_adj(n, edges, w)
        d1, (a, b) = tree_diameter_dp(n, adj)
        d2, _ = tree_diameter_bfs(n, adj)
        d3 = tree_diameter_bruteforce(n, adj)
        assert d1 == d2 == d3, (n, edges, w, d1, d2, d3)
        # a→b 路径长度必须等于直径
        path = path_between(n, adj, a, b)
        length = sum(wt for u, v in zip(path, path[1:])
                     for x, wt in adj[u] if x == v)
        assert length == d1, (a, b, length, d1)
    print('  60 组：树形 DP == 两次 BFS == 暴力；端点路径长 == 直径  [OK]')

    print()
    print('=' * 70)
    print('二、树的中心：直径中点法 vs 暴力偏心距')
    print('=' * 70)
    for _ in range(60):
        n = random.randint(1, 20)
        edges = _random_tree(n, random)
        adj = _make_adj(n, edges)
        c1 = tree_center(n, adj)
        c2 = tree_center_bruteforce(n, adj)
        assert sorted(c1) == sorted(c2), (n, edges, c1, c2)
    for path_n in range(2, 10):
        edges = [(i, i + 1) for i in range(path_n - 1)]
        adj = _make_adj(path_n, edges)
        assert sorted(tree_center(path_n, adj)) == sorted(
            tree_center_bruteforce(path_n, adj)), path_n
    print('  60 组随机树 + 路径 2..9：中心 == 暴力  [OK]')

    print()
    print('=' * 70)
    print('三、树的半径 = ceil(直径/2)（无权）')
    print('=' * 70)
    for _ in range(40):
        n = random.randint(2, 20)
        edges = _random_tree(n, random)
        adj = _make_adj(n, edges)
        d, _ = tree_diameter_dp(n, adj)
        radius = (d + 1) // 2
        # 直接验证半径定义：min_v max_u dist(v, u)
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
        # 中心的偏心距必须等于半径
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
    print('  40 组：半径 == ceil(直径/2) == 暴力偏心距；中心偏心距 == 半径  [OK]')

    print()
    print('全部演示通过。')
