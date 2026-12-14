"""给定一棵二叉树的头结点head，已知所有节点的值都不一样，
返回其中最大的且符合搜索二叉树条件的最大拓扑结构的大小P119"""

####################《递归》########################
def bstTopoSize1(head):
	"""时间复杂度 O(N^2)

	给定头结点，返回该头节点下的最大拓扑大小
	"""
	if head == None:
		return 0

	max1 = maxTopo(head, head)
	max1 = max(bstTopoSize1(head.left), max1)
	max1 = max(bstTopoSize1(head.right), max1)
	return max1

def maxTopo(head, node):
	"""node及其子树可以为 以head为头的BST 提供多少节点拓扑
	"""

	if head != None and node != None and isBSTNode(head, node, node.value):
		return maxTopo(head, node.left) + maxTopo(head, node.right) + 1

	return 0

def isBSTNode(head, node, value):
	"""判断node是否可以构成 以head为头的BST 的拓扑
	"""
	if head == None:
		return False

	if head == node:
		return True

	return isBSTNode(head.left if head.value > value else head.right
		, node, value)


class Node(object):
	"""二叉树的节点结构
	"""
	def __init__(self, value):
		self.value = value
		self.left = None
		self.right = None


def build_tree(values, index=0):
	if index >= len(values) or values[index] is None:
		return None
	node = Node(values[index])
	node.left = build_tree(values, 2 * index + 1)
	node.right = build_tree(values, 2 * index + 2)
	return node


def brute_force_topo2(head):
	"""暴力对照：对每个节点作为「拓扑顶」逐一尝试。

	以某个节点 root 为顶时，从 root 出发做遍历，每个节点都带着
	「它必须落在的取值区间 (lo, hi)」：
	  - 走左孩子时区间上界收紧为当前值；
	  - 走右孩子时区间下界收紧为当前值；
	  - 一旦某个节点不在自己的区间内，它以及它的整棵子树都不能计入。
	这正好等价于「以 root 为头的 BST 拓扑」的定义，所以可以作为标准答案。
	"""
	if head is None:
		return 0

	def try_root(root):
		count = 0
		queue = [(root, float('-inf'), float('inf'))]
		while queue:
			node, lo, hi = queue.pop()
			if node is None:
				continue
			if not (lo < node.value < hi):
				continue          # 不在区间内，剪掉整棵子树
			count += 1
			queue.append((node.left, lo, node.value))
			queue.append((node.right, node.value, hi))
		return count

	best = 0
	queue = [head]
	while queue:
		node = queue.pop()
		if node is None:
			continue
		best = max(best, try_root(node))
		queue.append(node.left)
		queue.append(node.right)

	return best


if __name__ == "__main__":
	#       6
	#      / \
	#     1   12
	#    / \  / \
	#   0  3 10 13
	#        \
	#        14
	#
	# 以 6 为头：1、3、12、13 可用，0 不在区间内，10 也不在（6<10<12 但要挂在 12 左）
	values = [6, 1, 12, 0, 3, 10, 13, None, None, None, None, None, 14]
	tree = build_tree(values)

	print("── 树结构（层序）──")
	print("  ", values)

	print("\n── 结果 ──")
	r1 = bstTopoSize1(tree)
	r2 = brute_force_topo2(tree)
	print(f"  bstTopoSize1（O(N^2) 递归）= {r1}")
	print(f"  暴力区间法               = {r2}")
	print(f"  两者一致：{'✓' if r1 == r2 else '✗'}")

	print("\n── 补充：整棵树就是 BST 的情况 ──")
	bst = build_tree([5, 3, 8, 1, 4, 7, 9])
	print(f"  节点数 7，bstTopoSize1 = {bstTopoSize1(bst)}"
		  f"（应为 7）")

	print("\n── 空树 ──")
	print("  bstTopoSize1(None) =", bstTopoSize1(None))
