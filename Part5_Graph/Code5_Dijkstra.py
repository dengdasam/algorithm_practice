"""Dijkstra算法（适用于：没有负权值的边）

Dijkstra算法是一种单源最短路径，针对的是非负权边。所谓的
单源最短路径： 指定一个出发顶点，计算从该源顶点出发到其他
所有顶点的最短路径

思路（贪心）：
  维护一张「起点到各点的当前最短距离」表，每轮从未确定的点里挑
  距离最小的那个，用它去「松弛」邻居。已经确定的点不再改动，
  这是它能成立的前提——因为边权非负，后面的路不可能更短。

复杂度：O(V^2)，下面用线性扫描选最小点。若换成小根堆可降到 O((V+E)logV)。

运行：python Code5_Dijkstra.py
"""
import sys

from Code5_DefineGraph import GraphGenerator


def dijkstra1(node):
	"""返回 {节点: 从 node 到它的最短距离}。"""

	distanceMap = dict()
	distanceMap[node] = 0
	selectedNodes = set()

	minNode = getMinDistanceAndUnselectedNode(distanceMap, selectedNodes)
	while minNode != None:
		distance = distanceMap.get(minNode)

		for edge in minNode.edges:
			toNode = edge.end
			if distanceMap.get(toNode) is None:
				distanceMap[toNode] = distance + edge.weight
			else:
				distanceMap[toNode] = min(distanceMap[toNode], distance + edge.weight)

		selectedNodes.add(minNode)
		minNode = getMinDistanceAndUnselectedNode(distanceMap, selectedNodes)

	return distanceMap


def getMinDistanceAndUnselectedNode(distanceMap, selectedNodes):
	"""得到距离最近并且没有选过的节点（线性扫描版）。
	"""
	minNode = None
	minDistance = sys.maxsize   # Python 3 里是 maxsize（全小写），maxSize 会 AttributeError
	for node, distance in distanceMap.items():
		if node not in selectedNodes and distance < minDistance:
			minNode = node
			minDistance = distance

	return minNode


if __name__ == "__main__":
	# 有直接边也有绕路更短的情况，用来验证松弛确实生效：
	#   1 --10--> 4        （直接走 10）
	#   1 --1--> 2 --2--> 3 --3--> 4   （绕路 1+2+3 = 6，更短）
	matrix = [
		[10, 1, 4],
		[1, 1, 2],
		[2, 2, 3],
		[3, 3, 4],
	]

	g = GraphGenerator().generateGraph(matrix)
	start = g.nodes[1]

	dist = dijkstra1(start)

	print(f"── 从节点 {start.value} 出发的最短距离 ──")
	for v, d in sorted((n.value, dist[n]) for n in dist):
		print(f"  到节点 {v}: {d}")

	print("\n注意节点 4：直接边权重 10，但走 1→2→3→4 只要 6，")
	print("这正是「松弛」操作把更长的直连替换掉的效果。")
