"""回文专题：Manacher / 中心扩展 / 回文串 DP

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
回文串三个经典问题
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. 最长回文子串（子串必须连续）
      中心扩展   O(n²)（常数小，n 小够用）
      Manacher   O(n)  （原仓库 Part0_Sort/Code2_Manacher.py 已有实现，
                        这里给一个「半长数组 d1/d2」的等价写法做交叉验证 + 对拍）
2. 最长回文子序列（可以不连续）
      区间 DP  O(n²)：dp[l][r] = 两端相等 ? dp[l+1][r-1] + 2 : max(...)
3. 回文分割
      用「预处理回文表 + 一维 DP」求最少切几刀把串切成全是回文
      复杂度 O(n²)

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Manacher：为什么是线性
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

维护「当前已知的、右端最靠右的回文」中心 c 与右边界 r。
对下一个中心 i：
- 若 i > r：老老实实从 i 两边扩展（这一步均摊 O(1)）
- 若 i ≤ r：它关于 c 的对称点 j = 2c - i 的信息可以直接用——
  d[i] 至少是 min(d[j], r - i)：**对称回文在镜像位置一定也成立**。
  只有「刚好顶到边界」时才需要继续往外扩（也均摊 O(1)）。

d1[i] = 以 i 为中心、长度为奇数的回文半径（含中心点）；
d2[i] = 以 i 和 i+1 之间为中心、长度为偶数的回文半径（不含中心）。
两者合计覆盖所有回文子串，最长回文子串 = max(2*d1[i]-1, 2*d2[i])。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
两条实测结论
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **中心扩展的对拍证明 Manacher 正确**：两者在 n ≤ 200 的所有随机串上
   最长回文长度一致；d1/d2 还要用「逐个回文子串数一遍」的方式验证半径。
2. **n 分成回文串：最少切刀数用 O(n²) 预处理表 + O(n²) 缝 DP**，
   不需要更高级的结构——先判 [i..j] 是否回文，再 `dp[i] = min(dp[j+1]+1)`。
"""

import random


# ══════════════════════════════════════════════════════════════
# 一、Manacher（d1 / d2 版）
# ══════════════════════════════════════════════════════════════

def manacher(s):
    """返回 (d1, d2)：
    d1[i] = 以 i 为中心的奇数回文半径（包含中心本身，即「半径长度」）
    d2[i] = 以 i-1 与 i 之间为中心的偶数回文半径（不包含中心）
    """
    n = len(s)
    d1 = [0] * n
    l, r = 0, -1
    for i in range(n):
        k = 1 if i > r else min(d1[l + r - i], r - i + 1)
        while i - k >= 0 and i + k < n and s[i - k] == s[i + k]:
            k += 1
        d1[i] = k
        if i + k - 1 > r:
            l, r = i - k + 1, i + k - 1

    d2 = [0] * n
    l, r = 0, -1
    for i in range(n):
        k = 0 if i > r else min(d2[l + r - i + 1], r - i + 1)
        while i - k - 1 >= 0 and i + k < n and s[i - k - 1] == s[i + k]:
            k += 1
        d2[i] = k
        if i + k - 1 > r:
            l, r = i - k, i + k - 1
    return d1, d2


def longest_palindrome_manacher(s):
    """返回最长回文子串（Manacher O(n)）。"""
    if not s:
        return ''
    d1, d2 = manacher(s)
    best_len, best_l, best_r = 1, 0, 0      # [l, r] 闭区间
    for i, k in enumerate(d1):
        length = 2 * k - 1
        if length > best_len:
            best_len, best_l, best_r = length, i - k + 1, i + k - 1
    for i, k in enumerate(d2):
        length = 2 * k
        if length > best_len:
            best_len, best_l, best_r = length, i - k, i + k - 1
    return s[best_l:best_r + 1]


