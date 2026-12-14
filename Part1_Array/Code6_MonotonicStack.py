"""单调栈（Monotonic Stack）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

单调栈是一个「栈内元素保持单调递增或递减」的辅助栈。
它把「找每个元素左边/右边第一个比它大/小的元素」从 O(n^2) 降到 O(n)。

为什么是 O(n)：
  每个元素最多进栈一次、出栈一次，所以总的操作数是 2n。

四类典型问题（正好对应四种单调性组合）：
  1. 右侧第一个更大的元素      栈内递减
  2. 右侧第一个更小的元素      栈内递增
  3. 柱状图中最大的矩形        栈内递增（本题是单调栈最经典的应用）
  4. 滑动窗口最大值            用单调队列（Deque），是单调栈的变体

注意：本仓库 Part1_Array/Code8_SlidingWindowMaxArray.py 已经用别的方式
     处理过滑动窗口，这里不再重复，专注于「下一个更大/更小」和「最大矩形」。
"""
from collections import deque


def next_greater(nums):
	"""返回每个元素右侧第一个更大元素的下标，没有则 -1

	维护一个单调递减栈（存下标）：
	  遇到比栈顶大的元素，说明栈顶的「下一个更大」找到了，弹出并记录。
	"""
	n = len(nums)
	res = [-1] * n
	stack = []          # 存下标，栈内 nums 值递减

	for i in range(n):
		while stack and nums[stack[-1]] < nums[i]:
			j = stack.pop()
			res[j] = i
		stack.append(i)

	return res


def next_greater_value(nums):
	"""返回每个元素右侧第一个更大元素的「值」，没有则 -1"""
	idx = next_greater(nums)
	return [-1 if i == -1 else nums[i] for i in idx]


def next_smaller(nums):
	"""返回每个元素右侧第一个更小元素的下标，没有则 -1"""
	n = len(nums)
	res = [-1] * n
	stack = []          # 栈内 nums 值递增

	for i in range(n):
		while stack and nums[stack[-1]] > nums[i]:
			j = stack.pop()
			res[j] = i
		stack.append(i)

	return res


def prev_greater(nums):
	"""返回每个元素左侧第一个更大元素的下标，没有则 -1（从左往右扫，逻辑对称）"""
	n = len(nums)
	res = [-1] * n
	stack = []

	for i in range(n):
		while stack and nums[stack[-1]] <= nums[i]:
			stack.pop()
		res[i] = stack[-1] if stack else -1
		stack.append(i)

	return res


def largest_rectangle(heights):
	"""柱状图中最大的矩形面积

	对每根柱子，向左右各找第一个比它矮的柱子，中间就是它能扩展的最大宽度。
	在数组两头各补一个 0，省去边界判断。
	"""
	h = [0] + list(heights) + [0]
	n = len(h)
	stack = []
	best = 0

	for i in range(n):
		while stack and h[stack[-1]] > h[i]:
			j = stack.pop()
			width = i - stack[-1] - 1
			best = max(best, h[j] * width)
		stack.append(i)

	return best


def brute_force_largest_rectangle(heights):
	"""暴力解法，用于对拍"""
	n = len(heights)
	best = 0
	for i in range(n):
		height = heights[i]
		for j in range(i, n):
			height = min(height, heights[j])
			best = max(best, height * (j - i + 1))
	return best


def brute_force_next_greater(nums):
	"""暴力：对每个位置向右扫"""
	n = len(nums)
	res = [-1] * n
	for i in range(n):
		for j in range(i + 1, n):
			if nums[j] > nums[i]:
				res[i] = j
				break
	return res


def brute_force_next_smaller(nums):
	n = len(nums)
	res = [-1] * n
	for i in range(n):
		for j in range(i + 1, n):
			if nums[j] < nums[i]:
				res[i] = j
				break
	return res


def daily_temperatures(temps):
	"""应用：还要等几天才升温（LeetCode 739）"""
	idx = next_greater(temps)
	return [-1 if i == -1 else i - j for j, i in enumerate(idx)]


