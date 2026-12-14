"""编辑距离（Levenshtein Distance）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

给定两个字符串，求把 word1 变成 word2 所需的最少操作次数。
允许三种操作，每种代价都是 1：
  - 插入一个字符
  - 删除一个字符
  - 替换一个字符

这是编译器纠错、拼写检查、DNA 序列比对、diff 工具的核心算法。

转移方程（dp[i][j] 表示 word1 前 i 个字符变成 word2 前 j 个字符的最小代价）：
  dp[i][0] = i            （全删掉）
  dp[0][j] = j            （全插入）
  word1[i-1] == word2[j-1] -> dp[i][j] = dp[i-1][j-1]
  否则                     -> dp[i][j] = 1 + min(
                                  dp[i-1][j],      # 删除
                                  dp[i][j-1],      # 插入
                                  dp[i-1][j-1])    # 替换
"""
import sys

sys.setrecursionlimit(10000)


def edit_distance_recursive(word1, word2):
	"""暴力递归，仅用于小规模验证"""
	def go(i, j):
		if i == 0:
			return j          # word1 空了，只能一个个插入
		if j == 0:
			return i          # word2 空了，只能一个个删除

		if word1[i - 1] == word2[j - 1]:
			return go(i - 1, j - 1)

		return 1 + min(
			go(i - 1, j),       # 删除
			go(i, j - 1),       # 插入
			go(i - 1, j - 1),   # 替换
		)

	return go(len(word1), len(word2))


def edit_distance(word1, word2):
	"""动态规划 O(m*n)，二维版，便于理解"""
	m, n = len(word1), len(word2)

	dp = [[0] * (n + 1) for _ in range(m + 1)]

	# 边界
	for i in range(m + 1):
		dp[i][0] = i
	for j in range(n + 1):
		dp[0][j] = j

	for i in range(1, m + 1):
		for j in range(1, n + 1):
			if word1[i - 1] == word2[j - 1]:
				dp[i][j] = dp[i - 1][j - 1]
			else:
				dp[i][j] = 1 + min(
					dp[i - 1][j],       # 删除 word1[i-1]
					dp[i][j - 1],       # 插入 word2[j-1]
					dp[i - 1][j - 1],   # 替换
				)

	return dp[m][n]


def edit_distance_rolling(word1, word2):
	"""空间优化版：只用两行，O(min(m,n)) 空间"""
	if len(word1) < len(word2):
		word1, word2 = word2, word1

	n = len(word2)
	prev = list(range(n + 1))

	for i in range(1, len(word1) + 1):
		cur = [i] + [0] * n
		for j in range(1, n + 1):
			if word1[i - 1] == word2[j - 1]:
				cur[j] = prev[j - 1]
			else:
				cur[j] = 1 + min(prev[j], cur[j - 1], prev[j - 1])
		prev = cur

	return prev[n]


def edit_distance_with_ops(word1, word2):
	"""返回 (距离, 操作序列)，通过回溯 dp 表还原具体怎么改"""
	m, n = len(word1), len(word2)
	dp = [[0] * (n + 1) for _ in range(m + 1)]

	for i in range(m + 1):
		dp[i][0] = i
	for j in range(n + 1):
		dp[0][j] = j

	for i in range(1, m + 1):
		for j in range(1, n + 1):
			if word1[i - 1] == word2[j - 1]:
				dp[i][j] = dp[i - 1][j - 1]
			else:
				dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])

	# 从右下角回溯
	ops = []
	i, j = m, n
	while i > 0 or j > 0:
		if i > 0 and j > 0 and word1[i - 1] == word2[j - 1]:
			i -= 1
			j -= 1
		elif i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + 1:
			ops.append(f"替换 {word1[i-1]} -> {word2[j-1]}")
			i -= 1
			j -= 1
		elif i > 0 and dp[i][j] == dp[i - 1][j] + 1:
			ops.append(f"删除 {word1[i-1]}")
			i -= 1
		else:
			ops.append(f"插入 {word2[j-1]}")
			j -= 1

	ops.reverse()
	return dp[m][n], ops


if __name__ == "__main__":
	cases = [
		("horse", "ros", 3),
		("intention", "execution", 5),
		("kitten", "sitting", 3),
		("", "", 0),
		("", "abc", 3),
		("abc", "", 3),
		("abc", "abc", 0),
		("abc", "abd", 1),
	]

	print(f"{'word1':<12} {'word2':<12} {'期望':>4} {'二维':>4} {'滚动':>4}  一致")
	print("-" * 58)

	for w1, w2, expect in cases:
		a = edit_distance(w1, w2)
		b = edit_distance_rolling(w1, w2)
		flag = "✓" if a == b == expect else "✗"
		print(f"{w1!r:<12} {w2!r:<12} {expect:>4} {a:>4} {b:>4}  {flag}")

	print("\n── 还原操作序列 ──")
	for w1, w2 in [("horse", "ros"), ("kitten", "sitting")]:
		dist, ops = edit_distance_with_ops(w1, w2)
		print(f"\n  {w1!r} -> {w2!r}，距离 {dist}：")
		for k, op in enumerate(ops, 1):
			print(f"    {k}. {op}")

	print("\n── 对称性检查：距离应对称 ──")
	pairs = [("abc", "xyz"), ("hello", "help"), ("", "abc")]
	print(f"  {'w1':<10} {'w2':<10} {'d(w1,w2)':>9} {'d(w2,w1)':>9}  对称")
	print("  " + "-" * 46)
	for w1, w2 in pairs:
		d1 = edit_distance(w1, w2)
		d2 = edit_distance(w2, w1)
		print(f"  {w1!r:<10} {w2!r:<10} {d1:>9} {d2:>9}  "
			  f"{'✓' if d1 == d2 else '✗'}")

	print("\n── 暴力法对拍（短串，150 组）──")
	import random
	random.seed(3)
	bad = 0
	for _ in range(150):
		n1 = random.randint(0, 5)
		n2 = random.randint(0, 5)
		a = "".join(random.choice("abc") for _ in range(n1))
		b = "".join(random.choice("abc") for _ in range(n2))

		r1 = edit_distance_recursive(a, b)
		r2 = edit_distance(a, b)
		r3 = edit_distance_rolling(a, b)

		if not (r1 == r2 == r3):
			bad += 1
			if bad <= 3:
				print(f"  ✗ {a!r} -> {b!r}: 递归={r1} dp={r2} 滚动={r3}")

	print(f"  150 组中不一致 {bad} 组 —— "
		  f"{'✓ 全部通过' if bad == 0 else '✗ 存在缺陷'}")
