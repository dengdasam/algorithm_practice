"""给定一颗二叉树的头结点head，已知其中所有节点的值都不一样，找到含有节点数最多的搜索二叉树，
并返回这颗子树的头结点。

要求： 时间复杂度 O(N)，额外空间复杂度O(h)"""

def biggestSubBST(head):
	return posOrder(head)[0]


def posOrder(head):
	"""返回四个信息

		最大搜索二叉树：头结点、 节点数、 最小值、 最大值
	"""
	if head == None:
		return None, 0, float('inf'), float('-inf')

	lBST, lSize, lMin, lMax = posOrder(head.left)
	rBST, rSize, rMin, rMax = posOrder(head.right)

	# 注意：这里必须用 lMin/rMax 的「正确值」。
	# 若左右子树本身不是 BST，lMin/lMax 只是那棵子树的极值，
	# 但整棵树是否 BST 由下面的条件判断，极值信息仍应覆盖整棵子树，
	# 所以 minVal / maxVal 要跟 head.value 一起取。
	minVal = min(lMin, head.value)
	maxVal = max(rMax, head.value)

	if lBST == head.left and rBST == head.right and lMax < head.value and rMin > head.value:
		return head, (lSize + rSize + 1), minVal, maxVal

	if lSize > rSize:
		return lBST, lSize, lMin, lMax

	return rBST, rSize, rMin, rMax


class Node(object):
	"""二叉树的节点结构
	"""
	def __init__(self, value):
		self.value = value
		self.left = None
		self.right = None


"""对二叉树后序遍历的改写"""


def build_tree(values, index=0):
	"""按层序数组建树，None 表示空位"""
	if index >= len(values) or values[index] is None:
		return None
	node = Node(values[index])
	node.left = build_tree(values, 2 * index + 1)
	node.right = build_tree(values, 2 * index + 2)
	return node


def inorder(node, out=None):
	"""中序遍历，用于确认 BST 性质"""
	if out is None:
		out = []
	if node is None:
		return out
	inorder(node.left, out)
	out.append(node.value)
	inorder(node.right, out)
	return out


def count_nodes(node):
	if node is None:
		return 0
	return 1 + count_nodes(node.left) + count_nodes(node.right)


def brute_force(head):
	"""暴力解法：枚举每个节点，检查它及其子树是否为 BST，返回最大者"""
	best = [None, 0]

	def is_bst(node):
		return inorder(node) == sorted(inorder(node))

	def walk(node):
		if node is None:
			return
		if is_bst(node):
			c = count_nodes(node)
			if c > best[1]:
				best[0], best[1] = node, c
		walk(node.left)
		walk(node.right)

	walk(head)
	return best[0], best[1]


if __name__ == "__main__":
	# 构造一棵树，其中最大的 BST 是右子树（值 5,6,7）
	#
	#          10
	#         /  \
	#        5    15
	#       / \   / \
	#      1   8 6   20
	#
	tree = build_tree([10, 5, 15, 1, 8, 6, 20])

	print("── 树结构（层序）──")
	print("          10")
	print("         /  \\")
	print("        5    15")
	print("       / \\   / \\")
	print("      1   8 6   20")

	root = biggestSubBST(tree)
	size = count_nodes(root)
	_, bf_size = brute_force(tree)

	print("\n── O(N) 解法 ──")
	print(f"  最大 BST 头结点 = {root.value}，节点数 = {size}")

	print("\n── 暴力解法（对拍）──")
	print(f"  最大 BST 节点数 = {bf_size}")

	print(f"\n  两者是否一致：{'✓' if size == bf_size else '✗'}")

	print("\n── 该子树的节点 ──")
	print("  中序遍历 =", inorder(root))
	print("  是否为严格递增（即 BST）：",
		  "✓" if inorder(root) == sorted(set(inorder(root))) else "✗")

	print("\n── 补充用例：整棵树就是 BST ──")
	t2 = build_tree([10, 5, 15, 1, 8, None, 20])
	r2 = biggestSubBST(t2)
	print(f"  最大 BST 头结点 = {r2.value}，节点数 = {count_nodes(r2)}，"
		  f"暴力 = {brute_force(t2)[1]}")

	print("\n── 空树 ──")
	print("  biggestSubBST(None) =", biggestSubBST(None))
