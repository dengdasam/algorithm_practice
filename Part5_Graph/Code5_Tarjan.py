"""Tarjan 算法：强连通分量（SCC）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

强连通分量：有向图中的一个极大点集，其中任意两点互相可达。
  - 无向图的对应概念叫「连通分量」，用 BFS/DFS 就能求；
  - 有向图因为边有方向，必须用 Tarjan 或 Kosaraju。

Tarjan 的核心是三个值：
  dfn[u]  第一次访问 u 的时间戳
  low[u]  u 及其子树能「回边」到达的最小 dfn
  stack   当前正在访问、尚未归入任何 SCC 的点

当 dfn[u] == low[u] 时，说明 u 是这个 SCC 的「根」，
此时把栈中 u 及其之上的点全部弹出，就是同一个 SCC。

时间复杂度 O(V + E)，一次 DFS 完成。

典型用途：
  - 判断有向图是否强连通
  - 缩点（把每个 SCC 压成一个点，得到 DAG，再跑拓扑排序 / DP）

注意：《算法导论》里 Tarjan 用的是 0-based 数组；这里也统一用 0-based。
"""
import sys

sys.setrecursionlimit(10000)


def tarjan(n, adj):
	"""返回 SCC 列表，每个 SCC 是节点编号的 list（按发现顺序）

	adj: adj[u] = [v1, v2, ...] 表示 u -> vi 有一条边
	"""
	dfn = [-1] * n          # -1 表示未访问
	low = [0] * n
	stack = []
	on_stack = [False] * n
	sccs = []
	timer = [0]

	def dfs(u):
		dfn[u] = low[u] = timer[0]
		timer[0] += 1
		stack.append(u)
		on_stack[u] = True

		for v in adj[u]:
			if dfn[v] == -1:
				dfs(v)
				low[u] = min(low[u], low[v])
			elif on_stack[v]:
				# 回边：连到仍在栈中的点
				low[u] = min(low[u], dfn[v])

		# u 是这个 SCC 的根
		if low[u] == dfn[u]:
			comp = []
			while True:
				w = stack.pop()
				on_stack[w] = False
				comp.append(w)
				if w == u:
					break
			sccs.append(comp)

	for u in range(n):
		if dfn[u] == -1:
			dfs(u)

	return sccs


def is_strongly_connected(n, adj):
	"""整张图是否强连通（只剩一个 SCC）"""
	if n == 0:
		return True
	return len(tarjan(n, adj)) == 1


def condense(n, adj, sccs):
	"""缩点：把每个 SCC 压成一个点，返回 (新图邻接表, 每个旧点所属的 SCC 编号)

	缩点后的图一定是 DAG（否则那些点本该属于同一个 SCC）。
	"""
	comp_id = [0] * n
	for i, comp in enumerate(sccs):
		for v in comp:
			comp_id[v] = i

	new_adj = [set() for _ in range(len(sccs))]
	for u in range(n):
		for v in adj[u]:
			if comp_id[u] != comp_id[v]:
				new_adj[comp_id[u]].add(comp_id[v])

	return [sorted(s) for s in new_adj], comp_id


def brute_force_scc(n, adj):
	"""暴力求 SCC：对每个点做 DFS 得到可达集，互相可达的点归为一组"""
	reach = []
	for s in range(n):
		seen = set()
		stack = [s]
		while stack:
			u = stack.pop()
			if u in seen:
				continue
			seen.add(u)
			for v in adj[u]:
				if v not in seen:
					stack.append(v)
		reach.append(seen)

	# 并查集式合并：i 与 j 互相可达则归为一组
	group = list(range(n))
	def find(x):
		while group[x] != x:
			group[x] = group[group[x]]
			x = group[x]
		return x
	def union(a, b):
		ra, rb = find(a), find(b)
		if ra != rb:
			group[rb] = ra

	for i in range(n):
		for j in range(n):
			if i != j and j in reach[i] and i in reach[j]:
				union(i, j)

	buckets = {}
	for i in range(n):
		buckets.setdefault(find(i), []).append(i)

	return sorted(buckets.values(), key=lambda c: min(c))


def _is_dag(adj):
	"""用 Kahn 拓扑排序判断是否为 DAG"""
	n = len(adj)
	indeg = [0] * n
	for u in range(n):
		for v in adj[u]:
			indeg[v] += 1

	from collections import deque
	q = deque([i for i in range(n) if indeg[i] == 0])
	seen = 0
	while q:
		u = q.popleft()
		seen += 1
		for v in adj[u]:
			indeg[v] -= 1
			if indeg[v] == 0:
				q.append(v)

	return seen == n


if __name__ == "__main__":
	# 经典示例：两个 SCC 组成的图
	#
	#   {0,1,2} 互相可达（0->1->2->0）
	#   {3,4}   互相可达（3->4->3）
	#   并且 2 -> 3 有条单向边，把两个分量连成一个 DAG
	#
	#      0 ---> 1
	#      ^      |
	#      |      v
	#      2 <----+        2 -> 0 构成闭环
	#      |
	#      v
	#      3 <==> 4       3 -> 4, 4 -> 3 构成第二个闭环
	adj = [
		[1],        # 0 -> 1
		[2],        # 1 -> 2
		[0, 3],     # 2 -> 0（闭环）, 2 -> 3（去另一个分量）
		[4],        # 3 -> 4
		[3],        # 4 -> 3
	]
	n = 5

	print("── 有向图边表 ──")
	for u in range(n):
		for v in adj[u]:
			print(f"  {u} -> {v}")

	sccs = tarjan(n, adj)
	print(f"\n── 强连通分量（共 {len(sccs)} 个）──")
	for i, comp in enumerate(sccs):
		print(f"  SCC{i}: {sorted(comp)}")

	bf = brute_force_scc(n, adj)
	mine = sorted([sorted(c) for c in sccs], key=lambda c: min(c))
	print(f"\n  与暴力解法一致：{'✓' if mine == bf else '✗'}")
	print(f"  （暴力结果：{bf}）")

	print(f"\n  整张图是否强连通：{is_strongly_connected(n, adj)}"
		  f"（应为 False，因为有两个 SCC）")

	print("\n── 缩点 ──")
	new_adj, comp_id = condense(n, adj, sccs)
	print(f"  每个点所属的 SCC：{comp_id}")
	print(f"  缩点后的图（{len(new_adj)} 个点）：")
	for u, vs in enumerate(new_adj):
		if vs:
			print(f"    {u} -> {vs}")
		else:
			print(f"    {u} -> （无出边）")
	print("  缩点后必定是 DAG：", "✓" if _is_dag(new_adj) else "✗")

	print("\n── 强连通的例子（一个环）──")
	ring = [[1], [2], [0]]
	print(f"  adj = {ring}")
	print(f"  SCC = {tarjan(3, ring)}  （应为一个分量含全部 3 点）")
	print(f"  is_strongly_connected = {is_strongly_connected(3, ring)}")

	print("\n── 无环图（每个点自成一个 SCC）──")
	line = [[1], [2], []]
	print(f"  adj = {line}")
	print(f"  SCC = {tarjan(3, line)}")

	print("\n── 空图 ──")
	print(f"  tarjan(0, []) = {tarjan(0, [])}")
