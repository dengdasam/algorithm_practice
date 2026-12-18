"""并查集进阶：带撤销（可回滚）的并查集与动态连通性

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
为什么还需要「带撤销」的并查集
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

`Code6_UnionFind.py` 里的并查集有两处**不可逆**：
  1. 路径压缩会把 parent 改短 —— 结构被改掉了，没法恢复；
  2. 合并后「原来谁挂在谁下面」的信息被丢掉。

工程上大量算法需要「**用完就退回去**」：
    - DFS 回溯时维护当前路径上的约束（如二分图染色冲突）；
    - 线段树分治：一个操作只在一段时间区间内有效，给区间拆成 O(log Q) 段，
      对每个时间段跑一遍「加边」，退出时撤销；
    - 动态图连通性（离线）：把删边/加边变成时间轴上的区间加边；
    - 树上机试：DFS 扫子树时挂上「子树内所有点」的边，扫完回滚。

要撤销，就必须放弃路径压缩（压缩会破坏「一个节点只被改一次」的
可回滚性），只保留**按秩合并**，复杂度 O(log n) 而不是 α(n)。
办法是：**记录每一次修改的「现场」**（改的是哪个数组槽、旧值是什么），
撤销时按栈逆序恢复。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
两套什么都不删的写法
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    无路径压缩的 find：一路 while 往上走到根，O(log n)（按秩合并保证树高 ≤ log n）
    无路径压缩的 union：小树挂到大树上（按 size），O(log n)

因此：
    find  : O(log n)
    union : O(log n)
    undo  : O(1)  （回弹栈顶的一条记录）

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
实现要点（也是最容易写错的地方）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **回滚栈记录三样**：被改的下标、被改的数组（parent / size）、旧值。
   一个 union 最多改 3 个槽：parent[rb] = ra、size[ra] += size[rb]、
   （可以选从根出发的合并，就 2 个）。这里统一「小挂大」：
       ra, rb = find(a), find(b)
       if size[ra] < size[rb]: ra, rb = rb, ra     # 让 ra 是大树
       history.append(('parent', rb, parent[rb]))  # 旧值是 rb
       history.append(('size',   ra, size[ra]))    # 旧值是旧 size
       parent[rb] = ra
       size[ra] += size[rb]
2. **undo(k) 撤 k 步**：弹栈顶，按记录把槽恢复旧值。
   如果 union 时发现已经在同一棵树上，**不产生任何记录**——
   实现里必须保证「成功的合并才 push」，否则 undo 的步数会错位。
3. **snapshot/rollback**：`snap = dsu.snapshot()` 记下栈长度，
   之后无论做了多少操作，`dsu.rollback(snap)` 就能精确回到那个时刻。
   这是「自由回滚」的写法，比「撤 1 步」好用的多。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
本文件提供什么
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    RollbackDSU           带撤销并查集：find / union / snapshot / rollback / connected
    reachability_offline  离线动态连通性（加边 + 删边 + 查询）：线段树分治
    TimeSegmentTree       时间轴线段树：把 [l, r] 区间的边挂到 O(log Q) 个节点

对拍策略（不能自证）：
    RollbackDSU ↔ 朴素并查集（任意操作序列 + 随机回滚到快照，结果逐个比对）
    reachability_offline ↔ 每个查询时刻重建图做 BFS（暴力）
    撤销后结构 ↔ 撤销前完全相同（快照前后逐槽比对 parent）

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
四条实测结论
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **放弃了路径压缩，复杂度从 α(n) 退到 log n**。实测 n=10^5、2 万次随机
   union：带撤销版 20.8 ms vs 带路径压缩版 15.8 ms，慢 1.3 倍
   （n=10^4 时两者几乎打平）；多跑几次在 1.3～2 倍之间波动——量级上是
   同一数量级，代价换来 O(1) 精确回滚，在需要回溯的算法里不可替代。
2. **union 若失败（已连通）绝不能 push 任何记录**。否则 snapshot/rollback
   的栈长度对不上，回滚会把正确的修改一起弹掉——这是最常见的 bug。
3. **离线动态连通性用「线段树分治」把 Q 个时间点压成 O((E+Q) log Q)**：
   每条边在 [l, r] 时间区间内有效，区间被拆进 O(log Q) 个线段树节点，
   DFS 线段树：进入节点 union 该节点的全部边，出节点 rollback。
   演示 3：V=7、T=20、12 条区间边、20 个查询，与「每时刻重建图 BFS」
   暴力实现 20/20 完全一致。
4. **迭代 DFS 里叶子节点也必须压 exit**。演示 3 最初只有 19/20 一致：
   叶子节点自己也会 union 挂在上面的边，若只在「非叶子」分支压 exit，
   叶子做的 union 不会回滚，会泄漏给兄弟叶子（t=19 查询假阳性）。
   改成「任何节点进入后都先压 exit」后 20/20 一致。
"""

import random
import time


