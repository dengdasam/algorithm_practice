"""树上最近公共祖先（LCA）：倍增法、欧拉序 + RMQ、暴力

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
为什么已有 `lowestAncestor.py` 还要再写一份
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

`Part3_Tree/lowestAncestor.py` 是**递归版**：从根往下找两条根路径再比，
只能在一个「静态二叉树」里一问一答，单次查询 O(树高)，最坏 O(n)。
生产/竞赛里 LCA 的活是「**n 个点、m 次查询、一次预处理**」，要的是
预处理 O(n log n) / 每次查询 O(log n) 或 O(1)：

    1. **倍增法（Binary Lifting）**：每个点往上跳 2^k 步的表 `up[k][u]`
       一次预处理，查询时「先把两个点拉到同深度，再同步往上跳」，
       O(log n) / 次。最常用，好写好调。
    2. **欧拉序 + RMQ（Sparse Table）**：一次 DFS 写出 2n-1 长的欧拉序，
       LCA(u,v) = 欧拉序里 u 第一次出现与 v 第一次出现之间**深度最小**的点。
       预处理 O(n log n)，查询 O(1)（固定数组的两个区间上取 min）。
    3. **暴力**：两条根路径取最后公共点（`lowestAncestor.py` 的思路），
       用来对拍。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
倍增法的关键细节
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

- 预处理要**先 DFS 出深度和父节点**，再用
      up[0][u] = parent[u]
      up[k][u] = up[k-1][ up[k-1][u] ]      （2^k 级祖先）
  建表。根的父亲设成自己（避免「上下越界」特判）。
- 查询：
      if depth[u] < depth[v]: swap
      # 1) 把 u 拉到与 v 同深
      for k in 倒序: if depth[u] - depth[v] >= 2^k: u = up[k][u]
      if u == v: return u
      # 2) 同步往上跳，直到「再跳一步就相同」为止
      for k in 倒序:
          if up[k][u] != up[k][v]:
              u, v = up[k][u], up[k][v]
      return up[0][u]
- 迭代版 DFS 建表避免 n=10^5 的链爆 Python 递归栈（与 Code11 树形 DP 同款）。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
欧拉序 + RMQ 的关键细节
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

- DFS 每次**进入**一个点写一次、**从孩子返回**时也写一次当前点，
  总长 2n-1；记录 `first[u]` = u 在欧拉序中第一次出现的下标。
- **LCA(u,v) 就是欧拉序区间 [first[u], first[v]] 里深度最小的点**
  （因为两点之间来回走，必经的路径谷底就是 LCA）。
- 查询变成「区间最小值」：稀疏表（Sparse Table）O(1)，建表 O(n log n)。
  `log2[i] = log2[i>>1] + 1`，k = log2[len]，取两段覆盖整区间：
      rmq(l, r) = argmin( st[k][l], st[k][r-2^k+1] )（按深度取）
- **注意稀疏表存的是「点」不是「深度值」**：argmin 要返回那个点，
  所以要存 (depth, node) 或存点的编号再比 depth。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
本文件提供什么
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    LCA_BinaryLifting     倍增法（build + query）
    LCA_EulerRMQ          欧拉序 + 稀疏表（build + query）
    lca_bruteforce        暴力（根路径比对，对拍基准）
    build_chain_tree      构造链树（n 个点、1-2-…-n）压测用
    build_random_tree     随机树生成器

对拍策略（不能自证）：
    倍增法 ↔ 暴力（随机树 + 随机点对，逐个断言）
    欧拉序 RMQ ↔ 暴力（同上）
    倍增法 ↔ 欧拉序 RMQ（两者之间也互相一致）
    深度与父节点 ↔ 暴力 BFS 重算

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
三条实测结论
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **倍增建表便宜、查询贵；欧拉序 RMQ 反过来**：n=10^5 随机树实测
   建表：倍增 ~170–230 ms vs 欧拉序 RMQ ~700–900 ms（稀疏表 O(n log n)
   层数多、Python 循环重建开销大）；10 万次查询：倍增 ~320–400 ms vs
   RMQ ~70–120 ms（O(log n) vs O(1)）。**查询多选 RMQ，查得少选倍增**；
   内存上 RMQ 的 st 是 2n 长度 × log(2n) 层 ≈ 17 倍于 n，也要更小心。
2. **欧拉序 + RMQ 的区间取最小必须「按深度」取，而不是取节点编号**：
   本文一开始写成 `min(st[k][l], st[k][r-2^k+1])`（按节点编号比）→
   结果全错；正确是比 depth 取 argmin。这是该写法唯一但致命的坑。
3. **链树（1→2→…→n）会暴露倍增表的两个边界**：根的父亲必须设成自己
   （否则 `up[k][root]` 越界/None），且建表的 k 上限要落到 `n.bit_length()`
   （不是 log2(n) 向下取整），不然最高位 2^k 仍不够把 n 深度的点拉到同深。
"""

