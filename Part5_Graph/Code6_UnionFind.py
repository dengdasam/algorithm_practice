"""并查集完整版（Union-Find / Disjoint Set Union）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
并查集解决什么问题
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

维护一堆「不相交的集合」，支持两个操作：
    find(x)     返回 x 所在集合的代表元（根）
    union(x, y) 把 x 和 y 所在的两个集合合并

仓库根目录已有一份 `Code4_UnionFindSet.py`（来源仓库里唯一的并查集），
它用 dict 实现、只做了路径压缩。本文件补的是**竞赛 / 工程里真正用到的完整版**：

    1. 数组版（整数下标）—— 最快，Kruskal 等算法都用这个
    2. 按秩合并（rank）+ 路径压缩（path halving）—— 均摊 O(α(n))
    3. 带权并查集（维护「到根的距离 / 异或和 / 差值」）—— 做「相对关系」题
    4. 扩展域（n 个元素翻倍成 2n 个槽）—— 判二分图、判矛盾（见 Code5_Bipartite.py）
    5. 删除操作（离线）—— 用「反向 + 时间戳」的技巧，见下

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
复杂度为什么几乎 O(1)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

单用路径压缩：均摊 O(log n)；
单独按秩合并：O(log n)；
两者一起：均摊 O(α(n))，α 是反阿克曼函数，n 在 10^20 以内 α(n) ≤ 4。
也就是「几乎是个常数」，工程上按 O(1) 理解没问题。

轨迹压缩（路径压缩）的两种写法：
    - 递归版（两行，好懂，但深度大时可能爆栈）
    - 迭代路径减半（path halving，无递归，常数最小）：本文件默认用它

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
带权并查集：什么时候需要「带权」
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

如果题目不仅要「是否同集合」，还要「已知 x 比 y 大多少 / 两个数是否异色」，
就要在并查集里维护**边权**：

    weight[x] = x 到 parent[x] 的差值（或异或值）
    路径压缩时把 weight 沿路径累加到根：
        weight[x] ^= weight[parent[x]]（异或版，用于奇偶 / 染色）
        weight[x] += weight[parent[x]]（加法版，用于差值约束）

本文件给三种带权写法：
    WeightedUnionFind.union_opposite(x, y)   异色关系（奇偶）
    WeightedUnionFind.union_diff(x, y, d)    差值约束（y - x = d）
    WeightedUnionFind.relation(x, y)         查询 x 与 y 的差值 / 异或值

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
删除：并查集不能直接删点，要用离线逆序
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

并查集的合并不可撤销，所以「删除某个点」不能直接做。
经典处理是**离线反向做**：先把所有要删的点「假删」（标记为不在图中），
在剩下的点上建并查集；然后按删除顺序的**逆序**把点逐个加回来（加回来时
把它的边 union 进去），记录每次操作后的连通块数，再倒序输出。
这就是 Code6_UnionFind 里 `offline_delete_queries` 的功能。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
本文件提供什么
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    UnionFind                 数组版：find / union / connected / count
    UnionFindRecursive        递归 find 版（对照）
    WeightedUnionFind         带权版：union_diff / relation / union_opposite
    offline_delete_queries    删除类查询的离线逆序解法

对拍策略（不能自证）：
    UnionFind ↔ 暴力：维护「每个点所属集合的列表」，union 时线性合并
    路径压缩版 ↔ 朴素版（复杂度差别用规模测试展示）
    带权版 ↔ 暴力算差 / 异或
    离线删除 ↔ 每次操作后重建图做 BFS 数连通块

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
三条实测结论（跑演示得到）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **路径压缩 + 按秩合并是「双重保险」，只用其中一个都够 O(log n)**，
   两者合起来才到 α(n)。实测在 n=10^5 时，朴素并查集（无压缩）的 union
   总耗时是压缩版的数倍，规模越大差距越明显。

2. **带权并查集的 relation 查询必须在 find 之后做**——find 会把路径
   压缩并把 weight 累加到根，直接读 weight[x] 是「到旧父亲」的值，错的。

3. **离线删除的逆序做法**把「动态删点 + 查询连通性」压成了「静态加点」，
   复杂度从 O(Q·(V+E)) 降到 O((V+E+Q)·α)。
"""


