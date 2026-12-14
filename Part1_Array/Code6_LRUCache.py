"""LRU 缓存（Least Recently Used）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

要求：get 和 put 都是 O(1)。
单靠哈希表做不到 O(1) 的「淘汰最久未使用」，单靠链表做不到 O(1) 查找。
所以经典解法是「哈希表 + 双向链表」：

  哈希表  key -> 链表节点，负责 O(1) 定位
  双向链表 按「最近使用」排序：
            头部 = 最近使用
            尾部 = 最久未使用（淘汰时删它）
  双向是为了 O(1) 删除任意节点（单链表需要遍历找前驱）。

Python 的 OrderedDict 就是现成的实现，本文件同时给出两种写法，
便于理解原理与工程实践的区别。
"""
from collections import OrderedDict


class Node(object):
	"""双向链表节点"""
	__slots__ = ("key", "value", "prev", "next")

	def __init__(self, key=0, value=0):
		self.key = key
		self.value = value
		self.prev = None
		self.next = None


class LRUCache(object):
	"""手写双向链表 + 哈希表"""

	def __init__(self, capacity):
		if capacity <= 0:
			raise ValueError("capacity 必须大于 0")

		self.capacity = capacity
		self.cache = {}                 # key -> Node

		# 哨兵节点，省去大量边界判断
		self.head = Node()              # head.next 是最近使用的
		self.tail = Node()              # tail.prev 是最久未使用的
		self.head.next = self.tail
		self.tail.prev = self.head

	# ---- 链表内部操作 ----

	def _add_to_head(self, node):
		"""把节点插到头部（标记为最近使用）"""
		node.prev = self.head
		node.next = self.head.next
		self.head.next.prev = node
		self.head.next = node

	def _remove(self, node):
		"""从链表中摘除节点"""
		node.prev.next = node.next
		node.next.prev = node.prev

	def _move_to_head(self, node):
		self._remove(node)
		self._add_to_head(node)

	def _remove_tail(self):
		"""删掉最久未使用的节点，返回它"""
		node = self.tail.prev
		if node is self.head:
			return None
		self._remove(node)
		return node

	# ---- 对外接口 ----

	def get(self, key):
		"""取不到返回 -1；取到了要把该节点移到头部"""
		node = self.cache.get(key)
		if node is None:
			return -1
		self._move_to_head(node)
		return node.value

	def put(self, key, value):
		node = self.cache.get(key)

		if node is not None:
			# 已存在：更新值并移到头部
			node.value = value
			self._move_to_head(node)
			return

		# 不存在：新建
		new_node = Node(key, value)
		self.cache[key] = new_node
		self._add_to_head(new_node)

		if len(self.cache) > self.capacity:
			removed = self._remove_tail()
			if removed is not None:
				del self.cache[removed.key]

	def keys_in_order(self):
		"""按「最近使用 -> 最久未使用」返回 key，用于观察内部状态"""
		res = []
		cur = self.head.next
		while cur is not self.tail:
			res.append(cur.key)
			cur = cur.next
		return res

	def __len__(self):
		return len(self.cache)


class LRUCacheOrderedDict(object):
	"""用 OrderedDict 的等价实现（工程上更推荐）"""

	def __init__(self, capacity):
		if capacity <= 0:
			raise ValueError("capacity 必须大于 0")
		self.capacity = capacity
		self.od = OrderedDict()

	def get(self, key):
		if key not in self.od:
			return -1
		self.od.move_to_end(key, last=False)   # 移到「最新」一端
		return self.od[key]

	def put(self, key, value):
		if key in self.od:
			self.od.move_to_end(key, last=False)
			self.od[key] = value
			return

		self.od[key] = value
		self.od.move_to_end(key, last=False)

		if len(self.od) > self.capacity:
			self.od.popitem(last=True)          # 从「最旧」一端弹出

	def keys_in_order(self):
		return list(self.od.keys())

	def __len__(self):
		return len(self.od)


if __name__ == "__main__":
	def run(name, cache_cls):
		print(f"\n══ {name} ══")
		c = cache_cls(2)

		c.put(1, 1)
		print(f"  put(1, 1)  -> 缓存 {c.keys_in_order()}")

		c.put(2, 2)
		print(f"  put(2, 2)  -> 缓存 {c.keys_in_order()}")

		v = c.get(1)
		print(f"  get(1) = {v}  -> 缓存 {c.keys_in_order()}（1 变成最近使用）")

		c.put(3, 3)
		print(f"  put(3, 3)  -> 容量满，淘汰最久未使用的 2，缓存 {c.keys_in_order()}")

		print(f"  get(2) = {c.get(2)}（已被淘汰，应为 -1）")
		print(f"  get(3) = {c.get(3)}")
		print(f"  get(1) = {c.get(1)}")

		c.put(4, 4)
		print(f"  put(4, 4)  -> 再淘汰最久的，缓存 {c.keys_in_order()}")

		print(f"  get(1) = {c.get(1)}（1 还在，应为 1）")
		print(f"  get(3) = {c.get(3)}（3 被淘汰了，应为 -1）")
		print(f"  get(4) = {c.get(4)}")

	run("手写双向链表版", LRUCache)
	run("OrderedDict 版", LRUCacheOrderedDict)

	print("\n\n── 两种实现随机对拍 ──")
	import random
	random.seed(31)

	bad = 0
	for trial in range(100):
		cap = random.randint(1, 5)
		a = LRUCache(cap)
		b = LRUCacheOrderedDict(cap)

		for _ in range(60):
			key = random.randint(1, 8)

			if random.random() < 0.5:
				val = random.randint(1, 100)
				a.put(key, val)
				b.put(key, val)
			else:
				ra = a.get(key)
				rb = b.get(key)
				if ra != rb:
					bad += 1

			# 内部顺序也必须一致
			if a.keys_in_order() != b.keys_in_order():
				bad += 1
				break

	print(f"  100 轮 × 60 次操作，不一致 {bad} 处 —— "
		  f"{'✓ 全部通过' if bad == 0 else '✗ 存在缺陷'}")

	print("\n── 边界情况 ──")
	try:
		LRUCache(0)
	except ValueError as e:
		print(f"  容量 0 正确报错：{e}")

	c = LRUCache(1)
	c.put(1, 1)
	c.put(2, 2)
	print(f"  容量 1 时放 1、2，缓存只剩 {c.keys_in_order()}（应为 [2]）")
	print(f"  get(1) = {c.get(1)}（应为 -1）")
	print(f"  get(2) = {c.get(2)}（应为 2）")
