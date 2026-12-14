"""跳表结构（空间换时间 链表+二分法的结合）

跳表的由来： 链表的插入和删除操作时间复杂度是O(1)，但是查询操作时间复杂度O(N)，
	为了提高计算速度，就有了跳表的概念

跳表的性质：
	1) 有很多层结构组成
	2) 每一层都是一个有序的链表
	3) 最底层的链表包含所有元素
	4) 如果一个元素出现在level i的链表中，则它在level i之下的链表中也都会出现
	5) 每个节点包含两个指针 a.指向同一链表中下一个元素的指针 b.指向下面一层的元素的指针

注意： 一个数能够到第几层是通过概率决定的

原文件是一个未完成的骨架（findNext / find 未定义、nextNodes.append() 缺参数、
没有 import random），下面补成可运行的完整实现。
"""
import random


PROBABILITY = 0.5


class SkipListNode(object):
	"""跳表的节点结构

	nextNodes[i] 表示「第 i 层的下一个节点」，
	层数不固定，按概率在插入时决定。
	"""
	def __init__(self, value, level=0):
		self.value = value
		self.nextNodes = [None] * (level + 1)


class SkipList(object):
	"""跳表

	head 是哨兵头节点，它的层数等于当前跳表的最大层数。
	"""

	def __init__(self):
		self.size = 0
		self.maxLevel = 0
		self.head = SkipListNode(None, 0)

	def getHead(self):
		return self.head

	# ---------- 内部工具 ----------

	def _random_level(self):
		"""抛硬币决定这个新节点能升到第几层"""
		level = 0
		while random.random() < PROBABILITY:
			level += 1
		return level

	def _find_predecessors(self, value):
		"""返回每一层中「最后一个小于 value 的节点」组成的列表。

		这是跳表所有操作的核心：从最高层开始，能往右就往右，
		不能往右就下一层，一路记下每层的前驱。
		"""
		predecessors = [None] * (self.maxLevel + 1)
		current = self.head
		for level in range(self.maxLevel, -1, -1):
			while (current.nextNodes[level] is not None
				   and current.nextNodes[level].value < value):
				current = current.nextNodes[level]
			predecessors[level] = current
		return predecessors

	# ---------- 对外接口 ----------

	def add(self, newValue):
		"""添加新的元素（已存在则不重复添加）"""
		if self.contains(newValue):
			return False

		level = self._random_level()

		# 若新节点层数超过当前最大层，先把 head 补齐
		while level > self.maxLevel:
			self.head.nextNodes.append(None)
			self.maxLevel += 1

		newNode = SkipListNode(newValue, level)
		predecessors = self._find_predecessors(newValue)

		# 从新节点的最高层往下，逐层插入
		for lv in range(level, -1, -1):
			newNode.nextNodes[lv] = predecessors[lv].nextNodes[lv]
			predecessors[lv].nextNodes[lv] = newNode

		self.size += 1
		return True

	def contains(self, value):
		node = self.find(value)
		return node is not None and node.value is not None and self.equalTo(node.value, value)

	def find(self, value):
		"""查找 value 对应的节点，找不到返回 None"""
		predecessors = self._find_predecessors(value)
		candidate = predecessors[0].nextNodes[0]
		if candidate is not None and candidate.value == value:
			return candidate
		return None

	def delete(self, value):
		"""删除一个元素，返回是否真的删掉了"""
		predecessors = self._find_predecessors(value)
		target = predecessors[0].nextNodes[0]

		if target is None or target.value != value:
			return False

		# 逐层摘链（只处理 target 真正存在的那些层）
		for lv in range(len(target.nextNodes)):
			if predecessors[lv].nextNodes[lv] is target:
				predecessors[lv].nextNodes[lv] = target.nextNodes[lv]

		# 顺手把顶部空掉的那些层收掉
		while self.maxLevel > 0 and self.head.nextNodes[self.maxLevel] is None:
			self.head.nextNodes.pop()
			self.maxLevel -= 1

		self.size -= 1
		return True

	def equalTo(self, a, b):
		return a == b

	def to_list(self):
		"""按层导出，便于观察结构"""
		layers = []
		for lv in range(self.maxLevel, -1, -1):
			row = []
			cur = self.head.nextNodes[lv]
			while cur is not None:
				row.append(cur.value)
				cur = cur.nextNodes[lv]
			layers.append((lv, row))
		return layers

	def items(self):
		"""返回最底层的有序元素"""
		res = []
		cur = self.head.nextNodes[0]
		while cur is not None:
			res.append(cur.value)
			cur = cur.nextNodes[0]
		return res


"""跳表与红黑树的比较

1. skiplist的复杂度和红黑树一样，但是实现起来更加简单
2. 在并发环境下，红黑树进行插入和删除操作的时候，需要一些rebalance操作，需要大量的锁
	skiplist需要锁相对较少
"""


if __name__ == "__main__":
	random.seed(7)   # 固定种子，保证每次演示的分层结构一致

	sl = SkipList()

	values = [3, 6, 7, 9, 12, 19, 17, 26, 21, 25, 30]
	print("── 依次插入 ──")
	print("  ", values)
	for v in values:
		sl.add(v)

	print(f"\n  size = {sl.size}，最大层数 = {sl.maxLevel}")

	print("\n── 跳表分层结构（上层稀疏、下层完整）──")
	for lv, row in sl.to_list():
		print(f"  L{lv}: " + " -> ".join(str(x) for x in row))

	print("\n── 有序性检查 ──")
	items = sl.items()
	print("  最底层 =", items)
	print("  是否有序：", "✓" if items == sorted(items) else "✗")

	print("\n── 查找 ──")
	for v in [7, 19, 30, 100]:
		node = sl.find(v)
		print(f"  find({v}) -> {'找到' if node else '未找到'}")

	print("\n── 删除 19 与 7 ──")
	for v in [19, 7]:
		print(f"  delete({v}) = {sl.delete(v)}")
	print("  最底层 =", sl.items())
	print(f"  size = {sl.size}")

	print("\n── 重复插入不应生效 ──")
	print("  add(12)（已存在）= ", sl.add(12))
	print(f"  size 仍是 {sl.size}")

	print("\n── 与内置 set 对拍：随机 300 次操作 ──")
	random.seed(2024)
	sl2 = SkipList()
	ref = set()
	bad = 0
	for _ in range(300):
		op = random.random()
		v = random.randint(1, 50)
		if op < 0.6:
			sl2.add(v)
			ref.add(v)
		elif op < 0.85:
			sl2.delete(v)
			ref.discard(v)
		else:
			if sl2.contains(v) != (v in ref):
				bad += 1

		if sl2.items() != sorted(ref):
			bad += 1
			break

	print(f"  300 次随机操作后，内容与 set 是否一致："
		  f"{'✓ 是' if bad == 0 else '✗ 否'}")
	print(f"  最终元素个数 {sl2.size}，set 大小 {len(ref)}")
