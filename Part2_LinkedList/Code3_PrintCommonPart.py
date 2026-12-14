"""打印两个有序链表的公共部分"""

class Node(object):
	def __init__(self, data):
		self.value = data
		self.next = None


def printCommonPart(head1, head2):
	print("打印公共部分：")

	while head1 != None and head2 != None:
		if head1.value < head2.value:
			head1 = head1.next
		elif head1.value > head2.value:
			head2 = head2.next
		else:
			print(head1.value, end=' ')
			head1 = head1.next
			head2 = head2.next

	print()


def build_linked(values):
	if not values:
		return None
	head = Node(values[0])
	cur = head
	for v in values[1:]:
		cur.next = Node(v)
		cur = cur.next
	return head


if __name__ == "__main__":
	# 两个有序链表，公共部分应为 2 3 5
	l1 = [1, 2, 3, 4, 5, 6]
	l2 = [0, 2, 3, 5, 7]

	print("链表1：", l1)
	print("链表2：", l2)
	print()
	printCommonPart(build_linked(l1), build_linked(l2))
	print("← 预期 2 3 5")

	print("\n── 另一种组合 ──")
	l3 = [2, 4, 6, 8]
	l4 = [1, 3, 5, 7]
	print("链表3：", l3)
	print("链表4：", l4)
	print()
	printCommonPart(build_linked(l3), build_linked(l4))
	print("← 预期（空）")


