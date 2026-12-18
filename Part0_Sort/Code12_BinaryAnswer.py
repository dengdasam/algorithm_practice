"""二分答案与快速选择（Binary Search on Answer & Quickselect）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
两种「二分」不要混
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. 有序数组上二分查找元素（Part1_Array/Code4_BinarySearch.py 已有）
2. **二分答案**：答案是一个整数范围，我们不知道具体值，但能写一个
   `check(x)` 判断「x 是否可行」，并且可行性随 x 单调（x 越大越难/越易）。
   于是可以在值域上二分：O(log(值域) × check)。

本文件给的是第 2 种，以及**快速选择**（Quickselect，求第 k 小，平均 O(n)）。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
二分答案的模板（最常考的两类）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

「最大化最小值」（最大值最小化/最小值最大化）

    lo, hi = 答案下界, 答案上界
    while lo < hi:
        mid = (lo + hi + 1) // 2        # 向上取整，保证收敛
        if check(mid): lo = mid         # mid 可行 → 尝试更大
        else:         hi = mid - 1
    return lo

「最小化最大值」

    lo, hi = 答案下界, 答案上界
    while lo < hi:
        mid = (lo + hi) // 2            # 向下取整
        if check(mid): hi = mid         # mid 可行 → 尝试更小
        else:         lo = mid + 1
    return lo

两个模板只差 **mid 取整方向** 和 **可行时移动哪一边**——写反就会死循环或答案错一。

经典题目：
- 分割数组的最大值：把数组分成 k 段，使「各段和的最大值」最小
- 花园/修车/吃香蕉：答案单调，check 是贪心计数
- 运货过河 / 跳石头：同一模板

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
快速选择（Quickselect）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

目标：无序数组求第 k 小（不排序），平均 O(n)（最坏 O(n²)）。

    随机选 pivot，按 pivot 三路划分（< / = / >）
    若 k 落在 = 段，返回 pivot
    若 k 在 < 段，递归左边；否则递归右边

三路划分（Dutch flag）把与 pivot 相等的都跳过，重复元素多时也不会退化。
来源仓库的 BFPRT（Part0_Sort/Code2_BFPRT.py）保证最坏 O(n)，但常数大；
这里给「随机 pivot + 三路划分」的平均 O(n) 版本，与 `sorted(a)[k-1]` 对拍。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
两条实测结论
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **二分答案的 `mid` 方向是唯一的坑**：求「最大化的最小值」用
   `mid=(lo+hi+1)//2` 且可行时 `lo=mid`；写成 `(lo+hi)//2` 时
   `lo=mid` 会在 `lo+1==hi` 时死循环（mid 永远等于 lo）。
2. **快速选择在 Python 里实测比 `sorted` 慢**（n=10^5：48.6ms vs 19.6ms，
   慢约 2.5 倍）。原因：`sorted` 是 C 实现的 Timsort，常数极小；纯 Python
   版本的 quickselect 每次循环都有解释器开销。算法理论上「平均 O(n) 优于
   O(n log n)」，但工程上先排序往往更快——除非你写 C/Go/Rust，或 k 很小
   且只需要部分顺序。三路划分让大量重复值也不退化（这是正确性上的必要）。
"""

import random


# ══════════════════════════════════════════════════════════════
# 一、二分答案：把数组分成 k 段，使最大段和最小
# ══════════════════════════════════════════════════════════════

