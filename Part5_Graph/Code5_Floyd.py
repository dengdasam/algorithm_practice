"""Floyd-Warshall 算法：多源最短路径

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

与本仓库已有的最短路算法的区别：
  - Code5_Dijkstra.py：单源、不能有负权边、基于贪心
  - 本文件：多源（一次算出任意两点间距离）、可以有负权边、
            但不能有负权环（有负权环则最短路无定义）

核心思想：动态规划
  设 dist[i][j] 表示 i 到 j 的当前最短距离。
  依次把每个点 k 当作「中转站」，尝试用 i->k->j 松弛 i->j：
      dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
  三层循环跑完，dist 就是任意两点间的最短距离。

时间复杂度 O(V^3)，空间 O(V^2)。
"""

INF = float('inf')


def floyd(n, matrix):
	"""返回 n 个点的全源最短路径矩阵

	matrix 是邻接矩阵：matrix[i][j] 为边权，无边用 INF。
	对角线上必须为 0。
	"""
	# 复制一份，不修改调用方的数据
	dist = [row[:] for row in matrix]

	for i in range(n):
		dist[i][i] = 0

	# k 必须是最外层循环 —— 这是 Floyd 的关键，
	# 写成内层就变成了错误算法。
	for k in range(n):
		for i in range(n):
			if dist[i][k] == INF:
				continue          # 剪枝：i 到不了 k
			for j in range(n):
				nd = dist[i][k] + dist[k][j]
				if nd < dist[i][j]:
					dist[i][j] = nd

	return dist


def has_negative_cycle(dist):
	"""检查是否存在负权环：若某个 dist[i][i] < 0，说明能绕回自己且更短"""
	return any(dist[i][i] < 0 for i in range(len(dist)))


def get_path(dist, i, j):
	"""可选：这里不维护前驱表，只报告可达性，避免引入额外复杂度"""
	return dist[i][j] if dist[i][j] != INF else None


if __name__ == "__main__":
	# 4 个点，边表：
	#   0 -> 1 权重 3
	#   0 -> 2 权重 8
	#   1 -> 3 权重 2
	#   2 -> 3 权重 1
	#   3 -> 0 权重 4
	#
	# 手算要点：
	#   0->3：0->1->3 = 3+2 = 5，比 0->2->3 = 8+1 = 9 更短，故为 5
	#   3->0：直连 4
	#   3->1：3->0->1 = 4+3 = 7（3 无法直达 1）
	#   3->2：3->0->2 = 4+8 = 12（3 到不了 1 以外的地方，只能绕回 0）
	#   1->0：1->3->0 = 2+4 = 6
	n = 4
	matrix = [
		[0,   3,   8,   INF],
		[INF, 0,   INF, 2  ],
		[INF, INF, 0,   1  ],
		[4,   INF, INF, 0  ],
	]

	print("── 邻接矩阵（INF = 不可直达）──")
	print("       0      1      2      3")
	for i, row in enumerate(matrix):
		cells = "".join(f"{'INF' if v == INF else v:>7}" for v in row)
		print(f"  {i} {cells}")

	dist = floyd(n, matrix)

	print("\n── 全源最短路径 ──")
	print("       0      1      2      3")
	for i, row in enumerate(dist):
		cells = "".join(f"{'INF' if v == INF else v:>7}" for v in row)
		print(f"  {i} {cells}")

	print("\n── 校验几个关键值 ──")
	checks = [
		(0, 3, 5, "0->1->3 = 3+2"),
		(3, 1, 7, "3->0->1 = 4+3"),
		(3, 2, 12, "3->0->2 = 4+8（走 3->0->1 到不了 2）"),
		(1, 0, 6, "1->3->0 = 2+4"),
	]
	for i, j, expect, note in checks:
		got = dist[i][j]
		flag = "✓" if got == expect else "✗"
		print(f"  dist[{i}][{j}] = {got:<4} 期望 {expect:<4} {flag}  # {note}")

	print(f"\n  是否存在负权环：{has_negative_cycle(dist)}")

	print("\n── 负权边演示（Dijkstra 处理不了的情况）──")
	# 0->1 权重 4，0->2 权重 5，2->1 权重 -3
	# 则 0->1 最短路是 0->2->1 = 5-3 = 2，而不是直连的 4
	m2 = [
		[0,   4,   5],
		[INF, 0,   INF],
		[INF, -3,  0],
	]
	d2 = floyd(3, m2)
	print(f"  直连 0->1 = 4，但 0->2->1 = 5 + (-3) = 2")
	print(f"  Floyd 算出 dist[0][1] = {d2[0][1]}  "
		  f"{'✓ 正确走了负权绕路' if d2[0][1] == 2 else '✗'}")

	print("\n── 负权环检测 ──")
	# 0->1 = 1, 1->0 = -2，绕一圈净 -1，无限短
	m3 = [
		[0, 1],
		[-2, 0],
	]
	d3 = floyd(2, m3)
	print(f"  dist[0][0] = {d3[0][0]}（< 0 说明存在负权环）")
	print(f"  has_negative_cycle = {has_negative_cycle(d3)}")
