"""Prim算法（加点法）

以任意一个顶点开始，选最小的代价边，解锁新的顶点，重复该过程，直到所有顶点都解锁。

思路要点：
  1. 从一个起点出发，把它所有出边压进小根堆；
  2. 弹出最小边：若它的终点还没被访问过，收下这条边、访问该终点，
     再把终点的新出边压进堆；
  3. 若终点已被访问，说明这条边会成环，丢弃。
"""
import heapq

from Code5_DefineGraph import GraphGenerator


def primMSI(graph):
	"""算法过程：返回构成最小生成树的边集合"""
	result = set()
	if not graph.nodes:
		return result

	node_set = set()
	heap = []

	def push_edges_of(node):
		"""把某个节点的所有出边压进堆"""
		for edge in node.edges:
			heapq.heappush(heap, (edge.weight, id(edge), edge))

	# 从任意一个顶点开始。注意 dict.values() 在 Python 3 里是视图对象，
	# 不能下标取值，必须用 next(iter(...)) 或先 list() 转换。
	start = next(iter(graph.nodes.values()))
	node_set.add(start)
	push_edges_of(start)

	while heap:
		_, _, edge = heapq.heappop(heap)
		to_node = edge.end

		if to_node not in node_set:
			node_set.add(to_node)
			result.add(edge)
			push_edges_of(to_node)

	return result


if __name__ == "__main__":
	# 与 Code5_Kruskal.py 使用完全相同的图，便于对照结果：
	# 两种算法应该得到同样的总权重（可能因为权重相同而选不同的边）
	matrix = [
		[1, 1, 2], [1, 2, 1],
		[2, 1, 3], [2, 3, 1],
		[3, 1, 4], [3, 4, 1],
		[4, 2, 3], [4, 3, 2],
		[5, 2, 4], [5, 4, 2],
		[6, 3, 4], [6, 4, 3],
	]

	g = GraphGenerator().generateGraph(matrix)
	mst = primMSI(g)

	print("── 图的信息 ──")
	print(f"  节点数 {len(g.nodes)}，边数 {len(g.edges)}（无向图正反各一条）")

	print("\n── Prim 选中的边（按权重排序）──")
	total = 0
	for e in sorted(mst, key=lambda x: x.weight):
		print(f"  {e.start.value} — {e.end.value}  权重 {e.weight}")
		total += e.weight

	print(f"\n  共 {len(mst)} 条边，总权重 {total}")
	print(f"  理论边数 n-1 = {len(g.nodes) - 1}"
		  f"{'  ✓ 正确' if len(mst) == len(g.nodes) - 1 else '  ✗ 异常'}")
	print("\n  与 Kruskal 的结果对照：总权重应完全一致（都是 6）。")