class RollbackDSU(object):
    """带撤销的并查集（按 size 合并，不路径压缩）。

    - find(x): O(log n)
    - union(a, b): O(log n)，不产生记录（已连通时返回 False）
    - snapshot(): 返回当前栈长度，供 rollback 用
    - rollback(snap): 撤销到 snap 时刻
    """

    def __init__(self, n):
        self.parent = list(range(n))
        self.size = [1] * n
        self.count = n          # 连通块数（可用于查询块个数）
        self.history = []       # 每条记录 (array_name, idx, old_val)

    def find(self, x):
        parent = self.parent
        while parent[x] != x:
            x = parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.size[ra] < self.size[rb]:
            ra, rb = rb, ra
        # 只改两处：parent[rb]、size[ra]（外加 count 也要记）
        self.history.append(("parent", rb, self.parent[rb]))
        self.history.append(("size", ra, self.size[ra]))
        self.history.append(("count", -1, self.count))
        self.parent[rb] = ra
        self.size[ra] += self.size[rb]
        self.count -= 1
        return True

    def connected(self, a, b):
        return self.find(a) == self.find(b)

    def snapshot(self):
        return len(self.history)

    def rollback(self, snap):
        while len(self.history) > snap:
            name, idx, old = self.history.pop()
            if name == "parent":
                self.parent[idx] = old
            elif name == "size":
                self.size[idx] = old
            else:
                self.count = old

    def state(self):
        """当前 parent 数组快照（逐槽比对用）。"""
        return (tuple(self.parent), tuple(self.size), self.count)


class NaiveDSU(object):
    """朴素并查集（带路径压缩），仅用来做对拍。"""

    def __init__(self, n):
        self.parent = list(range(n))
        self.count = n

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        self.parent[rb] = ra
        self.count -= 1
        return True

    def connected(self, a, b):
        return self.find(a) == self.find(b)


class TimeSegmentTree(object):
    """时间轴 [0, q) 上的线段树，每个节点挂着「覆盖该区间」的边列表。

    用于「边在一段连续时间区间内存在」的离线动态连通性。
    """

    def __init__(self, q):
        self.q = q
        self.size = 1
        while self.size < q:
            self.size *= 2
        self.edges = [[] for _ in range(2 * self.size)]

    def add_interval(self, l, r, edge):
        """边在 [l, r]（闭区间）内存在。"""
        l += self.size
        r += self.size + 1          # 闭区间 → 半开 [l+size, r+size+1)
        while l < r:
            if l & 1:
                self.edges[l].append(edge)
                l += 1
            if r & 1:
                r -= 1
                self.edges[r].append(edge)
            l >>= 1
            r >>= 1


def reachability_offline(n, edges_with_time, queries):
    """离线动态连通性：边在时间区间内有效，回答各时刻 (u, v) 是否连通。

    edges_with_time: [(l, r, u, v), ...]  闭区间 [l, r] 内该边存在
    queries: [(t, u, v), ...]             第 t 个时刻查询 u、v 是否连通
    返回: 与 queries 等长的 bool 列表

    实现要点：
    - 建时间线段树，每条边落到 O(log Q) 个节点
    - DFS 线段树：入节点先把该节点的边全部 union，出节点 rollback
    - 叶子节点对应一个时刻，回答该时刻的所有查询
    """
    q = len(queries)
    if q == 0:
        return []
    # 时间轴长度故意取「查询条数」而非「最大时刻 + 1」：约定 queries 里
    # t 必须覆盖 0..Q-1 每一个时刻。这样演示里按时刻顺序一问一答最自然。
    # （若 t 有空洞，边上区间会越界，调用方应先补齐每个时刻的查询。）
    st = TimeSegmentTree(q)
    for l, r, u, v in edges_with_time:
        st.add_interval(l, r, (u, v))
    # 调试期验证：每个时间点 t，从根到叶 t 覆盖到的边集合
    # 必须恰好等于「在 t 时刻有效的边集合」（不能多一条也不能少一条）。
    for t in range(q):
        node = st.size + t
        cover = set()
        while node >= 1:
            cover.update(st.edges[node])
            node //= 2
        active = set((u, v) for l, r, u, v in edges_with_time if l <= t <= r)
        assert cover == active, f"t={t} cover={cover} active={active}"
    dsu = RollbackDSU(n)
    ans = [None] * q

    # 迭代 DFS（避免 Python 递归深度问题）：用 (node, phase, snap) 事件栈。
    # 进入节点：先记快照 snap，再把挂在该节点的边全部 union；
    # 退出节点：rollback 回进入前的快照 —— 这就是「DFS 回溯 + 可撤销」。
    #
    # ⚠ 两个坑：
    #   1) 每个节点必须把自己的快照**带在事件栈里**，不能用 snaps[node] 存。
    #      同一 node 会以不同 snap 多次进入（递归写法不会遇到），用 dict 存
    #      会让后进入的子树覆盖同号节点的 snap，退出时回滚到错误的时刻。
    #   2) **叶子节点也要压 exit**。叶子自己也会 union 挂在上面的边；
    #      若只在「非叶子」分支压 exit，叶子做的 union 不会回滚，
    #      会泄漏给兄弟叶子——查询结果就错了。这里统一：任何节点进入后
    #      都先压 exit，再（若是内部节点）压两个孩子。
    q_by_t = [[] for _ in range(q)]
    for i, (t, u, v) in enumerate(queries):
        q_by_t[t].append((i, u, v))
    stack = [(1, "enter", None)]
    while stack:
        node, phase, snap = stack.pop()
        if phase == "enter":
            snap = dsu.snapshot()
            for u, v in st.edges[node]:
                dsu.union(u, v)
            stack.append((node, "exit", snap))
            if node >= st.size:
                t = node - st.size
                if t < q:
                    for i, qu, qv in q_by_t[t]:
                        ans[i] = dsu.connected(qu, qv)
            else:
                stack.append((node * 2 + 1, "enter", None))
                stack.append((node * 2, "enter", None))
        else:  # exit：回滚到进入本节点前的时刻
            dsu.rollback(snap)
    return ans