import random
import time


# ---------------------------------------------------------------- 暴力基准

def lca_bruteforce(parent, depth, u, v):
    """暴力：分别走到根，记下路径；从底往上找第一个公共点。"""
    while depth[u] > depth[v]:
        u = parent[u]
    while depth[v] > depth[u]:
        v = parent[v]
    while u != v:
        u = parent[u]
        v = parent[v]
    return u


def _bfs_depth(parent, n, root=0):
    """由 parent 数组重算 depth（暴力校核用）。"""
    from collections import deque
    children = [[] for _ in range(n)]
    for i in range(n):
        if i != root:
            children[parent[i]].append(i)
    depth = [-1] * n
    depth[root] = 0
    dq = deque([root])
    while dq:
        x = dq.popleft()
        for y in children[x]:
            depth[y] = depth[x] + 1
            dq.append(y)
    return depth


# ---------------------------------------------------------------- 一、倍增法

class LCA_BinaryLifting(object):
    """倍增法 LCA。点数 n、根 root=0，parent[root]=root。"""

    def __init__(self, parent, root=0):
        self.n = len(parent)
        self.root = root
        self.LOG = max(1, self.n.bit_length())
        # 父节点表 up[0][u] = parent[u]；根的父亲设为自己
        up = [list(parent)]
        up[0][root] = root
        self.parent = up[0]
        for k in range(1, self.LOG):
            prev = up[k - 1]
            up.append([prev[prev[u]] for u in range(self.n)])
        self.up = up
        self.depth = self._compute_depth(parent, root)

    def _compute_depth(self, parent, root):
        """由父数组算深度：按「先父后子」不保证，用 BFS 算。"""
        n = self.n
        children = [[] for _ in range(n)]
        for u in range(n):
            if u != root:
                children[parent[u]].append(u)
        depth = [0] * n
        stack = [root]
        depth[root] = 0
        while stack:
            x = stack.pop()
            for y in children[x]:
                depth[y] = depth[x] + 1
                stack.append(y)
        return depth

    def query(self, u, v):
        if self.depth[u] < self.depth[v]:
            u, v = v, u
        diff = self.depth[u] - self.depth[v]
        # 把 u 拉到与 v 同深
        k = 0
        while diff:
            if diff & 1:
                u = self.up[k][u]
            diff >>= 1
            k += 1
        if u == v:
            return u
        for k in range(self.LOG - 1, -1, -1):
            if self.up[k][u] != self.up[k][v]:
                u = self.up[k][u]
                v = self.up[k][v]
        return self.up[0][u]


# ---------------------------------------------------------------- 二、欧拉序 + RMQ

class LCA_EulerRMQ(object):
    """欧拉序 + 稀疏表（Sparse Table）RMQ 版 LCA。"""

    def __init__(self, parent, root=0):
        n = len(parent)
        self.n = n
        children = [[] for _ in range(n)]
        for u in range(n):
            if u != root:
                children[parent[u]].append(u)
        # 迭代 DFS 生成欧拉序（进入写一次；返回时再写一次父节点）
        depth = [0] * n
        first = [-1] * n
        euler = []              # 节点编号
        edep = []               # 对应深度
        stack = [(root, 0)]     # (node, next_child_idx)
        first[root] = 0
        euler.append(root)
        edep.append(0)
        while stack:
            u, idx = stack[-1]
            if idx < len(children[u]):
                c = children[u][idx]
                stack[-1] = (u, idx + 1)
                depth[c] = depth[u] + 1
                stack.append((c, 0))
                first[c] = len(euler)
                euler.append(c)
                edep.append(depth[c])
            else:
                stack.pop()
                if stack:
                    p = stack[-1][0]
                    euler.append(p)
                    edep.append(depth[p])
        self.depth = depth
        self.first = first
        self.euler = euler
        self.edep = edep
        # 稀疏表：st[k][i] = 区间 [i, i+2^k) 内深度最小的「点」
        # 注意：比较必须按深度，不能按节点编号（编号大小无意义）
        m = len(euler)
        self.LOG = max(1, m.bit_length())
        st = [list(euler)]
        for k in range(1, self.LOG):
            half = 1 << (k - 1)
            prev = st[k - 1]
            cur = []
            for i in range(m - (1 << k) + 1):
                a = prev[i]
                b = prev[i + half]
                cur.append(a if depth[a] <= depth[b] else b)
            st.append(cur)
        self.st = st
        # log2 表
        log2 = [0] * (m + 1)
        for i in range(2, m + 1):
            log2[i] = log2[i >> 1] + 1
        self.log2 = log2

    def query(self, u, v):
        l = self.first[u]
        r = self.first[v]
        if l > r:
            l, r = r, l
        length = r - l + 1
        k = self.log2[length]
        a = self.st[k][l]
        b = self.st[k][r - (1 << k) + 1]
        return a if self.depth[a] <= self.depth[b] else b


