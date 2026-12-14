class Node(object):
	def __init__(self, val):
		self.value = val
		self.left = None
		self.right = None



"""返回二叉树两个节点的最近公共祖先"""
def lowestAncestor(head, o1, o2):
	if head == None or head == o1 or head == o2:
		return head

	left = lowestAncestor(head.left, o1, o2)
	right = lowestAncestor(head.right, o1, o2)

	if left != None and right != None:
		return head

	return left if left != None else right


def build_tree(values, index=0):
	if index >= len(values) or values[index] is None:
		return None
	node = Node(values[index])
	node.left = build_tree(values, 2 * index + 1)
	node.right = build_tree(values, 2 * index + 2)
	return node


def find(node, value):
	"""按值找节点"""
	if node is None:
		return None
	if node.value == value:
		return node
	return find(node.left, value) or find(node.right, value)


def ancestor_path(head, target, path=None):
	"""返回从根到 target 的路径，找不到返回 None"""
	if path is None:
		path = []
	if head is None:
		return None
	path = path + [head]
	if head is target:
		return path
	return ancestor_path(head.left, target, path) or \
		   ancestor_path(head.right, target, path)


def brute_force_lca(head, o1, o2):
	"""暴力：取两条根路径，找最后一个公共节点"""
	p1 = ancestor_path(head, o1)
	p2 = ancestor_path(head, o2)
	if p1 is None or p2 is None:
		return None
	lca = None
	for a, b in zip(p1, p2):
		if a is b:
			lca = a
		else:
			break
	return lca


if __name__ == "__main__":
	#         1
	#       /   \
	#      2     3
	#     / \   / \
	#    4   5 6   7
	#       /
	#      8
	values = [1, 2, 3, 4, 5, 6, 7, None, None, 8]
	tree = build_tree(values)

	print("── 树结构（层序）──")
	print("  ", values)

	print("\n── 各节点对的最近公共祖先 ──")
	pairs = [
		(4, 5, "同属节点 2 的左右子树 -> 2"),
		(4, 7, "跨左右两侧 -> 1"),
		(8, 5, "5 是 8 的父亲 -> 5"),
		(2, 4, "4 的父节点是 2 -> 2"),
		(6, 7, "同属节点 3 -> 3"),
		(5, 5, "同一个节点 -> 它自己"),
	]

	print(f"  {'节点对':<10} {'结果':>6} {'暴力':>6}  一致   说明")
	print("  " + "-" * 66)
	for a, b, note in pairs:
		n1, n2 = find(tree, a), find(tree, b)
		r = lowestAncestor(tree, n1, n2)
		bf = brute_force_lca(tree, n1, n2)
		agree = "✓" if r is bf else "✗"
		print(f"  {f'{a} 与 {b}':<10} {str(r.value):>6} {str(bf.value):>6}   "
			  f"{agree}    {note}")

	print("\n── 空树 ──")
	print("  lowestAncestor(None, ...) =", lowestAncestor(None, None, None))

