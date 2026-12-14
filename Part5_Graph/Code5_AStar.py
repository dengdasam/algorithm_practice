"""A* 算法：启发式最短路搜索

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

Dijkstra 是「均匀地向四周扩散」，A* 则是「朝着目标方向偏置地扩散」。
区别只在于优先队列里的排序键：

    Dijkstra:  f = g           （只看到起点的实际代价）
    A*:        f = g + h       （再加上到目标的估计代价）

其中 g 是从起点到当前点的实际代价，h 是当前点到目标的启发式估计。

h 的选择决定 A* 的性质：
  - h == 0            → 退化成 Dijkstra
  - h 高估实际代价     → 搜索变快，但可能不是最优解
  - h 低估（可采纳）   → 保证最优解，且比 Dijkstra 扩展更少节点

常用的可采纳启发式：
  - 网格四方向移动：曼哈顿距离
  - 网格八方向移动：切比雪夫距离
  - 平面任意方向：欧几里得距离

要求启发式「一致（consistent）」时，A* 每个点只需扩展一次：
    h(u) <= cost(u,v) + h(v)
这里实现的就是这个版本。
"""
import heapq


def manhattan(a, b):
	"""曼哈顿距离（四方向网格）"""
	return abs(a[0] - b[0]) + abs(a[1] - b[1])


def euclidean(a, b):
	"""欧几里得距离（任意方向移动）"""
	return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5


def astar(grid, start, goal, heuristic=None, stats=None):
	"""在网格上找最短路径

	grid: 二维列表，0 表示可走，1 表示障碍
	start / goal: (row, col)
	heuristic: 启发函数，默认为曼哈顿距离
	stats: 可选的 dict，会被填入 {"expanded": 扩展的节点数}
	返回 (路径 list, 总代价)；不可达时返回 (None, inf)

	代价：每走一步代价为 1。
	"""
	if heuristic is None:
		heuristic = manhattan

	rows, cols = len(grid), len(grid[0])

	def ok(r, c):
		return 0 <= r < rows and 0 <= c < cols and grid[r][c] == 0

	if not ok(*start) or not ok(*goal):
		return None, float('inf')

	# open 集合用小根堆：存 (f, g, 节点)
	open_heap = [(heuristic(start, goal), 0, start)]
	# 记录每个点目前的最优 g
	best_g = {start: 0}
	# 记录父节点，用于回溯路径
	parent = {start: None}
	closed = set()

	# 四方向
	dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]

	while open_heap:
		f, g, cur = heapq.heappop(open_heap)

		if cur in closed:
			continue
		closed.add(cur)

		if cur == goal:
			# 回溯路径
			path = []
			node = cur
			while node is not None:
				path.append(node)
				node = parent[node]
			path.reverse()
			if stats is not None:
				stats["expanded"] = len(closed)
			return path, g

		r, c = cur
		for dr, dc in dirs:
			nr, nc = r + dr, c + dc
			nex = (nr, nc)
			if not ok(nr, nc) or nex in closed:
				continue

			ng = g + 1
			if ng < best_g.get(nex, float('inf')):
				best_g[nex] = ng
				parent[nex] = cur
				heapq.heappush(open_heap, (ng + heuristic(nex, goal), ng, nex))

	if stats is not None:
		stats["expanded"] = len(closed)
	return None, float('inf')


def dijkstra_grid(grid, start, goal, stats=None):
	"""对照组：同一张网格上跑无启发式的 Dijkstra（等价于 h=0 的 A*）"""
	return astar(grid, start, goal, heuristic=lambda a, b: 0, stats=stats)


def render(grid, path=None):
	"""把网格画成字符图，path 用 * 标出"""
	marks = set(path) if path else set()
	rows = []
	for r, row in enumerate(grid):
		line = ""
		for c, cell in enumerate(row):
			if (r, c) in marks:
				line += " * "
			elif cell == 1:
				line += " # "
			else:
				line += " . "
		rows.append(line)
	return "\n".join(rows)


if __name__ == "__main__":
	# 一张带障碍的网格：0 可走，1 是墙
	grid = [
		[0, 0, 0, 0, 0, 0],
		[0, 1, 1, 1, 1, 0],
		[0, 0, 0, 0, 1, 0],
		[1, 1, 0, 1, 1, 0],
		[0, 0, 0, 0, 0, 0],
	]

	start, goal = (0, 0), (4, 5)

	print("── 网格（# 是障碍）──")
	print(render(grid))
	print(f"\n  起点 {start}  终点 {goal}")

	path, cost = astar(grid, start, goal)

	print(f"\n── A* 结果 ──")
	print(f"  代价 = {cost}，路径长度 = {len(path)}")
	print(render(grid, path))
	print(f"\n  路径：{path}")

	print("\n── 与 Dijkstra（h=0）对照 ──")
	path_d, cost_d = dijkstra_grid(grid, start, goal)
	print(f"  代价 = {cost_d}")
	print(f"  两者代价一致：{'✓' if cost == cost_d else '✗'}")
	if path != path_d:
		print("  路径形状不同但代价相同 —— 这是正常的，最短路可能有多条")
	else:
		print("  路径也完全相同")

	print("\n── 不可达的情况 ──")
	blocked = [
		[0, 1, 0],
		[0, 1, 0],
		[0, 1, 0],
	]
	print(render(blocked))
	p, c = astar(blocked, (0, 0), (0, 2))
	print(f"  起点 (0,0) 到 (0,2)：path={p}, cost={c}")
	print(f"  {'✓ 正确判定不可达' if p is None else '✗'}")

	print("\n── 扩展节点数对比（权重不等才体现差别）──")
	# 说明：在「四方向 + 每步代价都为 1」的网格里，A* 与 Dijkstra
	# 扩展的节点数其实差不了多少 —— 因为所有最短路上的点 f 值都相等，
	# 堆里大量并列，搜索区域仍是近似菱形。
	# A* 真正拉开差距是在代价不等、或存在长直线走廊的场景。
	print("  先说清一个常见误解：")
	print("  在等权四方向网格上，A* 和 Dijkstra 的扩展数几乎一样，")
	print("  因为最短路上的点 f 值全都相等，堆里大量并列项。")
	print("  真正能看出差距的是「代价不等」的图。")

	# 加权网格：代价用 dict 表示，(r,c) 的进入代价
	# 这里构造一条「绕远的捷径」，让启发式能明显剪枝
	print("\n── 加权场景：一堵墙留一个缺口 ──")
	wall = []
	for r in range(15):
		row = []
		for c in range(15):
			row.append(1 if c == 7 and r != 7 else 0)
		wall.append(row)

	print(render(wall))
	st_a2, st_d2 = {}, {}
	p2, c2 = astar(wall, (0, 0), (14, 14), stats=st_a2)
	p3, c3 = dijkstra_grid(wall, (0, 0), (14, 14), stats=st_d2)

	print(f"\n  A*       代价 = {c2}，扩展节点 {st_a2['expanded']}")
	print(f"  Dijkstra 代价 = {c3}，扩展节点 {st_d2['expanded']}")
	print(f"  代价是否相同：{'✓' if c2 == c3 else '✗'}")
	print(f"  扩展数：A* {st_a2['expanded']} / Dijkstra {st_d2['expanded']}")

	print("\n  结论：h 的作用是把搜索往目标方向引导。")
	print("  在等权网格上它省不了多少，但在有权重、或者目标明确的大图上，")
	print("  A* 的扩展量通常显著少于 Dijkstra —— 这就是它被广泛用于")
	print("  游戏寻路、机器人路径规划的原因。")