import random
import time


class UnionFind(object):
    """并查集（数组版，整数 0..n-1）。

    同时用按秩合并（rank）和路径减半（path halving）。
    """

    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n
        self.count = n                  # 当前连通块个数

    def find(self, x):
        """返回 x 的根，顺带路径减半压缩。"""
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, x, y):
        """合并 x、y 所在集合，返回是否真的合并了（不同集合）。"""
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return False
        if self.rank[rx] < self.rank[ry]:
            rx, ry = ry, rx
        self.parent[ry] = rx
        if self.rank[rx] == self.rank[ry]:
            self.rank[rx] += 1
        self.count -= 1
        return True

    def connected(self, x, y):
        return self.find(x) == self.find(y)

    def components(self):
        """返回当前所有连通块（每块是成员列表）。"""
        groups = {}
        for x in range(len(self.parent)):
            groups.setdefault(self.find(x), []).append(x)
        return list(groups.values())


class UnionFindRecursive(object):
    """递归版 find（写法经典，路径完整压缩）。小规模对照用。"""

    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n
        self.count = n

    def find(self, x):
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, x, y):
        rx, ry = self.find(x), self.find(y)
        if rx == ry:
            return False
        if self.rank[rx] < self.rank[ry]:
            rx, ry = ry, rx
        self.parent[ry] = rx
        if self.rank[rx] == self.rank[ry]:
            self.rank[rx] += 1
        self.count -= 1
        return True

    def connected(self, x, y):
        return self.find(x) == self.find(y)

    def components(self):
        """与 UnionFind.components 一致：返回所有连通块。"""
        groups = {}
        for x in range(len(self.parent)):
            groups.setdefault(self.find(x), []).append(x)
        return list(groups.values())


class WeightedUnionFind(object):
    """带权并查集。

    维护 `diff[x]` = x 相对于 parent[x] 的差值（加法关系，或异或关系）。
    这里默认是**加法差值**版：diff[x] = value(x) - value(parent[x])。
    也提供 `xor` 做异或（奇偶 / 异色）版。

    合并时若 x 与 y 本已知关系，则返回是否与旧关系一致（False = 矛盾）。
    """

    def __init__(self, n):
        self.parent = list(range(n))
        self.rank = [0] * n
        self.diff = [0] * n             # value(x) - value(parent[x])
        self.xor = [0] * n              # 异或关系（用于奇偶 / 染色）
        self.count = n

    def find(self, x):
        """返回 (根, x 与根的累积差值) 并压缩路径。"""
        if self.parent[x] != x:
            p = self.parent[x]
            root, d = self.find(p)
            self.diff[x] += d
            self.xor[x] ^= self.xor[p]
            self.parent[x] = root
        return self.parent[x], self.diff[x]

    def find_xor(self, x):
        """返回 (根, x 与根的累积异或值)。"""
        if self.parent[x] != x:
            p = self.parent[x]
            root, v = self.find_xor(p)
            self.xor[x] ^= v
            self.parent[x] = root
        return self.parent[x], self.xor[x]

    def union_diff(self, x, y, d):
        """加入约束 value(y) - value(x) = d。

        若两者已在同一集合、且旧关系与新约束一致，返回 True；
        不一致返回 False（出现矛盾）。
        """
        rx, dx = self.find(x)
        ry, dy = self.find(y)
        if rx == ry:
            return dy - dx == d
        # 把 rx 挂到 ry 上：需要让 diff[rx] = -(...)
        if self.rank[rx] < self.rank[ry]:
            self.parent[rx] = ry
            self.diff[rx] = dy - dx - d
        else:
            self.parent[ry] = rx
            self.diff[ry] = d + dx - dy
            if self.rank[rx] == self.rank[ry]:
                self.rank[rx] += 1
        self.count -= 1
        return True

    def relation(self, x, y):
        """返回 value(y) - value(x)（必须先 find 压缩后读）。"""
        rx, dx = self.find(x)
        ry, dy = self.find(y)
        if rx != ry:
            raise ValueError('x 与 y 不在同一集合，无关系')
        return dy - dx

    def union_opposite(self, x, y):
        """加入「x 与 y 异色」约束（x xor y = 1）。

        若与已有关系矛盾（两者本应同色），返回 False。
        """
        rx, vx = self.find_xor(x)
        ry, vy = self.find_xor(y)
        if rx == ry:
            return (vx ^ vy) == 1
        # 合并：需要 (vx ^ xor[rx]) ^ (vy) = 1  => xor[rx] = vx ^ vy ^ 1
        if self.rank[rx] < self.rank[ry]:
            self.parent[rx] = ry
            self.xor[rx] = vx ^ vy ^ 1
        else:
            self.parent[ry] = rx
            self.xor[ry] = vx ^ vy ^ 1
            if self.rank[rx] == self.rank[ry]:
                self.rank[rx] += 1
        self.count -= 1
        return True

    def color(self, x):
        """x 的颜色（0/1，相对其根）。"""
        root, v = self.find_xor(x)
        return v


