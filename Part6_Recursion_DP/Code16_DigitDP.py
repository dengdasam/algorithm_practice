"""区间 DP 之后的另一条线：数位 DP（Digit DP）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
什么叫「数位 DP」
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

普通 DP 遍历的是「下标」；数位 DP 遍历的是**一个整数的二进制/十进制表示**
的每一位，状态里除了「处理到第几位」，还必须带上「是否被上界卡住」。

问题原型：统计 [0, N] 中「满足某个数位条件」的数有多少个。N 可以到 10^18，
不能枚举 1..N，只能一位一位地构造：

    状态：dp[pos][tight][...其它约束...]
        pos   当前在处理第几位（从最高位往低位）
        tight 前面已选的前缀是否与 N 完全相同（1 = 已卡住上界，本位的上界
               = N 这一位的数字；0 = 已经比 N 小，本位 0..9 任选）
    边界：pos == 数位长度
    转移：枚举本位数 d ∈ [0, limit]，limit = tight ? N[pos] : 9，
          新 tight = tight and (d == N[pos])
    答案：从 dp[最高位][tight=1] 出发

「是否被上界卡住」这个布尔量就是数位 DP 与普通 DP 唯一的区别。
它把「1..N 的枚举」压成了「位数 × 约束状态」个状态。

另一种等价写法是记忆化搜索：dp(pos, tight, ...)，但注意 **tight=1 的状态
不能被复用**（不同 N 前缀对应不同的限制），所以记忆化只缓存 tight=0 的转移。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
本文件的三道题
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. count_without_duplicate_adjacent：统计 [1, N] 中十进制表示**相邻两位不相同**的数
   （如 121 可以，122 不行）。约束状态 = 上一位数字（0..9），
   用 10 做「还没选过」的哨兵。

2. count_with_digit_sum：统计 [1, N] 中**各位数字之和等于 target** 的数。
   约束状态 = 当前和；数位之和最大 9*18=162，状态极小。

3. count_containing_digit：统计 [1, N] 中**含有数字 d** 的数有多少个。
   约束状态 = 布尔「是否已经出现过 d」（前导零不算）。本题也可以
   用「总数 - 不含 d 的个数」的容斥，两种写法都给出并对拍。

这三道正好是三类约束的代表：**相邻关系**（依赖上一位）、**累计量**（和）、
**是否出现过**（布尔）。数位 DP 的难点几乎都在这类「需要带进状态的
额外信息」上，而不是递推本身。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
本文件提供什么
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    count_without_duplicate_adjacent(N)       自底向上数位 DP         O(位数 × 10)
    count_without_duplicate_adjacent_memo(N)  记忆化搜索（交叉验证）
    count_with_digit_sum(N, target)           各位数字和 = target
    count_with_digit_sum_memo(N, target)
    count_containing_digit(N, d)              含数字 d（DP 直接做）
    count_containing_digit_by_complement(N, d) 容斥版（总数 - 不含）
    count_without_digit(N, d)                 不含数字 d（辅助）
    brute_force_*(N, ...)                     暴力枚举 1..N（对拍用）
    _digits(n)                                十进制数位拆分

对拍策略（不能自证）：
    DP ↔ 记忆化搜索（同状态不同实现）
    DP ↔ 暴力枚举 1..N（完全不同的范式）
    容斥版 ↔ 直接版（两个解题思路互相验证）
    小数据（N ≤ 10^4）全量暴力，N 到 10^18 只跑 DP 验证耗时与量级。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
一条实测结论（跑演示得到）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

**数位 DP 的状态数很小，两种写法耗时在同一量级（差在常数倍），
选哪个看代码 readability——记忆化版几乎可以直接照抄递推式。**
位数 18（N = 10^18-1）实测：自底向上 0.25 ms vs 记忆化 0.31 ms，
因为数位 DP 每位只有 10 个数字、状态数只是「位数 × 10 左右」，
谁都不慢；但记忆化版只写「递归 + 缓存」两行，更短也更不容易写错状态转移。

这与区间 DP 的结论**相反**：区间 DP 要求算出整张 O(n²) 表，记忆化省不掉状态、
反要多付递归与 dict 开销（Code14 实测慢约 2 倍）；数位 DP 的状态本来就是
「按位伸展」出来的稀疏集合，记忆化天然契合。

顺便记录一个**数位 DP 最常踩的坑**：前导零必须单独处理。
把「首位取 0」也当成数字 0 的上一位，会让 n=10 这种数因为「第二位是 0、
上一位也算 0」而被误判为相邻相同——正确做法是加 `started` 标志，
前导零阶段不更新 `prev`。本文件第 1 题的 DP 与记忆化两版都按这个写法展开。
"""