def split_array_min_max(nums, k):
    """把非负数组 nums 分成 k 个连续非空段，最小化「各段和的最大值」。

    check(limit)：能否用「每段和 ≤ limit」的划分，最少需要几段？
                  贪心从左到右累加，超出就开新段。
    二分值域 [max(nums), sum(nums)]。
    """
    n = len(nums)
    if k > n or k < 1:
        raise ValueError('k 非法')
    lo, hi = max(nums), sum(nums)

    def feasible(limit):
        seg, cur = 1, 0
        for x in nums:
            if cur + x > limit:
                seg += 1
                cur = x
            else:
                cur += x
        return seg <= k

    while lo < hi:
        mid = (lo + hi) // 2
        if feasible(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def split_array_min_max_bruteforce(nums, k):
    """暴力：枚举所有 C(n-1, k-1) 个切点组合。n ≤ 10。"""
    from itertools import combinations
    n = len(nums)
    best = None
    for cuts in combinations(range(1, n), k - 1):
        pts = (0,) + cuts + (n,)
        mx = max(sum(nums[pts[i]:pts[i + 1]]) for i in range(k))
        if best is None or mx < best:
            best = mx
    return best


# ══════════════════════════════════════════════════════════════
# 二、二分答案：最大化最小值（相邻间距 / 选数）
# ══════════════════════════════════════════════════════════════

def max_min_distance(points, m):
    """在有序坐标 points 里选 m 个点，使「相邻两点最小距离」尽量大。

    check(mid)：能否选出 m 个点，使相邻距离 ≥ mid（贪心取第一个、之后
    遇到「距离够」就取）。二分值域 [0, points[-1]-points[0]]。
    """
    points = sorted(points)
    n = len(points)
    if m > n:
        raise ValueError('m 超过点数')
    lo, hi = 0, points[-1] - points[0]

    def feasible(mid):
        cnt, last = 1, points[0]
        for i in range(1, n):
            if points[i] - last >= mid:
                cnt += 1
                last = points[i]
        return cnt >= m

    while lo < hi:
        mid = (lo + hi + 1) // 2        # 向上取整
        if feasible(mid):
            lo = mid
        else:
            hi = mid - 1
    return lo


def max_min_distance_bruteforce(points, m):
    """暴力：枚举所有 C(n, m) 个选法求最小间距的最大值。"""
    from itertools import combinations
    points = sorted(points)
    best = 0
    for comb in combinations(points, m):
        d = min(comb[i + 1] - comb[i] for i in range(m - 1))
        if d > best:
            best = d
    return best


# ══════════════════════════════════════════════════════════════
# 三、快速选择（第 k 小）
# ══════════════════════════════════════════════════════════════

def quickselect(arr, k):
    """返回第 k 小的元素（k 从 1 开始）。平均 O(n)，原地三路划分。"""
    if k < 1 or k > len(arr):
        raise ValueError('k 越界')
    a = arr[:]
    lo, hi = 0, len(a) - 1
    k -= 1                                        # 转成 0-based 下标
    rng = random.Random(2026)
    while lo < hi:
        pivot = a[lo + rng.randrange(hi - lo + 1)]
        # 三路划分：a[lo..lt-1] < pivot；a[lt..gt] == pivot；a[gt+1..hi] > pivot
        lt, i, gt = lo, lo, hi
        while i <= gt:
            if a[i] < pivot:
                a[lt], a[i] = a[i], a[lt]
                lt += 1
                i += 1
            elif a[i] > pivot:
                a[i], a[gt] = a[gt], a[i]
                gt -= 1
            else:
                i += 1
        if k < lt:
            hi = lt - 1
        elif k > gt:
            lo = gt + 1
        else:
            return a[k]
    return a[lo]


def quickselect_bruteforce(arr, k):
    """暴力：直接排序取 k-1。"""
    return sorted(arr)[k - 1]


def kth_smallest_k_smallest(arr, k):
    """前 k 小（升序）。用 quickselect 找第 k 小，再过滤并排序输出。"""
    if k < 1 or k > len(arr):
        raise ValueError('k 越界')
    pivot = quickselect(arr, k)
    small = [x for x in arr if x < pivot]
    equal = [x for x in arr if x == pivot]
    return sorted(small) + equal[:k - len(small)]


# ══════════════════════════════════════════════════════════════
# 演示与对拍
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    random.seed(2026)

    print('=' * 70)
    print('一、分割数组最大和最小：二分答案 vs 枚举切点')
    print('=' * 70)
    for _ in range(60):
        n = random.randint(2, 10)
        nums = [random.randint(1, 9) for _ in range(n)]
        k = random.randint(1, n)
        a = split_array_min_max(nums, k)
        b = split_array_min_max_bruteforce(nums, k)
        assert a == b, (nums, k, a, b)
    assert split_array_min_max([7, 2, 5, 10, 8], 2) == 18      # [7,2,5] [10,8]
    print('  [7,2,5,10,8] k=2 -> %d（应为 18）  [OK]'
          % split_array_min_max([7, 2, 5, 10, 8], 2))
    print('  60 组随机数组：二分答案 == 枚举切点暴力  [OK]')

    print()
    print('=' * 70)
    print('二、最大化最小距离：二分答案 vs 组合暴力')
    print('=' * 70)
    for _ in range(60):
        n = random.randint(2, 9)
        pts = sorted(random.sample(range(0, 30), n))
        m = random.randint(2, n)
        a = max_min_distance(pts, m)
        b = max_min_distance_bruteforce(pts, m)
        assert a == b, (pts, m, a, b)
    pts = [1, 2, 3, 4, 7]
    assert max_min_distance(pts, 3) == 3
    print('  pts=%s m=3 -> %d（应为 3）  [OK]' % (pts, max_min_distance(pts, 3)))
    print('  60 组随机点集：二分答案 == 组合暴力  [OK]')

    print()
    print('=' * 70)
    print('三、快速选择：第 k 小 vs sorted')
    print('=' * 70)
    for _ in range(100):
        n = random.randint(1, 30)
        arr = [random.randint(-20, 20) for _ in range(n)]
        k = random.randint(1, n)
        assert quickselect(arr, k) == quickselect_bruteforce(arr, k)
    # 大量重复值也要对（三路划分的意义）
    for _ in range(50):
        n = random.randint(1, 20)
        arr = [random.randint(0, 2) for _ in range(n)]
        k = random.randint(1, n)
        assert quickselect(arr, k) == quickselect_bruteforce(arr, k)
    print('  100 组随机数组 + 50 组大量重复值：quickselect == sorted[k-1]  [OK]')
    assert kth_smallest_k_smallest([3, 1, 4, 1, 5, 9, 2, 6], 4) == [1, 1, 2, 3]
    print('  前 4 小 [3,1,4,1,5,9,2,6] -> %s  [OK]'
          % kth_smallest_k_smallest([3, 1, 4, 1, 5, 9, 2, 6], 4))

    print()
    print('=' * 70)
    print('四、规模实测：快速选择 vs 排序')
    print('=' * 70)
    import time
    for n in [10000, 50000, 100000]:
        arr = [random.randint(0, 10 ** 9) for _ in range(n)]
        t = time.time()
        quickselect(arr, n // 2)
        t1 = time.time() - t
        t = time.time()
        sorted(arr)[n // 2 - 1]
        t2 = time.time() - t
        print('  n=%6d  quickselect %.2f ms   排序 %.2f ms   快 %.1f 倍'
              % (n, t1 * 1000, t2 * 1000, t2 / t1 if t1 else 0))

    print()
    print('全部演示通过。')
