"""股票买卖系列（状态机 DP）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

这一系列是「状态机 DP」最有代表性的题型：把「持有 / 不持有股票」
当成状态，用转移来描述买卖行为。

四道经典题：
  1. 只能买卖一次                     —— 记录历史最低价
  2. 可以无限次买卖                   —— 累加所有上涨段
  3. 最多买卖两次                     —— 双向 DP
  4. 含冷冻期（卖后隔一天才能买）      —— 状态机 DP

统一的状态定义（第 4 题最完整）：
  hold[i]  第 i 天结束时「持有股票」的最大收益
  free[i]  第 i 天结束时「不持有」的最大收益
  cool[i]  第 i 天结束时「处于冷冻期」的收益（仅第 4 题需要）
"""


def max_profit_once(prices):
	"""只能买卖一次：记录历史最低价，每天算「今天卖能赚多少」"""
	if not prices:
		return 0

	min_price = prices[0]
	best = 0

	for p in prices[1:]:
		best = max(best, p - min_price)
		min_price = min(min_price, p)

	return best


def max_profit_unlimited(prices):
	"""可以无限次买卖：所有「上涨的相邻差」都吃下来"""
	profit = 0
	for i in range(1, len(prices)):
		if prices[i] > prices[i - 1]:
			profit += prices[i] - prices[i - 1]
	return profit


def max_profit_twice(prices):
	"""最多买卖两次

	思路：以每个位置为分界，左边做一次的最大收益 + 右边做一次的最大收益。
	先正着算 left[i]（0..i 内一次交易的最大收益），
	再倒着算 right[i]（i..n-1 内一次交易的最大收益），最后取 max(left[i]+right[i+1])。
	"""
	n = len(prices)
	if n < 2:
		return 0

	# left[i]：前 i+1 天（0..i）内做一次交易的最大收益
	left = [0] * n
	min_price = prices[0]
	for i in range(1, n):
		left[i] = max(left[i - 1], prices[i] - min_price)
		min_price = min(min_price, prices[i])

	# right[i]：从第 i 天到最后，做一次交易的最大收益
	right = [0] * n
	max_price = prices[-1]
	for i in range(n - 2, -1, -1):
		right[i] = max(right[i + 1], max_price - prices[i])
		max_price = max(max_price, prices[i])

	# 在某个位置切开，左边一次 + 右边一次
	best = 0
	for i in range(n):
		b = left[i] + (right[i + 1] if i + 1 < n else 0)
		best = max(best, b)

	return best


def max_profit_with_cooldown(prices):
	"""含冷冻期：卖出后第二天不能买入

	三个状态：
	  hold  持有股票        —— 昨天就持有，或今天买入
	  free  不持有且不在冷冻期 —— 昨天就不持有，或今天冷冻期结束
	  cool  今天刚卖出进入冷冻期
	"""
	if not prices:
		return 0

	hold = -prices[0]     # 第 0 天买入
	free = 0              # 什么都不做
	cool = 0              # 不可能第 0 天就卖出

	for p in prices[1:]:
		new_hold = max(hold, free - p)   # 继续持有，或从 free 状态买入
		new_cool = hold + p              # 今天卖出
		new_free = max(free, cool)       # 继续不持有，或冷冻期结束

		hold, cool, free = new_hold, new_cool, new_free

	return max(free, cool)


def brute_force_best(prices, max_k=None):
	"""暴力枚举所有买卖方案（仅用于小数组验证）

	prices 很短时可用；max_k 为 None 表示买卖次数不限。
	"""
	n = len(prices)
	best = 0

	def go(day, holding, bought_price, k_used):
		nonlocal best
		if day == n:
			return 0

		# 选择：什么都不做
		res = go(day + 1, holding, bought_price, k_used)

		if holding:
			# 选择：卖出
			profit = prices[day] - bought_price
			res = max(res, profit + go(day + 1, False, None, k_used))
		else:
			# 选择：买入（受次数限制）
			if max_k is None or k_used < max_k:
				res = max(res, go(day + 1, True, prices[day], k_used + 1))

		return res

	return go(0, False, None, 0)


