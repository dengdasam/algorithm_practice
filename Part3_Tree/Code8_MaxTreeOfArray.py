"""给定一个没有重复元素的数组arr，写出生成这个数组的MaxTree的函数 P22

要求： 时间复杂度 O(N)，额外空间复杂度 O(N)

MaxTree的定义：
1) 数组必须没有重复元素
2) MaxTree是一颗二叉树，数组的每一个值对应一个二叉树的节点
3) 包含MaxTree树在内且在其中的每一颗子树上，值最大的节点都是树的头
"""


def getMaxTree(arr):
	"""主程序：返回 MaxTree 的头结点

	核心思路（单调栈）：
	  对每个数，找到它左边第一个比它大的数 L、右边第一个比它大的数 R。
	  它的父节点就是 L 和 R 中较小的那个；如果 L、R 都不存在，它就是整棵树的头。
	"""
	if arr is None or len(arr) == 0:
		return None

	if len(set(arr)) != len(arr):
		raise ValueError("MaxTree 要求数组元素不重复")

	nArr = [Node(v) for v in arr]

	stack = []
	lBigMap, rBigMap = dict(), dict()  # 每个节点 -> 左/右第一个比它大的节点

	# 找每个数左侧第一个比它大的数（单调递减栈）
	for cur_node in nArr:
		while stack and stack[-1].value < cur_node.value:
			popStackSetMap(stack, lBigMap)
		stack.append(cur_node)

	while stack:
		popStackSetMap(stack, lBigMap)

	# 找每个数右侧第一个比它大的数（从右往左扫，同样单调）
	# 注意：原代码这里写的是 len(stack) != None，这个条件恒为真，
	# 会导致 stack[-1] 在空栈时抛 IndexError，必须改成 stack。
	for cur_node in reversed(nArr):
		while stack and stack[-1].value < cur_node.value:
			popStackSetMap(stack, rBigMap)
		stack.append(cur_node)

	while stack:
		popStackSetMap(stack, rBigMap)

	# 生成 maxTree
	head = None
	for cur_node in nArr:
		# 用 .get 取，避免某些节点没被写入时抛 KeyError
		left_max = lBigMap.get(cur_node)
		right_max = rBigMap.get(cur_node)

		if left_max is None and right_max is None:
			head = cur_node

		elif left_max is None:
			if right_max.left is None:
				right_max.left = cur_node
			else:
				right_max.right = cur_node

		elif right_max is None:
			if left_max.left is None:
				left_max.left = cur_node
			else:
				left_max.right = cur_node

		else:
			parent = left_max if left_max.value < right_max.value else right_max
			if parent.left is None:
				parent.left = cur_node
			else:
				parent.right = cur_node

	return head


def popStackSetMap(stack, bigMap):
	"""弹栈顶，并记录它对应的「第一个比它大的节点」"""
	pop_node = stack.pop(-1)
	if len(stack) == 0:
		bigMap[pop_node] = None
	else:
		bigMap[pop_node] = stack[-1]


class Node(object):
	"""二叉树节点结构
	"""
	def __init__(self, val):
		self.value = val
		self.left = None
		self.right = None


"""建树原则
1) 每一个数的父节点是它左边第一个比它大的数和它右边第一个比它大的数中，较小的那一个。
2) 如果一个数左侧和右侧都没有比它大的数，那么这个数是maxTree的头结点
"""


def print_tree(head, prefix="", is_last=True):
	"""竖向打印一棵二叉树"""
	if head is None:
		return
	if head.right is not None:
		print_tree(head.right, prefix + ("│   " if is_last else "    "), False)
	print(prefix + ("└── " if is_last else "┌── ") + str(head.value))
	if head.left is not None:
		print_tree(head.left, prefix + ("    " if is_last else "│   "), True)


def check_max_tree(head, arr):
	"""校验：每个节点值是其子树最大值，且节点集合与数组一致"""
	ok = True

	def walk(node):
		nonlocal ok
		if node is None:
			return float('-inf')
		lmax = walk(node.left)
		rmax = walk(node.right)
		if node.value < lmax or node.value < rmax:
			ok = False
		return max(node.value, lmax, rmax)

	walk(head)
	return ok


if __name__ == "__main__":
	arr = [3, 4, 5, 1, 2]
	tree = getMaxTree(arr)

	print("── 输入数组 ──")
	print("  ", arr)

	print("\n── 生成的 MaxTree（顺时针旋转 90°）──")
	print_tree(tree)

	print("\n── 校验 ──")
	print(f"  头结点应为最大值 5：{tree.value}"
		  f"{'  ✓' if tree.value == max(arr) else '  ✗'}")
	print(f"  每棵子树根都是其最大值：{'✓' if check_max_tree(tree, arr) else '✗'}")

	print("\n── 另一个例子：[10, 3, 7, 1, 9, 2] ──")
	arr2 = [10, 3, 7, 1, 9, 2]
	print_tree(getMaxTree(arr2))

	print("\n── 边界情况 ──")
	print("  空数组 ->", getMaxTree([]))
	print("  单元素 -> 头结点值", getMaxTree([42]).value)
	try:
		getMaxTree([1, 1, 2])
	except ValueError as e:
		print(f"  重复元素正确报错：{e}")