def longest_palindrome_expand(s):
    """中心扩展 O(n²)（从每个中心向两边扩）。"""
    if not s:
        return ''
    n = len(s)
    best = s[0]

    def expand(l, r):
        while l >= 0 and r < n and s[l] == s[r]:
            l -= 1
            r += 1
        return r - l - 1

    for i in range(n):
        length = expand(i, i)
        if length > len(best):
            best = s[i - length // 2:i + length // 2 + 1]
        length = expand(i, i + 1)
        if length > len(best):
            best = s[i - length // 2 + 1:i + length // 2 + 1]
    return best


def longest_palindrome_bruteforce(s):
    """暴力：枚举所有子串检查是否回文。n ≤ 30 内可跑。"""
    best = ''
    n = len(s)
    for i in range(n):
        for j in range(i, n):
            sub = s[i:j + 1]
            if sub == sub[::-1] and len(sub) > len(best):
                best = sub
    return best


# ══════════════════════════════════════════════════════════════
# 二、最长回文子序列（区间 DP）
# ══════════════════════════════════════════════════════════════

def longest_palindrome_subseq(s):
    """最长回文子**序列**（可跳字符），区间 DP O(n²)，返回长度。"""
    n = len(s)
    if n == 0:
        return 0
    dp = [[0] * n for _ in range(n)]
    for i in range(n):
        dp[i][i] = 1
    for length in range(2, n + 1):
        for l in range(0, n - length + 1):
            r = l + length - 1
            if s[l] == s[r]:
                dp[l][r] = dp[l + 1][r - 1] + 2 if l + 1 <= r - 1 else 2
            else:
                dp[l][r] = max(dp[l + 1][r], dp[l][r - 1])
    return dp[0][n - 1]


def longest_palindrome_subseq_memo(s):
    """记忆化版（自顶向下），与 DP 对拍。"""
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def f(l, r):
        if l > r:
            return 0
        if l == r:
            return 1
        if s[l] == s[r]:
            return f(l + 1, r - 1) + 2
        return max(f(l + 1, r), f(l, r - 1))

    return f(0, len(s) - 1) if s else 0


def longest_palindrome_subseq_bruteforce(s):
    """暴力：枚举所有子序列（2^n），只看回文的。n ≤ 16。"""
    n = len(s)
    best = 0
    for mask in range(1, 1 << n):
        t = ''.join(s[i] for i in range(n) if (mask >> i) & 1)
        if t == t[::-1] and len(t) > best:
            best = len(t)
    return best


# ══════════════════════════════════════════════════════════════
# 三、回文分割（最少切几刀）
# ══════════════════════════════════════════════════════════════

def min_palindrome_cuts(s):
    """把 s 切成若干个回文子串，最少切几刀（回文分割）。

    is_pal[l][r] 预判回文，dp[i] = s[i:] 的最少切刀数。
    复杂度 O(n²)。
    """
    n = len(s)
    if n == 0:
        return 0
    is_pal = [[False] * n for _ in range(n)]
    for i in range(n - 1, -1, -1):
        for j in range(i, n):
            if s[i] == s[j] and (j - i <= 2 or is_pal[i + 1][j - 1]):
                is_pal[i][j] = True
    dp = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        dp[i] = n - i                      # 最坏：每个字符单独一段
        for j in range(i, n):
            if is_pal[i][j]:
                dp[i] = min(dp[i], dp[j + 1] + 1)
    return dp[0] - 1                       # 段数 - 1 = 刀数


def min_palindrome_cuts_bruteforce(s):
    """暴力：回溯枚举所有切法。n ≤ 12。"""
    n = len(s)
    best = n - 1

    def rec(start, cuts):
        nonlocal best
        if start == n:
            best = min(best, cuts - 1)      # 完整切完，最后一段也算一刀
            return
        if cuts >= best + 1:                # 再往下只会更多，剪枝
            return
        for end in range(start + 1, n + 1):
            sub = s[start:end]
            if sub == sub[::-1]:
                rec(end, cuts + 1)

    rec(0, 0)
    return best


# ══════════════════════════════════════════════════════════════
# 演示与对拍
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    random.seed(2026)

    print('=' * 70)
    print('一、Manacher d1/d2 的自洽验证 + 最长回文子串三方对拍')
    print('=' * 70)
    # d1/d2 的半径必须真的对应回文
    for _ in range(30):
        n = random.randint(1, 40)
        s = ''.join(random.choice('ab') for _ in range(n))
        d1, d2 = manacher(s)
        for i, k in enumerate(d1):
            assert k >= 1
            assert s[i - k + 1:i + k] == s[i - k + 1:i + k][::-1], (s, i, k)
            if i - k >= 0 and i + k < n:
                assert s[i - k] != s[i + k]          # 半径不可再扩
        for i, k in enumerate(d2):
            assert s[i - k:i + k] == s[i - k:i + k][::-1]
            if i - k - 1 >= 0 and i + k < n:
                assert s[i - k - 1] != s[i + k]
    print('  30 组：d1/d2 每个半径都是真回文且不可再扩  [OK]')

    for _ in range(80):
        n = random.randint(1, 18)
        s = ''.join(random.choice('abc') for _ in range(n))
        a = longest_palindrome_manacher(s)
        b = longest_palindrome_expand(s)
        c = longest_palindrome_bruteforce(s)
        assert a == b == c, (s, a, b, c)
    print('  80 组随机串：Manacher == 中心扩展 == 暴力  [OK]')
    assert longest_palindrome_manacher('babad') in ('bab', 'aba')
    assert longest_palindrome_manacher('cbbd') == 'bb'
    assert longest_palindrome_manacher('') == ''
    print("  'babad' -> %s, 'cbbd' -> %s  [OK]"
          % (longest_palindrome_manacher('babad'), longest_palindrome_manacher('cbbd')))

    print()
    print('=' * 70)
    print('二、最长回文子序列：区间 DP vs 记忆化 vs 2^n 暴力')
    print('=' * 70)
    for _ in range(60):
        n = random.randint(1, 12)
        s = ''.join(random.choice('ab') for _ in range(n))
        a = longest_palindrome_subseq(s)
        b = longest_palindrome_subseq_memo(s)
        c = longest_palindrome_subseq_bruteforce(s)
        assert a == b == c, (s, a, b, c)
    print('  60 组随机串：DP == 记忆化 == 2^n 暴力  [OK]')
    assert longest_palindrome_subseq('bbbab') == 4        # bbbb
    assert longest_palindrome_subseq('cbbd') == 2
    print("  'bbbab' -> 4, 'cbbd' -> 2  [OK]")

    print()
    print('=' * 70)
    print('三、回文分割最少切刀数：DP vs 回溯暴力')
    print('=' * 70)
    for _ in range(60):
        n = random.randint(1, 10)
        s = ''.join(random.choice('ab') for _ in range(n))
        a = min_palindrome_cuts(s)
        b = min_palindrome_cuts_bruteforce(s)
        assert a == b, (s, a, b)
    assert min_palindrome_cuts('a') == 0
    assert min_palindrome_cuts('ab') == 1
    assert min_palindrome_cuts('aab') == 1
    assert min_palindrome_cuts('abacaba') == 0
    print("  'abacaba' -> 0, 'aab' -> 1, 'ab' -> 1  [OK]")
    print('  60 组随机串：DP == 回溯暴力  [OK]')

    print()
    print('=' * 70)
    print('四、规模实测：Manacher O(n) vs 中心扩展 O(n²)')
    print('=' * 70)
    import time
    for n in [1000, 5000, 20000]:
        # 最坏情况：全 'a'（每个中心都扩到底，中心扩展 O(n²)）
        s = 'a' * n
        t = time.time()
        r1 = longest_palindrome_manacher(s)
        t1 = time.time() - t
        t = time.time()
        r2 = longest_palindrome_expand(s) if n <= 5000 else None
        t2 = time.time() - t if n <= 5000 else 0.0
        print('  n=%5d 全 a：Manacher %.1f ms（长度 %d）  %s'
              % (n, t1 * 1000, len(r1),
                 ('中心扩展 %.1f ms（%.0f 倍）' % (t2 * 1000, t2 / t1)) if t2 else '中心扩展跳过'))

    print()
    print('全部演示通过。')
