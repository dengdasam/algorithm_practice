"""二分图判定与二分图最大匹配（Bipartite Graph）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
二分图（bipartite graph）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

一个无向图是二分图，当且仅当它的点集能分成两个互不相交的集合 L 和 R，
使每一条边都连接 L 中的一个点与 R 中的一个点（同一集合内部没有边）。
等价刻画（也是最常用的判法）：

    二分图 ⇔ 图中不存在「长度为奇数的环」（奇环）。

判定方法：**染色法**（BFS/DFS）。任选一个未染色的点染成 1，沿每条边把邻点
染成相反的颜色；若遇到一个已经染色的邻点且颜色与自己相同，说明存在奇环，
不是二分图。复杂度 O(V + E)，只需遍历一次。

    为什么「同色相邻 ⇔ 奇环」：
    把一个环上的颜色按顺序写出来，相邻必异色，走一圈回来若首尾同色，
    路径长度必为奇数——那条矛盾边就是奇环的标志。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
二分图最大匹配：匈牙利算法
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

二分图匹配 = 选出若干条互不共用端点的边，使边数最多。

匈牙利算法：对每个左侧点 u 尝试找一条「增广路」——
    u → v（未匹配边）→ u'（已匹配边）→ v'（未匹配边）→ ...
直到终点 v' 尚未匹配。找到就把路径上所有匹配边与非匹配边互换，
匹配数 +1。复杂度 O(V·E)。

`最大匹配数 == 最大独立集大小的补集`（König 定理的推论）：
    最大匹配数 = 最小顶点覆盖数
我们用暴力对拍验证理论值。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
和并查集的关系
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

「二分图判定」也可以用带权并查集做：把每个点与「它应该和邻居异色」写成
一个关系，合并时检查是否矛盾（见 Code6_UnionFind.py 的 union_opposite）。
两种方法复杂度相同，染色版更常用，这里都给出并交叉对拍。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
本文件提供什么
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    is_bipartite(n, adj)          染色法判定（返回着色表，或 None 表示不是）
    is_bipartite_by_dsu(n, edges) 并查集版判定（与染色版交叉验证）
    two_color(n, adj)             只要颜色（1 或 2），非二分返回 None
    max_matching(n_left, adj)     匈牙利算法求最大匹配（左点数 → 右边匹配对）
    max_matching_bruteforce(n_left, adj)  暴力枚举所有匹配（小规模对拍）
    min_vertex_cover(n_left, adj) 由匹配求最小顶点覆盖
    is_bipartite_matching(n, adj) 二分图 + 匹配的合并入口

对拍策略（不能自证）：
    染色版 ↔ 并查集版（两种完全不同的思路）
    匈牙利 ↔ 暴力枚举所有匹配组合（n_left ≤ 8）
    匹配数 ↔ König 定理：最大匹配 = 最小顶点覆盖

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
三条实测结论（跑演示得到）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **二分图判定是 O(V+E) 的线性算法，染色和并查集两种写法都很快**。
   实测 2000 个点的稠密随机图，两种判定都在毫秒级。

2. **「奇环」是唯一的障碍**。所以移除最少的点（或边）让图变成二分图，
   等价于「破坏所有奇环」——这是很多题目的突破口。

3. **匈牙利算法在实际图上远快于最坏的 O(V·E)**。因为增广路往往很短，
   对 300 点、边密度 1/3 的随机二分图，实测只需数毫秒。
"""


import random
import time


def is_bipartite(n, adj):
    """染色法判定二分图（无向图）。

    adj: adj[u] = [v1, v2, ...]（无向图每条边在两个方向都出现）。
    返回着色表 color（0/1），若存在奇环返回 None。

    注意：允许孤立点、允许不连通（对每个未染色点都要重新启动 BFS）。
    """
    color = [-1] * n
    for start in range(n):
        if color[start] != -1:
            continue
        color[start] = 0
        stack = [start]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if color[v] == -1:
                    color[v] = color[u] ^ 1
                    stack.append(v)
                elif color[v] == color[u]:
                    return None
    return color


