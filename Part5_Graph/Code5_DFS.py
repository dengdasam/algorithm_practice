"""图的深度优先遍历

（一个节点的某条路，走到不能再走，退回上级再走）一条路走到黑

思路：
  递归版最直观，但图大了会爆栈，所以迭代版用**显式栈**模拟。
  迭代版的关键技巧：压栈时把「当前节点」再压回去一次，
  相当于给递归留一个「回来继续找下一条路」的位置。

运行：python Code5_DFS.py
"""

from Code5_DefineGraph import GraphGenerator


def dfs_recursive(node, visited=None, order=None):
	"""递归实现：最贴近「一条路走到黑」的字面意思。"""
	if node is None:
		return []

	if visited is None:
		visited, order = set(), []

	if node in visited:
		return order

	visited.add(node)
	order.append(node.value)

	for nex in node.nexts:
		dfs_recursive(nex, visited, order)

	return order


def dfs(node, show=True):
	"""迭代实现（课程代码的思路）：用显式栈避免递归爆栈。

	原理：弹出 cur 时，若它还有没访问过的邻居 nex，就把 cur 重新压回去，
	再压 nex ——这样下次弹出的是 nex（深入一层），等 nex 那条路走完，
	cur 会再次出现在栈顶，继续找它剩下的邻居。
	"""
	if node is None:
		return []

	stack, visited = [node], {node}
	order = [node.value]
	if show:
		print(node.value)

	while stack:
		cur = stack.pop(-1)

		for nex in cur.nexts:
			if nex not in visited:
				stack.append(cur)      # 留个「回到这里」的位置
				stack.append(nex)
				visited.add(nex)
				order.append(nex.value)

				if show:
					print(nex.value)
				break                   # 只深入一个邻居，剩下的等回来再说

	return order


if __name__ == "__main__":
	#   1 --> 2 --> 4
	#   1 --> 3 --> 4
	matrix = [[1, 1, 2], [1, 1, 3], [1, 2, 4], [1, 3, 4]]
	g = GraphGenerator().generateGraph(matrix)
	start = g.nodes[1]

	print(f"── 迭代版 DFS，从节点 {start.value} 出发 ──")
	iter_order = dfs(start)

	print(f"\n── 递归版 DFS ──")
	rec_order = dfs_recursive(start)
	print(f"访问顺序: {rec_order}")

	print(f"\n两种实现结果一致: {iter_order == rec_order}")
	print("对比 BFS 的 [1, 2, 3, 4]：DFS 会先把 1→2→4 这条链走到底，再回头走 3")
