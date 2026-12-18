"""前缀和与差分（Prefix Sum & Difference Array）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
一句话
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

前缀和与差分互为**逆运算**：

    差分数组 d：d[i] = a[i] - a[i-1]     （a[i] = d 的前缀和）
    前缀和数组 s：s[i] = a[0] + ... + a[i]（a[i] = s[i] - s[i-1]）

前缀和把「区间求和」从 O(n) 变成 O(1)（预处理 O(n) 一次）；
差分把「区间加 c」从 O(n) 变成 O(1)（最后前缀和一次还原整组 a）。

于是：
    离线区间求和   → 前缀和
    离线区间修改   → 差分
    混合操作（既改又查）→ 树状数组 / 线段树（见 Part3_Tree）

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
一维前缀和
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    prefix[0] = 0
    prefix[i+1] = prefix[i] + a[i]
    区间 [l, r] 的和 = prefix[r+1] - prefix[l]

最常错的是**下标偏移**：`prefix` 长度是 n+1，取 [l, r] 要减 `prefix[l]`，
很多人写成 `prefix[r] - prefix[l-1]` 或忘了 1 的错位。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
一维差分
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

对区间 [l, r] 全部加 c：
    diff[l]   += c
    diff[r+1] -= c      （若 r+1 < n）

最后 `a[i] = a[i-1] + diff[i]` 还原。**注意**：`r+1 == n` 时不要越界写。
差分的另一用法是「还原原数组」：对原始 a 求差分后依次累加，得到 a 本身。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
二维前缀和（子矩阵之和）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    s[i+1][j+1] = a[i][j] + s[i][j+1] + s[i+1][j] - s[i][j]
    左上角 (r1,c1) 右下角 (r2,c2) 的子矩阵和 =
        s[r2+1][c2+1] - s[r1][c2+1] - s[r2+1][c1] + s[r1][c1]

容斥原理：加右下大块，减两块，补回交叠。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
二维差分（子矩阵加）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

对 [r1..r2] × [c1..c2] 全部加 c，在二维差分上做 4 个角：
    d[r1][c1]     += c
    d[r1][c2+1]   -= c
    d[r2+1][c1]   -= c
    d[r2+1][c2+1] += c
再对 d 做二维前缀和还原。**最后一行/列越界**时直接不写。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
三条实测结论
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **前缀和只适合「静态数组」**。只要数组会被修改，每次修改后要
   重建前缀和，反而退化为 O(n)；这时必须上树状数组（Part3_Tree）。
2. **差分 = 区间加的逆运算**，所以「前缀和 ↔ 差分」互为逆变换：
   对差分求前缀和要能得到原数组，反过来也成立（演示里直接 assert 互逆）。
3. **二维前缀和的容斥符号最容易写错**：`+ - - +` 四个角，与一维
   `+ -` 两个角同构。写完后拿暴力逐格求和来对拍，一测就出来。
"""

import random


# ══════════════════════════════════════════════════════════════
# 一、一维前缀和
# ══════════════════════════════════════════════════════════════

def build_prefix(a):
    """前缀和数组，长度 n+1，prefix[i] = a[0..i-1] 之和。"""
    p = [0] * (len(a) + 1)
    for i, x in enumerate(a):
        p[i + 1] = p[i] + x
    return p


def range_sum(prefix, l, r):
    """闭区间 [l, r] 的和（l <= r）。越界抛 IndexError。"""
    if l > r:
        return 0
    return prefix[r + 1] - prefix[l]


def prefix_bruteforce(a, l, r):
    """暴力：直接逐项求和。"""
    return sum(a[l:r + 1])


# ══════════════════════════════════════════════════════════════
# 二、一维差分
# ══════════════════════════════════════════════════════════════

def build_diff(a):
    """差分数组 d：d[0]=a[0], d[i]=a[i]-a[i-1]。"""
    n = len(a)
    d = [0] * n
    for i in range(n):
        d[i] = a[i] if i == 0 else a[i] - a[i - 1]
    return d


def diff_range_add(d, l, r, c):
    """对区间 [l, r] 全体 +c（在差分数组上做 O(1) 的改动）。"""
    d[l] += c
    if r + 1 < len(d):
        d[r + 1] -= c


def restore_from_diff(d):
    """差分数组 → 原数组（一维前缀和）。"""
    a = [0] * len(d)
    run = 0
    for i, x in enumerate(d):
        run += x
        a[i] = run
    return a


def range_add_apply(a, l, r, c):
    """演示用：直接对 a 的 [l, r] 逐项 +c（暴力写法）。"""
    b = a[:]
    for i in range(l, r + 1):
        b[i] += c
    return b


# ══════════════════════════════════════════════════════════════
# 三、二维前缀和
# ══════════════════════════════════════════════════════════════

def build_prefix2d(a):
    """二维前缀和，返回 (n+1) x (m+1)。"""
    n = len(a)
    m = len(a[0]) if n else 0
    s = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n):
        row_acc = 0
        for j in range(m):
            row_acc += a[i][j]
            s[i + 1][j + 1] = s[i][j + 1] + row_acc
    return s


def rect_sum(s, r1, c1, r2, c2):
    """闭矩形 [r1..r2] x [c1..c2] 的和。"""
    return (s[r2 + 1][c2 + 1] - s[r1][c2 + 1]
            - s[r2 + 1][c1] + s[r1][c1])


def rect_sum_bruteforce(a, r1, c1, r2, c2):
    total = 0
    for i in range(r1, r2 + 1):
        for j in range(c1, c2 + 1):
            total += a[i][j]
    return total


# ══════════════════════════════════════════════════════════════
# 四、二维差分
# ══════════════════════════════════════════════════════════════

