"""给定二叉树的头结点head，判断这棵二叉树是否为平衡二叉树

平衡二叉树的性质：
	要么是空树
	要么任何一个节点的左右子树高度差的绝对值不超过1
"""

def isBalance(head):
	"""判断以head为头的树是否为平衡二叉树
	"""
	if head == None: return True

	isB, height = posOrder(head, 1)
	return isB


def posOrder(node, level):
	"""返回两个信息 是否是平衡二叉树、最深到哪一层

	node 表示 头结点； level 表示 当前头结点所在的层数
	"""
	if node == None: 
		return True, level

	lIsB, lH = posOrder(node.left, level+1)
	if not lIsB:
		return False, lH

	rIsB, rH = posOrder(node.right, level+1)
	if not rIsB:
		return False, rH

	if abs(lH - rH) > 1:
		return False, max(lH, rH)

	return True, max(lH, rH)


class Node(object):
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


def height(node):
	if node is None:
		return 0
	return 1 + max(height(node.left), height(node.right))


def brute_force_balance(node):
	"""暴力判平衡：对每个节点检查左右高度差"""
	if node is None:
		return True
	if abs(height(node.left) - height(node.right)) > 1:
		return False
	return brute_force_balance(node.left) and brute_force_balance(node.right)


if __name__ == "__main__":
	cases = [
		([1, 2, 3], "完全二叉树，平衡"),
		([1, 2, None, 3], "只有左子树一路下去，不平衡"),
		([1, 2, 3, 4, 5, 6, 7], "满二叉树，平衡"),
		([1, 2, 3, 4], "左深一层，仍平衡（差=1）"),
		([1, 2, 3, 4, None, None, None, 5], "左链过长，不平衡"),
	]

	print(f"{'层序数组':<34} {'结果':>6} {'暴力':>6}  一致")
	print("-" * 70)

	for values, note in cases:
		tree = build_tree(values)
		r = isBalance(tree)
		bf = brute_force_balance(tree)
		agree = (r == bf)
		print(f"{str(values):<34} {str(r):>6} {str(bf):>6}  "
			  f"{'✓' if agree else '✗'}   # {note}")

	print("\n── 空树 ──")
	print("  isBalance(None) =", isBalance(None), "（空树按定义是平衡的）")