import random
import time
from functools import lru_cache


def _digits(n):
    """把非负整数 n 拆成十进制数位列表（高位在前）。n=0 返回 [0]。"""
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError('n 必须是非负整数')
    if n == 0:
        return [0]
    out = []
    while n > 0:
        out.append(n % 10)
        n //= 10
    out.reverse()
    return out


def _check_nonneg(n):
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError('n 必须是非负整数')


# ══════════════════════════════════════════════════════════════
# 一、相邻两位不同的数（依赖「上一位」的约束）
# ══════════════════════════════════════════════════════════════

def count_without_duplicate_adjacent(n):
    """统计 [1, n] 中，十进制表示里没有相邻两位相同的数的个数。

    例：n=11 -> 1..9 共 9 个，10 可以（1,0 不同），11 不行（1,1） -> 10 个。
    """
    _check_nonneg(n)
    if n == 0:
        return 0
    digits = _digits(n)
    L = len(digits)

    # 状态 = (tight, started, prev)：started=False 时处于前导零阶段，
    # 这时的 d 不进入 prev（否则首位 0 会被当成「上一位是 0」，
    # 把「10」这种第二位正好是 0 的数误判为相邻相同）。
    # 用 dict 表示稀疏状态：数位 DP 的状态数很小，dict 足够。
    dp = {(1, 0, 10): 1}       # (tight, started, prev) -> 方案数
    for pos in range(L):
        ndp = {}
        nd = digits[pos]
        for (tight, started, prev), ways in dp.items():
            limit = nd if tight else 9
            for d in range(0, limit + 1):
                nt = 1 if (tight and d == nd) else 0
                if not started and d == 0:
                    key = (nt, 0, 10)
                else:
                    if prev != 10 and d == prev:
                        continue
                    key = (nt, 1, d)
                ndp[key] = ndp.get(key, 0) + ways
        dp = ndp

    total = sum(ways for (tight, started, prev), ways in dp.items() if started)
    return total


def count_without_duplicate_adjacent_memo(n):
    """记忆化搜索版：状态 (pos, tight, started, prev)，与 DP 版同状态。"""
    _check_nonneg(n)
    if n == 0:
        return 0
    digits = _digits(n)
    L = len(digits)

    @lru_cache(maxsize=None)
    def dp(pos, tight, started, prev):
        if pos == L:
            return 1 if started else 0
        limit = digits[pos] if tight else 9
        total = 0
        for d in range(0, limit + 1):
            nt = 1 if (tight and d == digits[pos]) else 0
            if not started and d == 0:
                total += dp(pos + 1, nt, 0, 10)     # 仍是前导零
                continue
            if prev != 10 and d == prev:
                continue
            total += dp(pos + 1, nt, 1, d)
        return total

    return dp(0, 1, 0, 10)


def brute_force_without_duplicate_adjacent(n):
    """暴力：逐个检查 1..n 的十进制表示是否无相邻相同位。"""
    _check_nonneg(n)
    cnt = 0
    for x in range(1, n + 1):
        s = str(x)
        if all(s[i] != s[i + 1] for i in range(len(s) - 1)):
            cnt += 1
    return cnt