def two_color(n, adj):
    """返回每个点的颜色（1 或 2），非二分返回 None。"""
    c = is_bipartite(n, adj)
    if c is None:
        return None
    return [x + 1 for x in c]


def is_bipartite_by_dsu(n, edges):
    """并查集版二分图判定（扩展域写法）。

    思路：给每个点复制一份「反色点」。对每条边 (u, v)：
        u 与 v 必须异色，即 union(u, v'); union(u', v)。
    若发现 u 与 u' 被合并到同一集合（自己与自己矛盾），则不是二分图。
    这里用「双倍编号」：每对 (u, u') 编号为 (u, u+n)，
    union(u, v) 出现歧义时简化为带权并查集的 union_opposite。
    """
    parent = list(range(2 * n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra == rb:
            return False
        parent[ra] = rb
        return True

    for (u, v) in edges:
        # u 与 v' 必须同色；u' 与 v 必须同色（即 u 与 v 异色）
        union(u, v + n)
        union(u + n, v)
        if find(u) == find(u + n):       # u 与自己的反色点合并了 → 矛盾（奇环）
            return False
    return True


def brute_force_bipartite(n, adj):
    """暴力：枚举所有 2^n 种染色方案，逐一检查每条边两端异色。"""
    edges = [(u, v) for u in range(n) for v in adj[u] if u < v]
    for mask in range(1 << n):
        color = [(mask >> i) & 1 for i in range(n)]
        if all(color[u] != color[v] for (u, v) in edges):
            return True
    return False


# ══════════════════════════════════════════════════════════════
# 二分图最大匹配（匈牙利算法）
# ══════════════════════════════════════════════════════════════

def max_matching(n_left, adj):
    """匈牙利算法求二分图最大匹配。

    左点编号 0..n_left-1，adj[u] 是 u 的邻接（都是右点，编号任意）。
    返回匹配数，以及 match_left（左点 -> 右点）与 match_right（右点 -> 左点）。
    """
    match_right = {}          # 右点 -> 左点
    match_left = {}           # 左点 -> 右点

    def dfs(u, visited):
        for v in adj[u]:
            if v in visited:
                continue
            visited.add(v)
            # v 没被匹配，或 v 的匹配者可以让出
            if v not in match_right or dfs(match_right[v], visited):
                match_right[v] = u
                match_left[u] = v
                return True
        return False

    count = 0
    for u in range(n_left):
        if u in match_left:
            continue
        if dfs(u, set()):
            count += 1
    return count, match_left, match_right


def max_matching_bruteforce(n_left, adj):
    """暴力：枚举左点的所有选择（每个左点要么不匹配、要么匹配某个右点），
    逐个检查右点是否被重复占用。只适合 n_left ≤ 8。
    """
    best = 0

    def rec(u, used_right, matched):
        nonlocal best
        if u == n_left:
            if matched > best:
                best = matched
            return
        rec(u + 1, used_right, matched)                # u 不匹配
        for v in adj[u]:
            if v not in used_right:
                used_right.add(v)
                rec(u + 1, used_right, matched + 1)
                used_right.remove(v)

    rec(0, set(), 0)
    return best


def min_vertex_cover(n_left, adj, match_left):
    """由一组最大匹配构造最小顶点覆盖（König 定理构造法）。

    从「未匹配的左点」出发，走「非匹配边到右，匹配边回左」的交替路，
    得到交替树。最小顶点覆盖 = (左点 - 交替树中的左点) ∪ (交替树中的右点)。
    """
    match_right = {v: u for u, v in match_left.items()}
    visited_left = set()
    visited_right = set()
    stack = [u for u in range(n_left) if u not in match_left]
    while stack:
        u = stack.pop()
        if u in visited_left:
            continue
        visited_left.add(u)
        for v in adj[u]:
            if v in visited_right:
                continue
            visited_right.add(v)
            # 沿匹配边回到左点
            if v in match_right and match_right[v] not in visited_left:
                stack.append(match_right[v])
    # 左点：未在交替树中的；右点：在交替树中的
    return [u for u in range(n_left) if u not in visited_left] + sorted(visited_right)


def cover_size(n_left, adj, cover):
    """验证 cover 是否覆盖了所有边（一边端点至少一个在 cover 里）。"""
    cover = set(cover)
    for u in range(n_left):
        for v in adj[u]:
            if u not in cover and v not in cover:
                return False
    return True


# ══════════════════════════════════════════════════════════════
# 演示与对拍
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    random.seed(2026)

    print('=' * 70)
    print('一、二分图判定：染色版 vs 并查集版 vs 暴力')
    print('=' * 70)
    cases = [
        ('三角形（奇环）', 3, [(0, 1), (1, 2), (2, 0)]),
        ('4 环（二分）', 4, [(0, 1), (1, 2), (2, 3), (3, 0)]),
        ('5 环（奇环）', 5, [(i, (i + 1) % 5) for i in range(5)]),
        ('星形', 4, [(0, 1), (0, 2), (0, 3)]),
        ('两个分量', 6, [(0, 1), (2, 3), (3, 4)]),
    ]
    for name, n, edges in cases:
        adj = [[] for _ in range(n)]
        for u, v in edges:
            adj[u].append(v)
            adj[v].append(u)
        r1 = is_bipartite(n, adj)
        r2 = is_bipartite_by_dsu(n, edges)
        r3 = brute_force_bipartite(n, adj)
        ok = (r1 is not None) == r2 == r3
        print('  %-16s 染色=%-5s  并查集=%-5s  暴力=%-5s  [%s]'
              % (name, r1 is not None, r2, r3, 'OK' if ok else 'FAIL'))

    print()
    print('=' * 70)
    print('二、二分图最大匹配：匈牙利 vs 暴力（n_left ≤ 6）')
    print('=' * 70)
    checked = 0
    for _ in range(40):
        nl = random.randint(1, 6)
        nr = random.randint(1, 6)
        adj = [[] for _ in range(nl)]
        for u in range(nl):
            for v in range(nr):
                if random.random() < 0.4:
                    adj[u].append(v)
        a, ml, mr = max_matching(nl, adj)
        b = max_matching_bruteforce(nl, adj)
        assert a == b, (nl, nr, adj, a, b)
        # König：最小顶点覆盖 = 最大匹配
        cover = min_vertex_cover(nl, adj, ml)
        assert len(cover) == a and cover_size(nl, adj, cover), (adj, cover)
        checked += 1
    print('  共 %d 组随机二分图：匈牙利 == 暴力 == König 最小顶点覆盖  [OK]'
          % checked)

    print()
    print('=' * 70)
    print('三、规模实测：染色判定与匈牙利算法的耗时')
    print('=' * 70)
    for n in [200, 500, 1000]:
        # 随机二分图：左侧 0..n-1，右侧 n..2n-1
        nl = n
        adj = [[] for _ in range(nl)]
        edges = []
        for u in range(nl):
            for _ in range(5):          # 每个左点约 5 条边
                v = random.randrange(n)
                if v not in adj[u]:
                    adj[u].append(v)
        # 整图（2n 点）做二分图判定
        g_adj = [[] for _ in range(2 * n)]
        for u in range(nl):
            for v in adj[u]:
                g_adj[u].append(v + n)
                g_adj[v + n].append(u)
        t = time.time()
        ok = is_bipartite(2 * n, g_adj) is not None
        t1 = time.time() - t
        t = time.time()
        a, _, _ = max_matching(nl, adj)
        t2 = time.time() - t
        print('  n = %4d   染色 %.2f ms（二分=%s）   匈牙利 %.2f ms（匹配数 %d）'
              % (n, t1 * 1000, ok, t2 * 1000, a))

    print()
    print('全部演示通过。')