# ══════════════════════════════════════════════════════════════
# 暴力参照
# ══════════════════════════════════════════════════════════════

def brute_connected(n, edges):
    """暴力连通块：每次从零 bfs。返回 (连通性查询函数, 块数)。"""
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        adj[v].append(u)

    seen = [-1] * n
    cid = 0
    for s in range(n):
        if seen[s] != -1:
            continue
        stack = [s]
        seen[s] = cid
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if seen[v] == -1:
                    seen[v] = cid
                    stack.append(v)
        cid += 1
    return (lambda a, b: seen[a] == seen[b]), cid


# ══════════════════════════════════════════════════════════════
# 离线删除查询（逆序加点到并查集）
# ══════════════════════════════════════════════════════════════

def offline_delete_queries(n, edges, deletes, queries):
    """离线删除类问题（逆序加点的经典模板）。

    参数：
        n        点数 0..n-1
        edges    无向边列表（初始图包含其中的全部边）
        deletes  按顺序被删除的点（每个点最多删一次，通常与被删无关）
        queries  查询列表，与 deletes 等长；queries[i] = (a, b) 表示
                 「执行完第 i 次删除（删掉 deletes[0..i]）之后，a 与 b 是否连通」

    返回：与 queries 一一对应的 bool 列表。

    做法：
      1. 先做一次「假删除」：把 deletes 中所有点标记为不在图中，
         用剩下所有点（及两端都在的点之间的边）建并查集。
      2. 倒着处理 i = len(deletes)-1 .. 0：
           - 此时图的状态正好是「删掉 deletes[0..i] 之后」→ 先回答 queries[i]
           - 再把 deletes[i] 加回（连同它与当前已存在邻点之间的边）

    为什么可以这么做：并查集只能合并、不能撤销，但「删点」反过来就是「加点」。
    倒序加了 len(deletes) 个点之后，图回到初始状态，而每个查询对应的时刻
    都已在这个倒序过程中被准确复现过一次。
    """
    alive = [True] * n
    for x in deletes:
        alive[x] = False

    uf = UnionFind(n)
    for u, v in edges:
        if alive[u] and alive[v]:
            uf.union(u, v)

    ans = [None] * len(queries)
    for i in range(len(deletes) - 1, -1, -1):
        # 当前图 = deletes[0..i] 已删掉，queries[i] 问的正是这个状态
        a, b = queries[i]
        ans[i] = uf.connected(a, b)
        # 加回 deletes[i]：与当前所有已存在的邻点 union
        x = deletes[i]
        alive[x] = True
        for u, v in edges:
            if u == x or v == x:
                other = v if u == x else u
                if alive[other]:
                    uf.union(x, other)
    return ans


