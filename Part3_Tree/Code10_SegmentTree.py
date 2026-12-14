"""线段树（Segment Tree）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

与树状数组的分工：
  - 树状数组：只能维护「可减」的聚合（区间和、区间异或），实现简单
  - 线段树： 能维护任意「可合并」的聚合（区间和、最值、gcd、矩阵乘…），
             功能更强，代码也更长

本文件实现支持「区间查询」和「区间修改」的版本，用「懒标记（lazy tag）」
把区间修改摊还到 O(log n)。

结构：
  用 4n 大小的数组存树，节点 i 的左右孩子是 2i 和 2i+1。
  tree[i] 存区间 [l, r] 的聚合结果。
  lazy[i] 存「还没下发给孩子的修改量」。

三个核心操作：
  build   自底向上建树           O(n)
  update  区间修改（带懒标记）    O(log n)
  query   区间查询（带懒标记下推） O(log n)
"""
import sys

sys.setrecursionlimit(100000)


class SegmentTree(object):
	"""区间加 + 区间求和的线段树"""

	def __init__(self, data):
		self.n = len(data)
		self.tree = [0] * (4 * max(self.n, 1))
		self.lazy = [0] * (4 * max(self.n, 1))
		if self.n:
			self._build(1, 0, self.n - 1, data)

	def _build(self, node, l, r, data):
		if l == r:
			self.tree[node] = data[l]
			return
		mid = (l + r) // 2
		self._build(node * 2, l, mid, data)
		self._build(node * 2 + 1, mid + 1, r, data)
		self.tree[node] = self.tree[node * 2] + self.tree[node * 2 + 1]

	def _push_down(self, node, l, r):
		"""把当前节点的懒标记下发给两个孩子"""
		if self.lazy[node] == 0:
			return

		mid = (l + r) // 2
		left, right = node * 2, node * 2 + 1
		tag = self.lazy[node]

		# 左孩子长度 mid-l+1，右孩子长度 r-mid
		self.tree[left] += tag * (mid - l + 1)
		self.tree[right] += tag * (r - mid)
		self.lazy[left] += tag
		self.lazy[right] += tag

		self.lazy[node] = 0

	def update(self, ql, qr, delta):
		"""把区间 [ql, qr] 的每个元素加上 delta"""
		if ql > qr or self.n == 0:
			return
		self._update(1, 0, self.n - 1, ql, qr, delta)

	def _update(self, node, l, r, ql, qr, delta):
		if ql <= l and r <= qr:
			# 完全覆盖，直接打标记
			self.tree[node] += delta * (r - l + 1)
			self.lazy[node] += delta
			return

		self._push_down(node, l, r)

		mid = (l + r) // 2
		if ql <= mid:
			self._update(node * 2, l, mid, ql, qr, delta)
		if qr > mid:
			self._update(node * 2 + 1, mid + 1, r, ql, qr, delta)

		self.tree[node] = self.tree[node * 2] + self.tree[node * 2 + 1]

	def query(self, ql, qr):
		"""返回区间 [ql, qr] 的和"""
		if ql > qr or self.n == 0:
			return 0
		return self._query(1, 0, self.n - 1, ql, qr)

	def _query(self, node, l, r, ql, qr):
		if ql <= l and r <= qr:
			return self.tree[node]

		self._push_down(node, l, r)

		mid = (l + r) // 2
		total = 0
		if ql <= mid:
			total += self._query(node * 2, l, mid, ql, qr)
		if qr > mid:
			total += self._query(node * 2 + 1, mid + 1, r, ql, qr)

		return total


