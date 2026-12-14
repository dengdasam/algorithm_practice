"""最长公共子序列（LCS, Longest Common Subsequence）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

给定两个字符串，求它们的最长公共子序列（不要求连续）。
例如 "ABCDGH" 与 "AEDFHR" 的 LCS 是 "ADH"，长度为 3。

注意区分：
  - 最长公共子序列（LCS）：不要求连续    —— 本文件
  - 最长公共子串（Longest Common Substring）：必须连续
    那个用 dp 时，一旦字符不等就清零：dp[i][j] = 0

LCS 是「编辑距离」和「diff 算法」的基础。
"""
import sys

sys.setrecursionlimit(10000)


def lcs_recursive(s1, s2):
	"""暴力递归（不记忆化），只用于小规模验证"""
	def go(i, j):
		if i == len(s1) or j == len(s2):
			return 0
		if s1[i] == s2[j]:
			return 1 + go(i + 1, j + 1)
		return max(go(i + 1, j), go(i, j + 1))

	return go(0, 0)


def lcs_dp(s1, s2):
	"""动态规划 O(m*n)

	dp[i][j] = s1 前 i 个字符 与 s2 前 j 个字符 的 LCS 长度

	转移：
	  s1[i-1] == s2[j-1] -> dp[i][j] = dp[i-1][j-1] + 1
	  否则               -> dp[i][j] = max(dp[i-1][j], dp[i][j-1])
	"""
	m, n = len(s1), len(s2)

	# 用滚动数组优化空间到 O(min(m,n))
	# 这里先写标准的二维版，便于理解
	dp = [[0] * (n + 1) for _ in range(m + 1)]

	for i in range(1, m + 1):
		for j in range(1, n + 1):
			if s1[i - 1] == s2[j - 1]:
				dp[i][j] = dp[i - 1][j - 1] + 1
			else:
				dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])

	return dp[m][n]


def lcs_dp_rolling(s1, s2):
	"""空间优化版：只用两行，O(min(m,n)) 空间"""
	# 让 s2 是较短的那个，节省空间
	if len(s1) < len(s2):
		s1, s2 = s2, s1

	n = len(s2)
	prev = [0] * (n + 1)
	cur = [0] * (n + 1)

	for i in range(1, len(s1) + 1):
		for j in range(1, n + 1):
			if s1[i - 1] == s2[j - 1]:
				cur[j] = prev[j - 1] + 1
			else:
				cur[j] = max(prev[j], cur[j - 1])
		prev, cur = cur, prev
		# 清空 cur，避免上一轮残留影响
		for j in range(n + 1):
			cur[j] = 0

	return prev[n]


def lcs_with_string(s1, s2):
	"""返回 (长度, LCS 字符串本身)，通过回溯 dp 表得到"""
	m, n = len(s1), len(s2)
	dp = [[0] * (n + 1) for _ in range(m + 1)]

	for i in range(1, m + 1):
		for j in range(1, n + 1):
			if s1[i - 1] == s2[j - 1]:
				dp[i][j] = dp[i - 1][j - 1] + 1
			else:
				dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])

	# 从右下角回溯
	chars = []
	i, j = m, n
	while i > 0 and j > 0:
		if s1[i - 1] == s2[j - 1]:
			chars.append(s1[i - 1])
			i -= 1
			j -= 1
		elif dp[i - 1][j] >= dp[i][j - 1]:
			i -= 1
		else:
			j -= 1

	chars.reverse()
	return dp[m][n], "".join(chars)


def longest_common_substring(s1, s2):
	"""对照组：最长公共「子串」（必须连续）

	dp[i][j] 表示以 s1[i-1]、s2[j-1] 结尾的公共子串长度；
	一旦字符不等就归零，这正是与子序列的关键区别。
	"""
	m, n = len(s1), len(s2)
	dp = [[0] * (n + 1) for _ in range(m + 1)]
	best = 0

	for i in range(1, m + 1):
		for j in range(1, n + 1):
			if s1[i - 1] == s2[j - 1]:
				dp[i][j] = dp[i - 1][j - 1] + 1
				best = max(best, dp[i][j])

	return best


if __name__ == "__main__":
	cases = [
		("ABCDGH", "AEDFHR", 3),
		("AGGTAB", "GXTXAYB", 4),
		("abcde", "ace", 3),
		("abc", "abc", 3),
		("abc", "def", 0),
		("", "abc", 0),
		("aaaa", "aa", 2),
	]

	print(f"{'s1':<12} {'s2':<12} {'期望':>4} {'二维':>4} {'滚动':>4}  一致")
	print("-" * 56)

	for s1, s2, expect in cases:
		a = lcs_dp(s1, s2)
		b = lcs_dp_rolling(s1, s2)
		flag = "✓" if a == b == expect else "✗"
		print(f"{s1!r:<12} {s2!r:<12} {expect:>4} {a:>4} {b:>4}  {flag}")

	print("\n── 还原 LCS 字符串 ──")
	s1, s2 = "AGGTAB", "GXTXAYB"
	length, sub = lcs_with_string(s1, s2)
	print(f"  s1 = {s1!r}")
	print(f"  s2 = {s2!r}")
	print(f"  LCS = {sub!r}（长度 {length}）")

	# 验证 sub 确实是两者的子序列
	def is_subseq(part, whole):
		it = iter(whole)
		return all(ch in it for ch in part)

	print(f"  是 s1 的子序列：{'✓' if is_subseq(sub, s1) else '✗'}")
	print(f"  是 s2 的子序列：{'✓' if is_subseq(sub, s2) else '✗'}")

	print("\n── 与「最长公共子串」的区别 ──")
	pairs = [
		("ABCDGH", "AEDFHR"),
		("abcde", "abfde"),
		("xyaz", "zayx"),
	]
	print(f"  {'s1':<10} {'s2':<10} {'子序列':>6} {'子串':>6}")
	print("  " + "-" * 40)
	for s1, s2 in pairs:
		print(f"  {s1:<10} {s2:<10} {lcs_dp(s1, s2):>6} {longest_common_substring(s1, s2):>6}")

	print("\n  可以看到「子串」结果总是 <= 「子序列」结果，")
	print("  因为子串要求连续，约束更强。")

	print("\n── 暴力法对拍（短串，200 组）──")
	import random
	random.seed(11)
	bad = 0
	for _ in range(200):
		n1 = random.randint(0, 8)
		n2 = random.randint(0, 8)
		a = "".join(random.choice("abc") for _ in range(n1))
		b = "".join(random.choice("abc") for _ in range(n2))

		r1 = lcs_recursive(a, b)
		r2 = lcs_dp(a, b)
		r3 = lcs_dp_rolling(a, b)

		if not (r1 == r2 == r3):
			bad += 1
			if bad <= 3:
				print(f"  ✗ {a!r} vs {b!r}: 递归={r1} dp={r2} 滚动={r3}")

	print(f"  200 组中不一致 {bad} 组 —— "
		  f"{'✓ 全部通过' if bad == 0 else '✗ 存在缺陷'}")
