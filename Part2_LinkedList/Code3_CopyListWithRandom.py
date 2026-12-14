class Node(object):
	def __init__(self, val):
		self.value = val
		self.next = None
		self.rand = None


def copyListWithRandom2(head):
	"""最优解法： 额外空间复杂度O(1)
	"""
	if head == None: return None

	# 整合
	cur = head
	tmp = None
	while cur != None:
		tmp = cur.next
		cur.next = Node(cur.value)
		cur.next.next = tmp
		cur = tmp

	# 设置copy结点的rand指针
	cur = head
	curCopy = None
	while cur != None:
		tmp = cur.next.next
		curCopy = cur.next
		curCopy.rand = cur.rand.next if cur.rand != None else None
		cur = tmp

	# 拆分
	copyHead = head.next
	cur = head
	while cur != None:
		tmp = cur.next.next
		curCopy = cur.next
		cur.next = tmp
		curCopy.next = tmp.next if tmp != None else None

		cur = tmp

	return copyHead




def copyListWithRandom1(head):
	"""普通解法： 额外空间复杂度O(N)
	"""
	if head == None: return None

	dict1 = dict()
	cur = head
	while cur != None:
		dict1[cur] = Node(cur.value)
		cur = cur.next

	cur = head
	# 注意：这里原来的写法是 while cur != head，那是永远不成立的循环条件，
	# 循环体一次都不会执行，复制出来的链表 next/rand 全是 None。
	while cur is not None:
		dict1[cur].next = dict1[cur.next] if cur.next is not None else None
		dict1[cur].rand = dict1[cur.rand] if cur.rand is not None else None

		cur = cur.next

	return dict1[head]


if __name__ == "__main__":
	def build_list():
		"""构造 1->2->3->4->5，并随机指定 rand 指针"""
		nodes = [Node(i) for i in range(1, 6)]
		for i in range(len(nodes) - 1):
			nodes[i].next = nodes[i + 1]
		# rand 指向：1->3, 2->None, 3->5, 4->1, 5->2
		nodes[0].rand = nodes[2]
		nodes[1].rand = None
		nodes[2].rand = nodes[4]
		nodes[3].rand = nodes[0]
		nodes[4].rand = nodes[1]
		return nodes[0]

	def dump(head):
		res = []
		cur = head
		while cur is not None:
			res.append(f"{cur.value}(rand={cur.rand.value if cur.rand else 'None'})")
			cur = cur.next
		return " -> ".join(res)

	# 用「值」而不是「节点对象」比较，因为复制出来的必然是不同对象；
	# 用 id 建立原链表节点 -> 值的映射，再据此还原本应指向的值。
	def rand_values(head):
		val_of = {}
		cur = head
		while cur is not None:
			val_of[id(cur)] = cur.value
			cur = cur.next
		out = []
		cur = head
		while cur is not None:
			out.append(cur.rand.value if cur.rand is not None else None)
			cur = cur.next
		return out

	original = build_list()
	print("── 原链表 ──")
	print("  " + dump(original))
	print("  rand 指向的值序列 =", rand_values(original))

	for name, func in [("方法一（哈希表 O(N) 空间）", copyListWithRandom1),
					   ("方法二（原地复制 O(1) 空间）", copyListWithRandom2)]:
		copied = func(build_list())
		ok_next = dump(copied).split(" -> ")
		ok_rand = rand_values(copied)
		same = ok_rand == rand_values(original)

		print(f"\n── {name} ──")
		print("  " + dump(copied))
		print("  rand 是否与原链表一致：", "✓" if same else "✗")

	# 验证 O(1) 方法确实没有破坏原链表
	fresh = build_list()
	before = dump(fresh)
	copyListWithRandom2(fresh)
	after = dump(fresh)
	print("\n── 方法二是否破坏原链表 ──")
	print("  调用前:", before)
	print("  调用后:", after)
	print("  原链表完好：", "✓" if before == after else "✗")
