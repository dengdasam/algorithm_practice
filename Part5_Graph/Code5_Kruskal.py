"""Kruskal算法： 加边法 （实现：并查集+堆结构）

初始最小生成树边数为0，每迭代一次就选择一条满足不成环的最小代价边，
加入到最小生成树的边集合里，直到选取n-1条边。

思路要点：
  1. 把所有边丢进小根堆，按权重从小到大取；
  2. 取出的边若两端点还不在同一个集合里（并查集判断），就收下并合并两个集合；
  3. 若两端点已经连通，说明加上这条边会成环，直接丢弃。

因为每次都贪心地取当前能取的最小边，且用并查集保证不成环，
Kruskal 得到的一定是最小生成树（MST）。
"""
import heapq

from Code5_DefineGraph import GraphGenerator


def kruskalMSI(graph):
	"""算法程序：返回构成最小生成树的边集合"""
	union_find = UnionFindSet()
	union_find.preprocessing(graph.nodes.values())

	# 小根堆：Python 的 heapq 只比大小，Edge 没定义 __lt__，
	# 所以这里压 (weight, 序号, edge)，序号用来避免权重相同时比较 Edge 对象。
	heap = []
	for i, edge in enumerate(graph.edges):
		heap.append((edge.weight, i, edge))
	heapq.heapify(heap)

	result = set()
	node_count = len(graph.nodes)

	# 生成树最多 n-1 条边，凑够就可以提前退出
	while heap and len(result) < node_count - 1:
		_, _, edge = heapq.heappop(heap)
		if not union_find.isSameSet(edge.start, edge.end):
			result.add(edge)
			union_find.union(edge.start, edge.end)

	return result


class UnionFindSet(object):
	"""并查集结构

	fatherMap: 节点 -> 父节点
	sizeMap:   代表节点 -> 该集合的元素个数（只有代表节点才有意义）

	注意：这里用「节点对象」本身作 key，Node 没有重写 __hash__/__eq__，
	默认按对象身份比较，正好符合并查集的需求。
	"""
	def __init__(self):
		self.fatherMap = dict()
		self.sizeMap = dict()

	def preprocessing(self, nodes):
		self.fatherMap.clear()
		self.sizeMap.clear()
		for each in nodes:
			self.fatherMap[each] = each
			self.sizeMap[each] = 1

	def findFather(self, node):
		"""查找代表节点，并做路径压缩（把沿途节点直接挂到根上）"""
		father = self.fatherMap[node]
		if father != node:
			father = self.findFather(father)
		self.fatherMap[node] = father
		return father

	def union(self, a, b):
		"""按集合大小合并：小的挂到大的下面，避免树退化"""
		if a is None or b is None:
			return None

		# 注意：这里必须先 findFather，不能直接用 fatherMap[a]，
		# 否则拿到的是中间父节点，合并会出错。
		aFather = self.findFather(a)
		bFather = self.findFather(b)

		if aFather != bFather:
			aSize = self.sizeMap[aFather]
			bSize = self.sizeMap[bFather]
			if aSize > bSize:
				self.fatherMap[bFather] = aFather
				self.sizeMap[aFather] = aSize + bSize
			else:
				self.fatherMap[aFather] = bFather
				self.sizeMap[bFather] = aSize + bSize

	def isSameSet(self, a, b):
		return self.findFather(a) == self.findFather(b)


if __name__ == "__main__":
	# 用一张带环的无向完全图（4 个点、6 条边）来演示：
	# 矩阵每行是 [权重, 起点, 终点]，无向图就把每条边正反各写一次。
	#
	#         1
	#       / | \
	#   (1)/ (2) \(3)
	#     /   |   \
	#    2 --(4)-- 3
	#     \       /
	#   (5)\     /(6)
	#       \   /
	#         4
	#
	# 权重：1-2=1, 1-3=2, 1-4=3, 2-3=4, 2-4=5, 3-4=6
	#
	# 按权重升序贪心：
	#   1-2(1) 选，并查集 {1,2}
	#   1-3(2) 选，并查集 {1,2,3}
	#   1-4(3) 选，并查集 {1,2,3,4} —— 4 个点已全连通，结束
	# 剩下 2-3(4)、2-4(5)、3-4(6) 无论选哪条都会成环，全部丢弃。
	# 最小生成树 = 1-2 + 1-3 + 1-4，总权 1 + 2 + 3 = 6，可与程序输出对照。
	matrix = [
		[1, 1, 2], [1, 2, 1],
		[2, 1, 3], [2, 3, 1],
		[3, 1, 4], [3, 4, 1],
		[4, 2, 3], [4, 3, 2],
		[5, 2, 4], [5, 4, 2],
		[6, 3, 4], [6, 4, 3],
	]

	g = GraphGenerator().generateGraph(matrix)
	mst = kruskalMSI(g)

	print("── 图的信息 ──")
	print(f"  节点数 {len(g.nodes)}，边数 {len(g.edges)}（无向图正反各一条）")

	print("\n── Kruskal 选中的边（按权重排序）──")
	total = 0
	for e in sorted(mst, key=lambda x: x.weight):
		print(f"  {e.start.value} — {e.end.value}  权重 {e.weight}")
		total += e.weight

	print(f"\n  共 {len(mst)} 条边，总权重 {total}")
	print(f"  理论边数 n-1 = {len(g.nodes) - 1}"
		  f"{'  ✓ 正确' if len(mst) == len(g.nodes) - 1 else '  ✗ 异常'}")