if __name__ == "__main__":
	print("── 1. 只能买卖一次 ──")
	cases_once = [
		([7, 1, 5, 3, 6, 4], 5),
		([7, 6, 4, 3, 1], 0),
		([1], 0),
		([], 0),
		([2, 4, 1], 2),
	]
	for prices, expect in cases_once:
		got = max_profit_once(prices)
		print(f"  {str(prices):<22} -> {got:<4} 期望 {expect:<4} "
			  f"{'✓' if got == expect else '✗'}")

	print("\n── 2. 无限次买卖 ──")
	cases_unlimited = [
		([7, 1, 5, 3, 6, 4], 7),
		([1, 2, 3, 4, 5], 4),
		([7, 6, 4, 3, 1], 0),
		([], 0),
	]
	for prices, expect in cases_unlimited:
		got = max_profit_unlimited(prices)
		print(f"  {str(prices):<22} -> {got:<4} 期望 {expect:<4} "
			  f"{'✓' if got == expect else '✗'}")

	print("\n── 3. 最多买卖两次 ──")
	cases_two = [
		([3, 3, 5, 0, 0, 3, 1, 4], 6),
		([1, 2, 3, 4, 5], 4),
		([7, 6, 4, 3, 1], 0),
		([1], 0),
	]
	for prices, expect in cases_two:
		got = max_profit_twice(prices)
		print(f"  {str(prices):<26} -> {got:<4} 期望 {expect:<4} "
			  f"{'✓' if got == expect else '✗'}")

	print("\n── 4. 含冷冻期 ──")
	cases_cool = [
		([1, 2, 3, 0, 2], 3),
		([1], 0),
		([2, 1, 4], 3),
	]
	for prices, expect in cases_cool:
		got = max_profit_with_cooldown(prices)
		print(f"  {str(prices):<22} -> {got:<4} 期望 {expect:<4} "
			  f"{'✓' if got == expect else '✗'}")

	print("\n  说明 [1,2,3,0,2] 为什么是 3：")
	print("    第 1 天买(1)、第 2 天卖(2) 得 1，第 3 天冷冻，第 4 天买(0)、第 5 天卖(2) 得 2 -> 共 3")
	print("    若想赚 3+2：第 2 天买(1)、第 3 天卖(3) 得 2，第 4 天是冷冻期不能买，")
	print("    只能第 5 天买(2) —— 但第 5 天已是最后一天，无法卖出。所以拿不到 4。")
	print("    这正是冷冻期约束的体现。")

	print("\n── 暴力法对拍 ──")
	import random
	random.seed(5)
	bad = 0

	for _ in range(120):
		n = random.randint(0, 7)
		prices = [random.randint(1, 10) for _ in range(n)]

		if n > 0:
			r1 = max_profit_once(prices)
			b1 = brute_force_best(prices, max_k=1)
			if r1 != b1:
				bad += 1
				if bad <= 3:
					print(f"  ✗ 一次买卖 {prices}: 结果={r1} 暴力={b1}")

			r2 = max_profit_unlimited(prices)
			b2 = brute_force_best(prices, max_k=None)
			if r2 != b2:
				bad += 1
				if bad <= 3:
					print(f"  ✗ 无限次 {prices}: 结果={r2} 暴力={b2}")

			r3 = max_profit_twice(prices)
			b3 = brute_force_best(prices, max_k=2)
			if r3 != b3:
				bad += 1
				if bad <= 3:
					print(f"  ✗ 最多两次 {prices}: 结果={r3} 暴力={b3}")

	print(f"  120 组 × 3 类，共不一致 {bad} 处 —— "
		  f"{'✓ 全部通过' if bad == 0 else '✗ 存在缺陷'}")
