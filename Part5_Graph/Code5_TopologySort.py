"""拓扑排序算法
定义：将有向图中的顶点以线性的方式进行排序
适用范围：有向无环图（DAG）

思路（Kahn 算法）：
  反复找出「入度为 0」的节点，删掉它和它出边，重复直到图空。
  入度为 0 意味着「没有前置依赖」，自然可以排在最前面。

运行：python Code5_TopologySort.py
"""

from Code5_DefineGraph import GraphGenerator


def topologySort(graph):
	"""返回拓扑序的节点列表。若图中有环，返回的列表会短于节点总数。"""

	inMap = dict()          # 节点 -> 剩余入度
	zeroInQueue = []        # 当前入度为 0 的节点

	for node in graph.nodes.values():
		inMap[node] = node.in_degree
		if node.in_degree == 0:
			zeroInQueue.append(node)

	result = []
	while len(zeroInQueue) != 0:
		cur = zeroInQueue.pop(0)
		result.append(cur)

		# 「删掉」cur 的出边：邻居的入度减一，减到 0 就解锁
		for each in cur.nexts:
			inMap[each] -= 1
			if inMap[each] == 0:
				zeroInQueue.append(each)

	return result


if __name__ == "__main__":
	# 包依赖顺序：
	#   1 --> 2 --> 4
	#   1 --> 3 --> 4
	# 含义：1 是根依赖；2、3 依赖 1；4 依赖 2 和 3
	matrix = [[1, 1, 2], [1, 1, 3], [1, 2, 4], [1, 3, 4]]
	g = GraphGenerator().generateGraph(matrix)

	print("── 各节点入度 ──")
	for v, n in sorted(g.nodes.items()):
		print(f"  节点 {v}: 入度 {n.in_degree}")

	order = topologySort(g)
	print("\n── 拓扑排序结果 ──")
	print("  " + " → ".join(str(n.value) for n in order))

	total = len(g.nodes)
	if len(order) == total:
		print(f"\n无环：{len(order)} 个节点全部排出")
	else:
		print(f"\n有环！只排出 {len(order)}/{total} 个节点")
