"""最长递增子序列（LIS, Longest Increasing Subsequence）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

给定一个无序数组，求最长递增子序列的长度。
注意「子序列」不要求连续，只要求下标递增、值也递增。

三种解法，复杂度依次降低：
  1. 暴力递归         O(2^n)           —— 用来验证正确性
  2. 动态规划         O(n^2)           —— dp[i] 表示以 i 结尾的 LIS 长度
  3. 贪心 + 二分      O(n log n)       —— tails 数组 + bisect

第三种的核心：维护一个 tails 数组，tails[k] 表示
「所有长度为 k+1 的递增子序列中，结尾最小的那个值」。
结尾越小，后面越容易接上新元素，所以这个贪心是安全的。

注意：tails 本身不是某个真实的 LIS，只是长度对得上。
要还原具体路径需要额外记录前驱。
"""
import bisect


def lis_bruteforce(nums):
	"""暴力递归：对每个位置选或不选（仅用于小数组验证）"""
	n = len(nums)

	def dfs(i, last):
		"""从 i 开始往后挑，上一个选的值为 last"""
		best = 0
		for j in range(i, n):
			if nums[j] > last:
				best = max(best, 1 + dfs(j + 1, nums[j]))
		return best

	return dfs(0, float('-inf'))


def lis_dp(nums):
	"""动态规划 O(n^2)

	dp[i] = 以 nums[i] 结尾的最长递增子序列长度
	      = 1 + max(dp[j])  其中 j<i 且 nums[j]<nums[i]
	"""
	n = len(nums)
	if n == 0:
		return 0

	dp = [1] * n
	for i in range(1, n):
		for j in range(i):
			if nums[j] < nums[i]:
				dp[i] = max(dp[i], dp[j] + 1)

	return max(dp)


def lis_dp_with_path(nums):
	"""动态规划 + 记录前驱，返回 (长度, 具体的子序列)"""
	n = len(nums)
	if n == 0:
		return 0, []

	dp = [1] * n
	prev = [-1] * n

	for i in range(1, n):
		for j in range(i):
			if nums[j] < nums[i] and dp[j] + 1 > dp[i]:
				dp[i] = dp[j] + 1
				prev[i] = j

	# 找最大长度的结尾位置
	end = max(range(n), key=lambda i: dp[i])

	path = []
	cur = end
	while cur != -1:
		path.append(nums[cur])
		cur = prev[cur]
	path.reverse()

	return dp[end], path


def lis_greedy(nums):
	"""贪心 + 二分 O(n log n)

	tails[len-1] 记录长度为 len 的递增子序列的最小结尾值。
	对每个 x：
	  - 若 x 大于所有 tails，说明能接在最长的后面，长度 +1
	  - 否则找到第一个 >= x 的位置，用 x 替换它
	    （用更小的值占位，给后面留出更大空间）
	"""
	tails = []

	for x in nums:
		pos = bisect.bisect_left(tails, x)
		if pos == len(tails):
			tails.append(x)
		else:
			tails[pos] = x

	return len(tails)


def lis_strict_check(nums):
	"""辅助：验证 lis_dp_with_path 返回的序列确实是递增子序列"""
	length, path = lis_dp_with_path(nums)
	if not path:
		return length == 0
	if any(path[i] >= path[i + 1] for i in range(len(path) - 1)):
		return False
	return len(path) == length


if __name__ == "__main__":
	cases = [
		([10, 9, 2, 5, 3, 7, 101, 18], 4, "经典用例"),
		([0, 1, 0, 3, 2, 3], 4, "含重复值"),
		([7, 7, 7, 7], 1, "全部相同，严格递增只能取 1 个"),
		([1, 2, 3, 4, 5], 5, "本身递增"),
		([5, 4, 3, 2, 1], 1, "完全递减"),
		([], 0, "空数组"),
	]

	print(f"{'数组':<34} {'期望':>4} {'O(n^2)':>7} {'O(nlogn)':>9}  一致")
	print("-" * 72)

	for nums, expect, note in cases:
		a = lis_dp(nums)
		b = lis_greedy(nums)
		flag = "✓" if a == b == expect else "✗"
		print(f"{str(nums):<34} {expect:>4} {a:>7} {b:>9}  {flag}  # {note}")

	print("\n── 还原具体子序列 ──")
	nums = [10, 9, 2, 5, 3, 7, 101, 18]
	length, path = lis_dp_with_path(nums)
	print(f"  数组 = {nums}")
	print(f"  长度 = {length}，子序列 = {path}")
	print(f"  是否为合法的递增子序列：{'✓' if lis_strict_check(nums) else '✗'}")

	print("\n── 暴力法对拍（n<=12，共 200 组）──")
	import random
	random.seed(7)
	bad = 0
	for _ in range(200):
		n = random.randint(0, 12)
		arr = [random.randint(-10, 10) for _ in range(n)]

		r1 = lis_bruteforce(arr)
		r2 = lis_dp(arr)
		r3 = lis_greedy(arr)

		if not (r1 == r2 == r3):
			bad += 1
			if bad <= 3:
				print(f"  ✗ {arr}: 暴力={r1} dp={r2} 贪心={r3}")

	print(f"  200 组中不一致 {bad} 组 —— "
		  f"{'✓ 全部通过' if bad == 0 else '✗ 存在缺陷'}")

	print("\n── 三种解的复杂度对比（n = 500）──")
	import time
	big = [random.randint(0, 10000) for _ in range(500)]

	t = time.perf_counter(); r_dp = lis_dp(big); t_dp = time.perf_counter() - t
	t = time.perf_counter(); r_gr = lis_greedy(big); t_gr = time.perf_counter() - t

	print(f"  O(n^2)    结果 {r_dp}，用时 {t_dp*1000:.1f} ms")
	print(f"  O(nlogn)  结果 {r_gr}，用时 {t_gr*1000:.1f} ms")
	print(f"  加速约 {t_dp/t_gr:.0f} 倍")