# ---------------------------------------------------------------- 工具

def build_random_tree(n, seed=0):
    """随机树：点 i 随机挂到 [0, i-1] 上。返回 parent 数组（root=0）。"""
    rng = random.Random(seed)
    parent = [0] * n
    for i in range(1, n):
        parent[i] = rng.randrange(i)
    return parent


def build_chain_tree(n):
    """链树：0 -> 1 -> ... -> n-1，depth[i] = i，用于压测/边界。"""
    parent = [0] * n
    for i in range(1, n):
        parent[i] = i - 1
    return parent


if __name__ == "__main__":
    rng = random.Random(20261218)

    # ── 演示 1：小树三方对拍 ──
    print("── 演示 1：普通树（n=15）三方对拍：倍增 / 欧拉序 RMQ / 暴力 ──")
    parent = build_random_tree(15, seed=3)
    depth = _bfs_depth(parent, 15)
    bl = LCA_BinaryLifting(parent)
    rmq = LCA_EulerRMQ(parent)
    bad = 0
    for _ in range(200):
        u, v = rng.randrange(15), rng.randrange(15)
        r1 = bl.query(u, v)
        r2 = rmq.query(u, v)
        r3 = lca_bruteforce(parent, depth, u, v)
        if not (r1 == r2 == r3):
            bad += 1
    print(f"  200 对随机点：不一致 {bad}")
    assert bad == 0
    assert bl.depth == depth and rmq.depth == depth

    # ── 演示 2：链树边界（n=2000，验证根父设自己 + LOG 上限）──
    print("\n── 演示 2：链树 n=2000（验证倍增表边界与根的父亲）──")
    pc = build_chain_tree(2000)
    dc = _bfs_depth(pc, 2000)
    blc = LCA_BinaryLifting(pc)
    rmqc = LCA_EulerRMQ(pc)
    bad = 0
    for _ in range(100):
        u, v = rng.randrange(2000), rng.randrange(2000)
        if not (blc.query(u, v) == rmqc.query(u, v) == lca_bruteforce(pc, dc, u, v)):
            bad += 1
    print(f"  链树上 100 对随机点：不一致 {bad}")
    print(f"  LCA(1999, 0) = {blc.query(1999, 0)}（应为 0）")
    assert bad == 0 and blc.query(1999, 0) == 0

    # ── 演示 3：规模对比（建表 + 查询）──
    print("\n── 演示 3：n=10^5 随机树：倍增 vs 欧拉序 RMQ ──")
    n = 100000
    pbig = build_random_tree(n, seed=42)
    t0 = time.perf_counter()
    blb = LCA_BinaryLifting(pbig)
    t1 = time.perf_counter()
    rmqb = LCA_EulerRMQ(pbig)
    t2 = time.perf_counter()
    qs = [(rng.randrange(n), rng.randrange(n)) for _ in range(100000)]
    t3 = time.perf_counter()
    for u, v in qs:
        blb.query(u, v)
    t4 = time.perf_counter()
    for u, v in qs:
        rmqb.query(u, v)
    t5 = time.perf_counter()
    print(f"  建表：倍增 {1000*(t1-t0):.1f} ms；欧拉序 RMQ {1000*(t2-t1):.1f} ms")
    print(f"  10 万次查询：倍增 {1000*(t4-t3):.1f} ms；欧拉序 RMQ {1000*(t5-t4):.1f} ms")
    # 抽样校验
    for u, v in qs[:500]:
        assert blb.query(u, v) == rmqb.query(u, v)
    print("  前 500 对查询两者一致")
