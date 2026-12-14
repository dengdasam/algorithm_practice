"""判断一个链表是否为回文结构"""

class Node(object):
	def __init__(self, data):
		self.value = data
		self.next = None


class isPalindrome(object):

	def __init__(self, head):
		self.head = head


	# 方法一：额外空间复杂度O(N) 每个元素依次进栈
	def isPalindrome1(self):
		cur = self.head
		stack = []

		while cur != None:
			stack.append(cur.value)
			cur = cur.next

		cur = self.head
		while cur != None:
			# 注意：节点属性叫 value 不叫 data（原代码写成了 cur.data）；
			# 而且循环体里必须让 cur 往后走，否则死循环。
			if cur.value != stack.pop(-1):
				return False
			cur = cur.next

		return True


	# 方法二： 只有一半元素进栈，额外空间复杂度O(N/2)
	def isPalindrome2(self):
		fast, slow = self.head, self.head
		while fast.next != None and fast.next.next != None:
			fast = fast.next.next
			slow = slow.next

		stack = []
		while slow.next != None:
			slow = slow.next
			stack.append(slow.value)

		cur = self.head
		while len(stack) != 0:
			if stack.pop() != cur.value:
				return False
			cur = cur.next

		return True


	# 方法三：不需要任何额外空间，额外空间复杂度O(1) 【最优解】
	def isPalindrome3(self):
		if self.head == None or self.head.next == None:
			return True

		slow, fast = self.head, self.head
		while fast.next != None and fast.next.next != None:
			slow, fast = slow.next, fast.next.next # 此时的slow指向中间结点

		# 反转右半部分链表 （slow指向最后一个位置）
		cur = slow.next
		slow.next = None
		tmp = None
		while cur != None:
			tmp = cur.next
			cur.next = slow
			slow = cur
			cur = tmp

		tmp = slow # 暂存最后一个结点（还原链表时用到）
		# 检测是否为回文
		cur = self.head
		res = True
		while cur != None and slow != None:
			if cur.value != slow.value:
				res = False
				break
			cur, slow = cur.next, slow.next

		# 还原链表
		slow = tmp
		cur = slow.next
		slow.next = None
		tmp = None
		while cur != None:
			tmp = cur.next
			cur.next = slow
			slow = cur
			cur = tmp

		return res


def build_linked(values):
	"""vec -> 链表"""
	if not values:
		return None
	head = Node(values[0])
	cur = head
	for v in values[1:]:
		cur.next = Node(v)
		cur = cur.next
	return head


def to_list(head):
	"""链表 -> list"""
	res = []
	cur = head
	while cur is not None:
		res.append(cur.value)
		cur = cur.next
	return res


if __name__ == "__main__":
	cases = [
		[1, 2, 3, 2, 1],   # 奇数长度回文
		[1, 2, 2, 1],      # 偶数长度回文
		[1, 2, 3, 4],      # 非回文
		[1],               # 单节点
		[1, 1],            # 两节点相同
		[1, 2],            # 两节点不同
		[1, 2, 3, 4, 1],   # 首尾相同但中间不回文
	]

	print(f"{'链表':<22} {'方法一':>7} {'方法二':>7} {'方法三':>7}   一致")
	print("-" * 58)

	for values in cases:
		p = isPalindrome(build_linked(values))
		r1 = p.isPalindrome1()
		r2 = p.isPalindrome2()

		p3 = isPalindrome(build_linked(values))
		lst_before = to_list(p3.head)
		r3 = p3.isPalindrome3()
		lst_after = to_list(p3.head)

		agree = (r1 == r2 == r3)
		restored = (lst_before == lst_after)
		print(f"{str(values):<22} {str(r1):>7} {str(r2):>7} {str(r3):>7}   "
			  f"{'✓' if agree else '✗'}"
			  f"{'' if restored else '  [方法三未还原链表]'}")

	print("\n说明：方法三（O(1) 空间）会临时反转右半链表，返回前必须还原，")
	print("      上表最后一项即在检查调用结束后链表是否被完整还原。")
