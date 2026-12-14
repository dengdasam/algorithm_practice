"""图的宽度优先遍历

（通过距离组织，离我近的先打印，离我远的后打印，但是不能重复打印）

思路：
  用一个队列做「按层推进」，一个集合记录「已经见过的节点」。
  关键点是**入队时就去重**，而不是出队时——否则同一个节点会被
  重复塞进队列，队列会白白膨胀。

运行：python Code5_BFS.py
"""

from collections import deque

from Code5_DefineGraph import GraphGenerator


def bfs(node, show=True):
	"""从 node 出发做宽度优先遍历，返回访问顺序的 value 列表。"""

	if node is None:
		return []

	queue = deque([node])
	visited = {node}      # 入队即标记，避免重复入队
	order = []

	while queue:
		cur = queue.popleft()
		order.append(cur.value)
		if show:
			print(cur.value)

		for nex in cur.nexts:
			if nex not in visited:
				visited.add(nex)
				queue.append(nex)

	return order


if __name__ == "__main__":
	# 用 DefineGraph 里的例子建图：
	#   1 --> 2 --> 4
	#   1 --> 3 --> 4
	matrix = [[1, 1, 2], [1, 1, 3], [1, 2, 4], [1, 3, 4]]
	g = GraphGenerator().generateGraph(matrix)

	start = g.nodes[1]
	print(f"── 从节点 {start.value} 出发的 BFS ──")
	order = bfs(start)
	print(f"\n访问顺序: {order}")
	print("同层先访问: 2 和 3 都在第 2 层，4 在最后 —— 符合「按距离推进」")