class SegmentTreeMax(object):
	"""区间求最大值 + 区间加 的线段树（演示「可合并」的另一种聚合）"""

	def __init__(self, data):
		self.n = len(data)
		self.NEG = float('-inf')
		self.tree = [self.NEG] * (4 * max(self.n, 1))
		self.lazy = [0] * (4 * max(self.n, 1))
		if self.n:
			self._build(1, 0, self.n - 1, data)

	def _build(self, node, l, r, data):
		if l == r:
			self.tree[node] = data[l]
			return
		mid = (l + r) // 2
		self._build(node * 2, l, mid, data)
		self._build(node * 2 + 1, mid + 1, r, data)
		self.tree[node] = max(self.tree[node * 2], self.tree[node * 2 + 1])

	def _push_down(self, node):
		if self.lazy[node] == 0:
			return
		tag = self.lazy[node]
		for child in (node * 2, node * 2 + 1):
			if self.tree[child] != self.NEG:
				self.tree[child] += tag
				self.lazy[child] += tag
		self.lazy[node] = 0

	def update(self, ql, qr, delta):
		if ql > qr or self.n == 0:
			return
		self._update(1, 0, self.n - 1, ql, qr, delta)

	def _update(self, node, l, r, ql, qr, delta):
		if ql <= l and r <= qr:
			self.tree[node] += delta
			self.lazy[node] += delta
			return

		self._push_down(node)
		mid = (l + r) // 2
		if ql <= mid:
			self._update(node * 2, l, mid, ql, qr, delta)
		if qr > mid:
			self._update(node * 2 + 1, mid + 1, r, ql, qr, delta)
		self.tree[node] = max(self.tree[node * 2], self.tree[node * 2 + 1])

	def query_max(self, ql, qr):
		if ql > qr or self.n == 0:
			return self.NEG
		return self._query(1, 0, self.n - 1, ql, qr)

	def _query(self, node, l, r, ql, qr):
		if ql <= l and r <= qr:
			return self.tree[node]

		self._push_down(node)
		mid = (l + r) // 2
		best = self.NEG
		if ql <= mid:
			best = max(best, self._query(node * 2, l, mid, ql, qr))
		if qr > mid:
			best = max(best, self._query(node * 2 + 1, mid + 1, r, ql, qr))
		return best


if __name__ == "__main__":
	import random

	data = [1, 3, 5, 7, 9, 11, 13, 15]
	st = SegmentTree(data)

	print("── 初始数组 ──")
	print(f"  {data}")

	print("\n── 区间和查询 ──")
	checks = [(0, 7, 64), (0, 0, 1), (2, 5, 32), (3, 3, 7)]
	for l, r, expect in checks:
		got = st.query(l, r)
		print(f"  sum[{l}..{r}] = {got:<4} 期望 {expect:<4} "
			  f"{'✓' if got == expect else '✗'}")

	print("\n── 区间修改：[2..5] 每个元素 +10 ──")
	st.update(2, 5, 10)
	expect = [1, 3, 15, 17, 19, 21, 13, 15]
	print(f"  修改后应变为 {expect}")
	print(f"  整段和 = {st.query(0, 7)}，期望 {sum(expect)} "
		  f"{'✓' if st.query(0, 7) == sum(expect) else '✗'}")
	print(f"  区间 [2..5] 和 = {st.query(2, 5)}，期望 {sum(expect[2:6])} "
		  f"{'✓' if st.query(2, 5) == sum(expect[2:6]) else '✗'}")

	print("\n── 随机对拍：1500 次随机操作（含区间修改）──")
	random.seed(23)
	n = 40
	arr = [random.randint(-10, 10) for _ in range(n)]
	tree = SegmentTree(arr)
	tree_max = SegmentTreeMax(arr)

	bad = 0
	for _ in range(1500):
		l = random.randrange(n)
		r = random.randint(l, n - 1)
		op = random.random()

		if op < 0.4:
			# 区间加
			d = random.randint(-5, 5)
			tree.update(l, r, d)
			tree_max.update(l, r, d)
			for i in range(l, r + 1):
				arr[i] += d
		elif op < 0.7:
			# 区间和
			if tree.query(l, r) != sum(arr[l:r + 1]):
				bad += 1
		else:
			# 区间最大值
			if tree_max.query_max(l, r) != max(arr[l:r + 1]):
				bad += 1

	print(f"  1500 次操作，不一致 {bad} 次 —— "
		  f"{'✓ 全部通过' if bad == 0 else '✗ 存在缺陷'}")

	print("\n── 与树状数组对比 ──")
	print("  树状数组：只能做区间和这类「可减」的聚合，代码短")
	print("  线段树：  能做区间最值、区间 add 这类「可合并」的聚合，功能强")
	print("  上面的 SegmentTreeMax 就是树状数组做不到的：")
	print(f"    修改后区间 [0..7] 的最大值 = {tree_max.query_max(0, 7)}")

	print("\n── 边界情况 ──")
	empty = SegmentTree([])
	print(f"  空数组 query = {empty.query(0, 0)}")
	single = SegmentTree([42])
	print(f"  单元素 [42] query(0,0) = {single.query(0, 0)}")
	single.update(0, 0, 8)
	print(f"  加 8 后 = {single.query(0, 0)}")