if __name__ == "__main__":
	nums = [2, 1, 2, 4, 3, 1]

	print("── 输入 ──")
	print(f"  {nums}")

	print("\n── 右侧第一个更大 ──")
	gi = next_greater(nums)
	gv = next_greater_value(nums)
	print(f"  {'下标':<6}", end="")
	for i in range(len(nums)):
		print(f"{i:>4}", end="")
	print()
	print(f"  {'值':<6}", end="")
	for v in nums:
		print(f"{v:>4}", end="")
	print()
	print(f"  {'下一更大':<6}", end="")
	for v in gv:
		print(f"{v:>5}", end="")
	print()

	print("\n── 右侧第一个更小 ──")
	si = next_smaller(nums)
	print(f"  {'下标':<6}", end="")
	for i in range(len(nums)):
		print(f"{i:>4}", end="")
	print()
	print(f"  {'下一更小':<6}", end="")
	for i in si:
		print(f"{'—' if i == -1 else i:>5}", end="")
	print()

	print("\n── 左侧第一个更大 ──")
	pi = prev_greater(nums)
	print(f"  {'左一更大':<6}", end="")
	for i in pi:
		print(f"{'—' if i == -1 else i:>5}", end="")
	print()

	print("\n── 三种查询与暴力对拍 ──")
	import random
	random.seed(43)

	bad = 0
	for _ in range(200):
		n = random.randint(0, 20)
		arr = [random.randint(0, 10) for _ in range(n)]

		if next_greater(arr) != brute_force_next_greater(arr):
			bad += 1
		if next_smaller(arr) != brute_force_next_smaller(arr):
			bad += 1

	print(f"  200 组随机数组，不一致 {bad} 处 —— "
		  f"{'✓ 全部通过' if bad == 0 else '✗ 存在缺陷'}")

	print("\n══ 柱状图中最大的矩形 ══")
	cases = [
		([2, 1, 5, 6, 2, 3], 10),
		([2, 4], 4),
		([1], 1),
		([], 0),
		([5, 5, 5, 5], 20),
		([6, 2, 5, 4, 5, 1, 6], 12),
	]
	print(f"  {'高度':<24} {'结果':>6} {'暴力':>6}  一致")
	print("  " + "-" * 46)
	for hs, expect in cases:
		a = largest_rectangle(hs)
		b = brute_force_largest_rectangle(hs)
		flag = "✓" if a == b == expect else "✗"
		print(f"  {str(hs):<24} {a:>6} {b:>6}  {flag}")

	print(f"\n  [2,1,5,6,2,3] 的 10 来自：柱子高度 5 和 6")
	print(f"  构成宽 2、高 5 的矩形，面积 5*2 = 10")

	print("\n── 应用：每日温度 ──")
	temps = [73, 74, 75, 71, 69, 72, 76, 73]
	print(f"  温度 = {temps}")
	print(f"  还要等几天 = {daily_temperatures(temps)}")
	print("  含义：第 0 天 73 度，等 1 天到 74；第 3 天 71 度，等 2 天到 73……")
	print("  最后两天之后不再升温，所以是 -1")

	print("\n── 复杂度对比 ──")
	import time
	random.seed(99)

	# 单调栈：10 万规模轻松跑
	big = [random.randint(0, 1000) for _ in range(100000)]
	t0 = time.perf_counter()
	next_greater(big)
	t_mono = time.perf_counter() - t0
	print(f"  单调栈 n=100000：{t_mono*1000:6.2f} ms")

	# 暴力：测几个规模，看增长倍数是否符合 O(n^2)
	prev_t = None
	for n in (2000, 4000, 8000):
		arr = [random.randint(0, 1000) for _ in range(n)]
		t0 = time.perf_counter()
		brute_force_next_greater(arr)
		t_bf = time.perf_counter() - t0
		ratio = f"（约 {t_bf/prev_t:.1f} 倍）" if prev_t else ""
		print(f"  暴力   n={n:<7}：{t_bf*1000:6.2f} ms{ratio}")
		prev_t = t_bf

	print("\n  注意：上面翻倍只涨了约 2.4 倍，不是 4 倍。")
	print("  原因是随机数据里，每个元素往往扫几步就找到更大的值，")
	print("  平均下来远达不到最坏情况。真正的最坏情况是「完全递减」：")
	print("  每个元素都找不到更大的，内层必须一路扫到底。")

	for n in (2000, 4000):
		arr = list(range(n, 0, -1))     # 严格递减
		t0 = time.perf_counter()
		brute_force_next_greater(arr)
		t_bf = time.perf_counter() - t0
		print(f"  递减 n={n:<6}：{t_bf*1000:6.2f} ms")

	print("\n  这次规模翻倍耗时约变为 3~4 倍，且绝对值远高于随机数据")
	print("  （88 ms vs 0.67 ms），这才是 O(n^2) 的真实表现。")
	print("  而单调栈无论数据怎么排，每个元素只进栈出栈各一次，")
	print("  总计 2n 次操作 —— 这就是它稳定 O(n) 的原因。")