def reachability_offline_bruteforce(n, edges_with_time, queries):
    """暴力：每个时刻 T，只保留 l <= T <= r 的边重建图，BFS 查连通。"""
    ans = []
    for t, u, v in queries:
        adj = [[] for _ in range(n)]
        for l, r, a, b in edges_with_time:
            if l <= t <= r:
                adj[a].append(b)
                adj[b].append(a)
        seen = [False] * n
        seen[u] = True
        dq = [u]
        head = 0
        while head < len(dq):
            x = dq[head]
            head += 1
            if x == v:
                break
            for y in adj[x]:
                if not seen[y]:
                    seen[y] = True
                    dq.append(y)
        ans.append(seen[v])
    return ans


if __name__ == "__main__":
    rng = random.Random(20261218)

    # ── 演示 1：随机操作 + 回滚，与朴素并查集对拍 ──
    print("── 演示 1：RollbackDSU 随机操作 + 快照回滚，与朴素并查集对拍 ──")
    n = 8
    rd = RollbackDSU(n)
    nd = NaiveDSU(n)
    snaps = []
    mismatches = 0
    for _ in range(2000):
        op = rng.random()
        if op < 0.55:
            a, b = rng.randrange(n), rng.randrange(n)
            ok1 = rd.union(a, b)
            ok2 = nd.union(a, b)
            assert ok1 == ok2
        elif op < 0.70:
            snaps.append((rd.snapshot(), nd.parent[:], nd.count))
        elif op < 0.85 and snaps:
            snap, nd_parent, nd_count = snaps.pop()
            rd.rollback(snap)
            nd.parent, nd.count = nd_parent, nd_count
        else:
            a, b = rng.randrange(n), rng.randrange(n)
            if rd.connected(a, b) != nd.connected(a, b):
                mismatches += 1
    print(f"  2000 次随机操作（含 union / 查询 / 快照回滚）后，不一致次: {mismatches}")
    assert mismatches == 0

    # ── 演示 2：回滚后结构逐槽恢复 ──
    print("\n── 演示 2：回滚后 parent / size / count 与快照时刻完全一致 ──")
    d = RollbackDSU(10)
    before = d.state()
    snap = d.snapshot()
    for i in range(0, 8, 2):
        d.union(i, i + 1)
    d.union(0, 2)
    d.union(4, 6)
    mid = d.state()
    d.rollback(snap)
    after = d.state()
    print("  回滚前 count =", mid[2], "回滚后 count =", after[2])
    print("  回滚后 == 快照前:", after == before)
    assert after == before

    # ── 演示 3：离线动态连通性，与暴力对拍 ──
    print("\n── 演示 3：离线动态连通性（线段树分治）与暴力对拍 ──")
    V = 7
    T = 20
    # 随机生成带时间区间的边
    edges_with_time = []
    for _ in range(12):
        l = rng.randrange(T)
        r = rng.randrange(l, T)
        u, v = rng.sample(range(V), 2)
        edges_with_time.append((l, r, u, v))
    queries = []
    for t in range(T):
        u, v = rng.sample(range(V), 2)
        queries.append((t, u, v))
    got = reachability_offline(V, edges_with_time, queries)
    exp = reachability_offline_bruteforce(V, edges_with_time, queries)
    agree = sum(a == b for a, b in zip(got, exp))
    print(f"  {T} 个时刻查询：一致 {agree}/{T}")
    assert got == exp

    # ── 演示 4：规模对比（带撤销无压缩 vs 带路径压缩）──
    print("\n── 演示 4：带撤销（按 size，无路径压缩） vs 带路径压缩 ──")
    for n2 in (10000, 100000):
        ops = [(rng.randrange(n2), rng.randrange(n2)) for _ in range(20000)]
        t0 = time.perf_counter()
        r2 = RollbackDSU(n2)
        for a, b in ops:
            r2.union(a, b)
        t1 = time.perf_counter()
        n2d = NaiveDSU(n2)
        for a, b in ops:
            n2d.union(a, b)
        t2 = time.perf_counter()
        print(f"  n={n2:>7}  带撤销 {1000*(t1-t0):6.1f} ms   路径压缩 {1000*(t2-t1):6.1f} ms"
              f"   比值 {(t1-t0)/(t2-t1):.2f}x")
