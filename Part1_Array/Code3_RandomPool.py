"""设计RandomPool结构

	功能： 不重复插入、删除、等概率随机返回
"""
import random

class RandomPool(object):

	def __init__(self):

		self.keyIndexMap = dict()
		self.indexKeyMap = dict()
		self.size = 0

	def insert(self, key):

		if self.keyIndexMap.get(key) == None:
			self.size += 1
			self.keyIndexMap[key] = self.size
			self.indexKeyMap[self.size] = key


	def delete(self, key):

		if self.keyIndexMap.get(key) != None:
			deleteIndex = self.keyIndexMap[key]
			lastKey = self.indexKeyMap[self.size]
			
			self.keyIndexMap[lastKey] = deleteIndex
			self.keyIndexMap.pop(key)

			self.indexKeyMap[deleteIndex] = lastKey
			self.indexKeyMap.pop(self.size)

			self.size -= 1

	
	def getRandom(self):
		if self.size == 0:
			raise IndexError("The structure is empty!")

		randNum = int(random.random() * self.size + 1)
		return self.indexKeyMap[randNum]


if __name__ == "__main__":
	pool = RandomPool()

	print("── 插入 10 个元素 A..J ──")
	for ch in "ABCDEFGHIJ":
		pool.insert(ch)
	print(f"  size = {pool.size}")
	print("  内容 =", sorted(pool.keyIndexMap.keys()))

	print("\n── 重复插入不应改变 size ──")
	pool.insert("A")
	pool.insert("E")
	print(f"  再插入 A、E 后 size = {pool.size}（应仍是 10）")

	print("\n── getRandom 抽样 2000 次的分布 ──")
	counts = dict()
	for _ in range(2000):
		k = pool.getRandom()
		counts[k] = counts.get(k, 0) + 1

	for k in sorted(counts.keys()):
		bar = "#" * (counts[k] // 10)
		print(f"    {k}: {counts[k]:>3}  {bar}")

	mx, mn = max(counts.values()), min(counts.values())
	print(f"\n  最多 {mx} 次 / 最少 {mn} 次（理论均匀值 200）")
	print(f"  是否等概率：{'✓ 分布均匀' if mx - mn < 100 else '✗ 分布明显不均'}")

	print("\n── 删除 C、H 后再抽样，确认已消失 ──")
	pool.delete("C")
	pool.delete("H")
	print(f"  size = {pool.size}")

	seen = set()
	for _ in range(2000):
		seen.add(pool.getRandom())
	print("  抽样出现过的元素 =", sorted(seen))
	print("  已删除的 C、H 未出现：", "✓" if "C" not in seen and "H" not in seen else "✗")

	print("\n── 删空后取随机应报错 ──")
	for k in list(pool.keyIndexMap.keys()):
		pool.delete(k)
	try:
		pool.getRandom()
	except IndexError as e:
		print(f"  正确捕获：{e}")
	print(f"  是否为 0：{pool.size == 0}")



