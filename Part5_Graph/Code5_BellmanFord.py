"""Bellman-Ford 算法：单源最短路径（支持负权边）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

与 Dijkstra 的区别：
  - Dijkstra 基于贪心，一旦某点被确定就永不再改，因此不能有负权边；
  - Bellman-Ford 每轮都对「所有边」做一次松弛，最多 V-1 轮，
    因此允许负权边，并且能检测出负权环。

为什么最多 V-1 轮：
  最短路径最多经过 V 个点、V-1 条边。每完整松弛一轮，至少能确定
  「按边数分层」的一层结果，所以 V-1 轮必然收敛。
  若第 V 轮仍有边能被松弛，说明存在负权环（可以无限绕圈变小）。

时间复杂度 O(V*E)，空间 O(V)。
"""

INF = float('inf')


def bellman_ford(n, edges, start):
	"""返回 (dist, has_negative_cycle)

	edges: [(u, v, w), ...]  有向边，权重可为负
	start: 源点编号
	"""
	dist = [INF] * n

	# 源点到自己的距离是 0（即使源点不在任何边里也要设）
	dist[start] = 0

	# 最多做 n-1 轮松弛
	for _ in range(n - 1):
		changed = False
		for u, v, w in edges:
			if dist[u] == INF:
				continue          # 到不了 u，也就无法从 u 出发松弛
			if dist[u] + w < dist[v]:
				dist[v] = dist[u] + w
				changed = True

		if not changed:
			break                 # 提前收敛，后面的轮次没有意义

	# 第 n 轮：如果还能松弛，说明有负权环
	negative_cycle = False
	for u, v, w in edges:
		if dist[u] != INF and dist[u] + w < dist[v]:
			negative_cycle = True
			break

	return dist, negative_cycle


if __name__ == "__main__":
	# 5 个点的有向图，其中 4->1 是负权边：
	#
	#      (6)        (5)        (1)
	#   0 -----> 1 -------> 3 -------> 4
	#   |        ^                       |
	#   |(7)     |(2)                    |(-2)
	#   v        |                       |
	#   2 -------+                       |
	#   ^                                |
	#   +--------------------------------+
	#            （4 -> 1，权重 -2）
	#
	# 边表：
	#   0->1 权重  6
	#   0->2 权重  7
	#   2->1 权重  2
	#   1->3 权重  5
	#   3->4 权重  1
	#   4->1 权重 -2   ← 唯一的负权边，构成环 1->3->4->1
	edges = [
		(0, 1, 6),
		(0, 2, 7),
		(2, 1, 2),
		(1, 3, 5),
		(3, 4, 1),
		(4, 1, -2),
	]

	n = 5
	print("── 边表 ──")
	for u, v, w in edges:
		print(f"  {u} -> {v}   权重 {w}")

	dist, neg = bellman_ford(n, edges, 0)

	print(f"\n── 从源点 0 出发的最短距离 ──")
	for i, d in enumerate(dist):
		print(f"  到节点 {i}: {'不可达' if d == INF else d}")

	print(f"\n  是否存在负权环：{neg}")

	print("\n── 节点 1 的路径对比 ──")
	print("  直连 0->1           = 6")
	print("  走 0->2->1          = 7+2 = 9（更贵）")
	print("  走 0->1->3->4->1    = 6+5+1-2 = 10（绕一圈，靠负边省了 2，还是更贵）")
	print(f"  最终 dist[1] = {dist[1]}，"
		  f"{'✓ 取直连 6' if dist[1] == 6 else '✗'}")

	print("\n── 负权边真正起作用的例子 ──")
	# 这次让负边足够大，绕路才划算：
	#   0 -> 1 = 10
	#   0 -> 2 = 3,  2 -> 1 = 1   =>  0->2->1 = 4
	neg_edges = [(0, 1, 10), (0, 2, 3), (2, 1, 1)]
	d0, _ = bellman_ford(3, neg_edges, 0)
	print("  0->1 直连 10，但 0->2->1 = 3+1 = 4")
	print(f"  dist[1] = {d0[1]}  {'✓' if d0[1] == 4 else '✗'}")

	print("\n  再看一条会让 Dijkstra 出错的经典结构：")
	# Dijkstra 从 0 出发会先确定 1（距离 1），之后 1->2 的负边无法回头修正。
	classic = [(0, 1, 1), (0, 2, 2), (1, 2, -5)]
	dc, _ = bellman_ford(3, classic, 0)
	print("    0->1(1), 0->2(2), 1->2(-5)")
	print(f"    dist[2] 应为 1+(-5) = -4，Bellman-Ford 得到 {dc[2]}  "
		  f"{'✓' if dc[2] == -4 else '✗'}")
	print("    （Dijkstra 会先把 1 定死，再看到 1->2 的负边也无法修正 2，")
	print("      因为它的贪心前提被负权破坏了）")

	print("\n── 负权环检测演示 ──")
	# 1->2 = 1, 2->3 = -2, 3->1 = -1，绕一圈净 -2
	bad_edges = [(0, 1, 4), (1, 2, 1), (2, 3, -2), (3, 1, -1)]
	_, neg2 = bellman_ford(4, bad_edges, 0)
	print("  边：0->1(4), 1->2(1), 2->3(-2), 3->1(-1)")
	print("  1->2->3->1 一圈 = 1-2-1 = -2，是负环")
	print(f"  has_negative_cycle = {neg2}  "
		  f"{'✓ 检出' if neg2 else '✗ 漏检'}")

	print("\n── 单点图（无边）──")
	d3, neg3 = bellman_ford(1, [], 0)
	print(f"  dist = {d3}，负环 = {neg3}")
