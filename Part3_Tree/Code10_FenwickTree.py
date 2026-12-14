"""树状数组（Binary Indexed Tree, BIT / Fenwick Tree）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

用途：高效维护一个数组的「前缀和」，并支持单点修改。
  - 朴素做法：改一个数 O(1) 更新，但求前缀和 O(n)
  - 前缀和数组：求前缀和 O(1)，但改一个数要 O(n) 重建
  - 树状数组：两者都是 O(log n)

核心思想：用 lowbit 把下标「跳跃式」组织成树。
  lowbit(x) = x & (-x)         取 x 最低位的 1
  update: i += lowbit(i)       向上更新
  query:  i -= lowbit(i)       向下累加

以 n=8 为例，c[i] 覆盖的区间：
  c[1] = a[1]
  c[2] = a[1..2]
  c[3] = a[3]
  c[4] = a[1..4]
  c[5] = a[5]
  c[6] = a[5..6]
  c[7] = a[7]
  c[8] = a[1..8]

注意：树状数组的下标从 1 开始（0 的 lowbit 是 0，会死循环）。
这里对外接口用 0-based，内部统一 +1。
"""


class FenwickTree(object):
	"""树状数组：单点修改 + 前缀和查询，均为 O(log n)"""

	def __init__(self, data=None, n=0):
		"""
		data: 初始数组；若只给 n，则视为全 0
		"""
		if data is not None:
			self.n = len(data)
			self.tree = [0] * (self.n + 1)
			# 逐个 add，O(n log n)
			for i, v in enumerate(data):
				self.add(i, v)
		else:
			self.n = n
			self.tree = [0] * (n + 1)

	@staticmethod
	def _lowbit(x):
		"""取 x 最低位的 1 对应的值"""
		return x & (-x)

	def add(self, i, delta):
		"""把下标 i（0-based）处的值增加 delta"""
		i += 1                    # 转成 1-based
		while i <= self.n:
			self.tree[i] += delta
			i += self._lowbit(i)

	def update(self, i, value):
		"""把下标 i 设为 value（差值更新）"""
		old = self.prefix_sum(i) - self.prefix_sum(i - 1) if i > 0 else self.prefix_sum(0)
		self.add(i, value - old)

	def prefix_sum(self, i):
		"""求 [0..i] 的和（含 i）"""
		if i < 0:
			return 0
		if i >= self.n:
			i = self.n - 1

		i += 1
		total = 0
		while i > 0:
			total += self.tree[i]
			i -= self._lowbit(i)
		return total

	def range_sum(self, l, r):
		"""求 [l..r] 的和（含两端）"""
		if l > r:
			return 0
		return self.prefix_sum(r) - self.prefix_sum(l - 1)


if __name__ == "__main__":
	import random

	data = [1, 3, 5, 7, 9, 11, 13, 15]
	bit = FenwickTree(data)

	print("── 初始数组 ──")
	print(f"  {data}")

	print("\n── 内部 tree 数组（1-based，tree[0] 不用）──")
	print(f"  {bit.tree[1:]}")

	print("\n── 前缀和（与朴素累加对拍）──")
	print(f"  {'i':>2} {'BIT':>6} {'朴素':>6}  一致")
	print("  " + "-" * 26)
	for i in range(len(data)):
		a = bit.prefix_sum(i)
		b = sum(data[:i + 1])
		print(f"  {i:>2} {a:>6} {b:>6}  {'✓' if a == b else '✗'}")

	print("\n── 区间和 ──")
	checks = [(0, 3, 16), (2, 5, 32), (7, 7, 15), (0, 7, 64)]
	for l, r, expect in checks:
		got = bit.range_sum(l, r)
		print(f"  sum[{l}..{r}] = {got:<4} 期望 {expect:<4} "
			  f"{'✓' if got == expect else '✗'}")

	print("\n── 单点修改：把下标 3 从 7 改成 100 ──")
	bit.update(3, 100)
	data[3] = 100
	print(f"  修改后前缀和 0..3 = {bit.prefix_sum(3)}，朴素 = {sum(data[:4])}")
	print(f"  修改后区间 2..5 = {bit.range_sum(2, 5)}，朴素 = {sum(data[2:6])}")

	print("\n── 随机对拍：1000 次随机修改 + 查询 ──")
	random.seed(19)
	n = 50
	arr = [random.randint(-20, 20) for _ in range(n)]
	tree = FenwickTree(arr)

	bad = 0
	for _ in range(1000):
		if random.random() < 0.5:
			# 修改
			i = random.randrange(n)
			v = random.randint(-20, 20)
			tree.update(i, v)
			arr[i] = v
		else:
			# 查询
			l = random.randrange(n)
			r = random.randint(l, n - 1)
			if tree.range_sum(l, r) != sum(arr[l:r + 1]):
				bad += 1

	print(f"  1000 次操作，不一致 {bad} 次 —— "
		  f"{'✓ 全部通过' if bad == 0 else '✗ 存在缺陷'}")

	print("\n── 复杂度对比 ──")
	import time
	n = 200000
	arr = [1] * n

	# 树状数组
	bit = FenwickTree(arr)
	t0 = time.perf_counter()
	s = 0
	for i in range(0, n, 1000):
		s += bit.range_sum(0, i)
	t_bit = time.perf_counter() - t0

	# 朴素
	t0 = time.perf_counter()
	s2 = 0
	for i in range(0, n, 1000):
		s2 += sum(arr[0:i + 1])
	t_naive = time.perf_counter() - t0

	print(f"  n = {n}，查询 200 次区间和：")
	print(f"    树状数组   {t_bit*1000:8.2f} ms")
	print(f"    朴素累加   {t_naive*1000:8.2f} ms")
	print(f"    结果是否一致：{'✓' if s == s2 else '✗'}")
	print(f"    加速约 {t_naive/t_bit:.0f} 倍")