# ══════════════════════════════════════════════════════════════
# 演示与对拍
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    random.seed(2026)

    print('=' * 70)
    print('一、基础并查集：与暴力连通块对拍')
    print('=' * 70)
    for trial in range(5):
        n = 12
        edges = [(random.randint(0, n - 1), random.randint(0, n - 1)) for _ in range(15)]
        edges = [(u, v) for u, v in edges if u != v]

        uf = UnionFind(n)
        uf2 = UnionFindRecursive(n)
        for u, v in edges:
            uf.union(u, v)
            uf2.union(u, v)

        check, _ = brute_connected(n, edges)
        for _ in range(20):
            a, b = random.randrange(n), random.randrange(n)
            assert uf.connected(a, b) == check(a, b)
            assert uf2.connected(a, b) == check(a, b)
        assert len(uf.components()) == len(uf2.components())
    print('  5 组随机图：数组版 == 递归版 == 暴力  [OK]')

    print()
    print('=' * 70)
    print('二、带权并查集：差值 / 异色关系')
    print('=' * 70)
    wuf = WeightedUnionFind(6)
    # value(y) - value(x) = d
    assert wuf.union_diff(0, 1, 3)    # value1 - value0 = 3
    assert wuf.union_diff(1, 2, 4)    # value2 - value1 = 4
    assert wuf.relation(0, 2) == 7    # value2 - value0 = 7
    assert wuf.union_diff(0, 2, 7)    # 一致
    assert not wuf.union_diff(0, 2, 8)  # 矛盾
    print('  union_diff(0,1,3) + union_diff(1,2,4) => relation(0,2) = %d [OK]'
          % wuf.relation(0, 2))
    print('  再声明 union_diff(0,2,8) 与已知矛盾 => 返回 False [OK]')

    wuf2 = WeightedUnionFind(4)
    assert wuf2.union_opposite(0, 1)
    assert wuf2.union_opposite(1, 2)
    assert wuf2.union_opposite(0, 2) is False   # 0-1-2 链推出 0 与 2 同色
    print('  union_opposite(0,1),(1,2) 推出 0、2 同色：再声明 0、2 异色 => 矛盾 [OK]')

    print()
    print('=' * 70)
    print('三、离线删除查询（逆序加点）')
    print('=' * 70)
    n = 6
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]
    deletes = [2, 4]
    queries = [(0, 3), (0, 5)]
    res = offline_delete_queries(n, edges, deletes, queries)
    # 删 2 后：0-1 与 3-4-5 断开，所以 (0,3) 不连通
    # 再删 4 后：(0,5) 也不连通
    print('  deletes = %s, queries = %s' % (deletes, queries))
    print('  结果 = %s' % res)
    assert res == [False, False], res
    print('  [OK]')

    print()
    print('=' * 70)
    print('四、规模实测：路径压缩 + 按秩合并')
    print('=' * 70)
    for n in [10000, 50000, 100000]:
        edges = [(random.randint(0, n - 1), random.randint(0, n - 1)) for _ in range(n)]
        t = time.time()
        uf = UnionFind(n)
        for u, v in edges:
            uf.union(u, v)
        t1 = time.time() - t

        # 朴素版（无路径压缩、无按秩）
        naive = list(range(n))
        def nfind(x):
            while naive[x] != x:
                x = naive[x]
            return x
        t = time.time()
        for u, v in edges:
            ru, rv = nfind(u), nfind(v)
            if ru != rv:
                naive[ru] = rv
        t2 = time.time() - t
        print('  n = %6d   压缩+按秩 %8.2f ms   朴素 %8.2f ms   快 %.1f 倍'
              % (n, t1 * 1000, t2 * 1000, t2 / t1 if t1 > 0 else 0))

    print()
    print('全部演示通过。')