# ══════════════════════════════════════════════════════════════
# 二、各位数字之和等于 target（「累计量」约束）
# ══════════════════════════════════════════════════════════════

def count_with_digit_sum(n, target):
    """统计 [1, n] 中各位数字之和等于 target 的数的个数。"""
    _check_nonneg(n)
    if not isinstance(target, int) or isinstance(target, bool) or target < 0:
        raise ValueError('target 必须是非负整数')
    if n == 0:
        return 0
    digits = _digits(n)
    L = len(digits)
    max_sum = 9 * L
    if target > max_sum:
        return 0

    # dp[tight][s] = 处理到当前位，和 s 的路径数
    dp = [[0] * (max_sum + 1) for _ in range(2)]
    dp[1][0] = 1

    for pos in range(L):
        ndp = [[0] * (max_sum + 1) for _ in range(2)]
        nd = digits[pos]
        for tight in range(2):
            limit = nd if tight else 9
            row = dp[tight]
            for s in range(max_sum - limit + 1):
                ways = row[s]
                if ways == 0:
                    continue
                for d in range(0, limit + 1):
                    nt = 1 if (tight and d == nd) else 0
                    ndp[nt][s + d] += ways
        dp = ndp

    res = dp[0][target] + dp[1][target]
    # 去掉数字 0（前导零那条）：0 的数位和是 0，只在 target==0 时被计入
    if target == 0:
        res -= 1
    return res


def count_with_digit_sum_memo(n, target):
    """记忆化搜索版：dp(pos, tight, s)。"""
    _check_nonneg(n)
    if n == 0:
        return 0
    digits = _digits(n)
    L = len(digits)

    @lru_cache(maxsize=None)
    def dp(pos, tight, s):
        if pos == L:
            return 1 if s == target else 0
        limit = digits[pos] if tight else 9
        total = 0
        for d in range(0, limit + 1):
            if s + d > target:
                break
            total += dp(pos + 1, 1 if (tight and d == digits[pos]) else 0, s + d)
        return total

    res = dp(0, 1, 0)
    if target == 0:
        res -= 1
    return res


def brute_force_digit_sum(n, target):
    """暴力：逐个算十进制数位和。"""
    _check_nonneg(n)
    cnt = 0
    for x in range(1, n + 1):
        s = 0
        y = x
        while y:
            s += y % 10
            y //= 10
        if s == target:
            cnt += 1
    return cnt


# ══════════════════════════════════════════════════════════════
# 三、含某个数字 d（「是否出现过」的布尔约束）+ 容斥写法
# ══════════════════════════════════════════════════════════════

def count_without_digit(n, d):
    """统计 [1, n] 中十进制表示**不含**数字 d 的数。

    状态 = (pos, tight, done)：done 表示前导零阶段是否已经结束。
    d ∈ 0..9；注意 d=0 时「不含 0」的判法要和前导零区分开：
    数字本身不允许出现 0 这个位，但前导零不算数位。
    """
    _check_nonneg(n)
    if not isinstance(d, int) or isinstance(d, bool) or not 0 <= d <= 9:
        raise ValueError('d 必须是 0..9 的整数')
    if n == 0:
        return 0
    digits = _digits(n)
    L = len(digits)

    @lru_cache(maxsize=None)
    def dp(pos, tight, started):
        if pos == L:
            return 1 if started else 0      # 全 0 不算一个数
        limit = digits[pos] if tight else 9
        total = 0
        for x in range(0, limit + 1):
            nt = 1 if (tight and x == digits[pos]) else 0
            if not started and x == 0:
                total += dp(pos + 1, nt, False)   # 仍是前导零
                continue
            if x == d:
                continue                       # 出现了禁止数字
            total += dp(pos + 1, nt, True)
        return total

    return dp(0, 1, False)