def build_diff2d(a):
    """二维差分：d[i][j] = a[i][j] - a[i-1][j] - a[i][j-1] + a[i-1][j-1]。"""
    n = len(a)
    m = len(a[0]) if n else 0
    d = [[0] * m for _ in range(n)]
    for i in range(n):
        for j in range(m):
            d[i][j] = (a[i][j]
                       - (a[i - 1][j] if i > 0 else 0)
                       - (a[i][j - 1] if j > 0 else 0)
                       + (a[i - 1][j - 1] if i > 0 and j > 0 else 0))
    return d


def diff2d_rect_add(d, r1, c1, r2, c2, c):
    """对矩形 [r1..r2] x [c1..c2] 全部 +c（四个角 O(1)）。"""
    n = len(d)
    m = len(d[0])
    d[r1][c1] += c
    if c2 + 1 < m:
        d[r1][c2 + 1] -= c
    if r2 + 1 < n:
        d[r2 + 1][c1] -= c
    if r2 + 1 < n and c2 + 1 < m:
        d[r2 + 1][c2 + 1] += c


def restore_from_diff2d(d):
    """二维差分 → 原矩阵（二维前缀和）。"""
    n = len(d)
    m = len(d[0])
    a = [[0] * m for _ in range(n)]
    for i in range(n):
        for j in range(m):
            a[i][j] = (d[i][j]
                       + (a[i - 1][j] if i > 0 else 0)
                       + (a[i][j - 1] if j > 0 else 0)
                       - (a[i - 1][j - 1] if i > 0 and j > 0 else 0))
    return a


# ══════════════════════════════════════════════════════════════
# 演示与对拍
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    random.seed(2026)

    print('=' * 70)
    print('一、一维前缀和：区间求和 vs 暴力')
    print('=' * 70)
    for _ in range(50):
        n = random.randint(1, 12)
        a = [random.randint(-20, 20) for _ in range(n)]
        p = build_prefix(a)
        for l in range(n):
            for r in range(l, n):
                assert range_sum(p, l, r) == prefix_bruteforce(a, l, r), (a, l, r)
    a = [3, 1, 4, 1, 5, 9, 2, 6]
    p = build_prefix(a)
    print('  a = %s' % a)
    print('  sum(a[2..5]) = %d（暴力 %d） [OK]'
          % (range_sum(p, 2, 5), prefix_bruteforce(a, 2, 5)))
    print('  50 组随机数组所有区间：前缀和 == 暴力  [OK]')

    print()
    print('=' * 70)
    print('二、一维差分：区间加 vs 暴力 + 互逆性')
    print('=' * 70)
    # 差分 / 前缀和互逆
    for _ in range(50):
        n = random.randint(1, 10)
        a = [random.randint(-20, 20) for _ in range(n)]
        assert restore_from_diff(build_diff(a)) == a
        assert build_diff(restore_from_diff(build_diff(a))) == build_diff(a)

    # 区间加：多次区间操作后用差分还原，与暴力逐次加一致
    for _ in range(50):
        n = random.randint(2, 12)
        a = [random.randint(-10, 10) for _ in range(n)]
        brute = a[:]
        d = build_diff(a)
        for _ in range(random.randint(1, 8)):
            l = random.randrange(n)
            r = random.randint(l, n - 1)
            c = random.randint(-5, 5)
            diff_range_add(d, l, r, c)
            brute = range_add_apply(brute, l, r, c)
        assert restore_from_diff(d) == brute, (a, d)
    print('  50 组：对差分多次区间加后还原 == 逐次暴力成  [OK]')
    print('  50 组：diff → prefix 互逆  [OK]')

    print()
    print('=' * 70)
    print('三、二维前缀和：子矩阵求和 vs 暴力')
    print('=' * 70)
    for _ in range(40):
        n = random.randint(1, 6)
        m = random.randint(1, 6)
        mat = [[random.randint(-10, 10) for _ in range(m)] for _ in range(n)]
        s = build_prefix2d(mat)
        for r1 in range(n):
            for r2 in range(r1, n):
                for c1 in range(m):
                    for c2 in range(c1, m):
                        assert rect_sum(s, r1, c1, r2, c2) == \
                            rect_sum_bruteforce(mat, r1, c1, r2, c2)
    mat = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    s = build_prefix2d(mat)
    print('  mat = %s' % mat)
    print('  rect_sum(1,1,2,2) = %d（应为 5+6+8+9=28）' % rect_sum(s, 1, 1, 2, 2))
    assert rect_sum(s, 1, 1, 2, 2) == 28
    print('  40 组随机矩阵所有子矩形：前缀和 == 暴力  [OK]')

    print()
    print('=' * 70)
    print('四、二维差分：子矩阵加 vs 暴力')
    print('=' * 70)
    for _ in range(40):
        n = random.randint(2, 6)
        m = random.randint(2, 6)
        mat = [[random.randint(-5, 5) for _ in range(m)] for _ in range(n)]
        brute = [row[:] for row in mat]
        d = build_diff2d(mat)
        ops = []
        for _ in range(random.randint(1, 6)):
            r1 = random.randrange(n)
            r2 = random.randint(r1, n - 1)
            c1 = random.randrange(m)
            c2 = random.randint(c1, m - 1)
            c = random.randint(-5, 5)
            ops.append((r1, c1, r2, c2, c))
            diff2d_rect_add(d, r1, c1, r2, c2, c)
            for i in range(r1, r2 + 1):
                for j in range(c1, c2 + 1):
                    brute[i][j] += c
        assert restore_from_diff2d(d) == brute, (mat, ops)
        # 互逆：对原矩阵的差分还原必须回到原矩阵
        assert restore_from_diff2d(build_diff2d(mat)) == mat
    print('  40 组随机矩阵多次矩形加：差分还原 == 暴力  [OK]')

    print()
    print('全部演示通过。')
