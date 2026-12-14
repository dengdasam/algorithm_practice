"""并查集"""

class Data(object):
	"""数据的类型与结构（支持任何类型）
	"""

class unionFindSets(object):
	"""并查集类
	"""
	def __init__(self):
		"""初始化结构"""
		self.fatherMap = dict()
		self.sizeMap = dict()

	def makeSets(self, datas):
		"""初始化并查集
		"""
		self.fatherMap.clear()
		self.sizeMap.clear()
		for each in datas:
			self.fatherMap[each] = each
			self.sizeMap[each] = 1


	def findFather(self, data):
		"""查找数据的父节点，查找过程中打平链
		"""
		father = self.fatherMap.get(data)
		if father != data:
			father = self.findFather(father)

		self.fatherMap[data] = father
		return father


	def union(self, a, b):
		"""合并a,b所在的两个集合
		"""
		if a == None or b == None:
			return None

		aFather = self.findFather(a)
		bFather = self.findFather(b)

		if aFather != bFather:
			aSize = self.sizeMap.get(aFather)
			bSize = self.sizeMap.get(bFather)
			if aSize > bSize:
				self.fatherMap[bFather] = aFather
				self.sizeMap[aFather] = aSize + bSize
			else:
				self.fatherMap[aFather] = bFather
				self.sizeMap[bFather] = aSize + bSize

	def isSameSet(self, a, b):
		"""判断两个元素是否属于同一个集合"""
		if a is None or b is None:
			return False
		return self.findFather(a) == self.findFather(b)

	def setSize(self, a):
		"""返回 a 所在集合的大小"""
		return self.sizeMap.get(self.findFather(a), 0)


if __name__ == "__main__":
	print("── 初始：10 个独立元素 0..9 ──")
	ufs = unionFindSets()
	ufs.makeSets(list(range(10)))
	print("  每个元素各自一个集合，集合大小都是 1")

	print("\n── 逐步合并 ──")
	ops = [(1, 2), (3, 4), (1, 3), (5, 6), (7, 8), (5, 7), (1, 5)]
	for a, b in ops:
		ufs.union(a, b)
		print(f"  union({a}, {b})  后，{a} 所在集合大小 = {ufs.setSize(a)}")

	print("\n── 连通性检查 ──")
	checks = [(1, 5), (2, 8), (3, 7), (1, 9), (0, 4)]
	for a, b in checks:
		print(f"  {a} 与 {b} 是否同集合：{ufs.isSameSet(a, b)}")

	print("\n说明：1..8 已被合并成一整块，9 和 0 仍是独立的，")
	print("      所以前三个 True、后两个 False。")

	print("\n── 合并后的 fatherMap 快照 ──")
	for k in sorted(ufs.fatherMap.keys()):
		v = ufs.fatherMap[k]
		print(f"    {k} -> {v}{'  （自己是根）' if k == v else ''}")