def count_containing_digit(n, d):
    """统计 [1, n] 中十进制表示**含**数字 d 的数的个数（直接数位 DP）。"""
    _check_nonneg(n)
    if not isinstance(d, int) or isinstance(d, bool) or not 0 <= d <= 9:
        raise ValueError('d 必须是 0..9 的整数')
    if n == 0:
        return 0
    digits = _digits(n)
    L = len(digits)

    @lru_cache(maxsize=None)
    def dp(pos, tight, started, found):
        if pos == L:
            if not started:
                return 0                    # 数字 0 不算
            return 1 if found else 0
        limit = digits[pos] if tight else 9
        total = 0
        for x in range(0, limit + 1):
            nt = 1 if (tight and x == digits[pos]) else 0
            if not started and x == 0:
                total += dp(pos + 1, nt, False, found)
                continue
            total += dp(pos + 1, nt, True, found or (x == d))
        return total

    return dp(0, 1, False, False)


def count_containing_digit_by_complement(n, d):
    """容斥：含 d 的个数 = 总个数 n - 不含 d 的个数。"""
    _check_nonneg(n)
    return n - count_without_digit(n, d)


def brute_force_containing_digit(n, d):
    """暴力：逐个数检查十进制表示中是否出现字符 d。"""
    _check_nonneg(n)
    return sum(1 for x in range(1, n + 1) if str(d) in str(x))


# ══════════════════════════════════════════════════════════════
# 四、演示与对拍
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    random.seed(2026)

    print('=' * 70)
    print('一、相邻两位不同的数')
    print('=' * 70)
    for n in [11, 100, 1234]:
        a = count_without_duplicate_adjacent(n)
        b = count_without_duplicate_adjacent_memo(n)
        c = brute_force_without_duplicate_adjacent(n)
        assert a == b == c, (n, a, b, c)
        print('  n = %6d   数位DP = %d   记忆化 = %d   暴力 = %d   [OK]'
              % (n, a, b, c))
    big = 10 ** 18 - 1
    t = time.time()
    ans = count_without_duplicate_adjacent(big)
    print('  n = 10^18-1（18 位全 9）: 数位DP =', ans,
          '  耗时 %.2f ms' % ((time.time() - t) * 1000))

    print()
    print('=' * 70)
    print('二、各位数字之和等于 target')
    print('=' * 70)
    for n in [99, 1000, 9999]:
        for tgt in [9, 18]:
            a = count_with_digit_sum(n, tgt)
            b = count_with_digit_sum_memo(n, tgt)
            c = brute_force_digit_sum(n, tgt)
            assert a == b == c, (n, tgt, a, b, c)
            print('  n = %5d  target = %2d   数位DP = %4d   记忆化 = %4d   暴力 = %4d  [OK]'
                  % (n, tgt, a, b, c))

    print()
    print('=' * 70)
    print('三、含数字 d 的个数：直接版 vs 容斥版 vs 暴力')
    print('=' * 70)
    for d in [0, 1, 7]:
        for n in [100, 500, 2000]:
            a = count_containing_digit(n, d)
            b = count_containing_digit_by_complement(n, d)
            c = brute_force_containing_digit(n, d)
            assert a == b == c, (d, n, a, b, c)
            print('  d = %d  n = %5d   直接 = %4d   容斥 = %4d   暴力 = %4d  [OK]'
                  % (d, n, a, b, c))

    print()
    print('=' * 70)
    print('四、规模对比：数位 DP 处理 10^18 只受位数限制')
    print('=' * 70)
    for k in [6, 12, 18]:
        n = 10 ** k - 1
        t = time.time()
        a = count_without_duplicate_adjacent(n)
        t1 = time.time() - t
        t = time.time()
        b = count_without_duplicate_adjacent_memo(n)
        t2 = time.time() - t
        assert a == b
        print('  位数 %2d   自底向上 %6.2f ms   记忆化 %6.2f ms   结果 %d'
              % (k, t1 * 1000, t2 * 1000, a))

    print()
    print('全部演示通过。')
