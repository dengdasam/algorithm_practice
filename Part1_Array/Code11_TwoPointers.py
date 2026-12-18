"""双指针（Two Pointers）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
双指针是什么
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

用两个下标（指针）在序列上按某种**单调规则**移动，把 O(n²) 的「枚举两个位置」
压到 O(n) 或 O(n log n)。关键在于：**指针只往一个方向走**，每个元素被访问常数次。

来源仓库的 Part1_Array 里有滑动窗口（Code8_SlidingWindowMaxArray）和
子数组划分（Code8_SubArrayNumber），但都是「固定套路题」。这里系统给出五种
最常用的双指针模型（前三种尤其高频）：

    1. 有序数组的两数之和      左右指针从两端往中间
    2. 有序数组的平方排序        左右指针从两端往中间（按绝对值最大）
    3. 三数之和                  固定一个 + 剩下两数用左右指针
    4. 移除元素（原地）          快慢指针
    5. 判断回文 / 反转验证       左右指针
    6. 合并两个有序数组          双指针归并（从后往前可原地）

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
核心不变量：为什么左右指针能不漏
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

两数之和（升序）：
    左 l 在最左、右 r 在最右。若 a[l] + a[r] < target，说明「a[l] 配上最大
    a[r] 都还不够」，于是 a[l] 与任何 a[k] (k < r) 的和都 < target——a[l] 没有
    配对了，l 右移。反之 a[l]+a[r] > target 则 a[r] 与任何 a[k] 都太大，r 左移。
    每一步都**砍掉一整个指针**，所以 O(n) 且不漏解。

三数之和：
    排序后外层固定 i，内层对 [i+1, n-1] 用两数之和。要**去重**：i 跳重复、
    内层找到一组后 l/r 也跳过重复。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
对拍策略
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

全部与 O(n²) / O(n³) 暴力对拍：排序后暴力枚举所有组合，或对每个下标扫一遍。
两数之和返回**所有**满足的对；三数之和按元素值去重返回所有不重复三元组。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
两条实测结论
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **双指针的前提是「有序」**（或指针移动方向能维护单调性）。没排序就
   直接左右夹逼，会漏解——所以两数之和/三数之和的入口先排序。
2. **两数之和 / 三数之和返回「所有解」时，重复值必须单独处理**：找到一对后
   只让 l、r 各挪一格会漏掉「同一个值配多个相等的另一方」（如 `[1,1,1]` 找 2
   只有 1 对，但 `[1,2,2]` 找 3 该有 2 对）。正确做法是定位这批重复值的
   完整下标区间再交叉配对，然后跳过整批。
"""

import random


# ══════════════════════════════════════════════════════════════
# 一、两数之和（返回所有下标对）
# ══════════════════════════════════════════════════════════════

def two_sum_pairs(nums, target):
    """升序数组里「所有」满足 a[i]+a[j]==target 的 (i, j)，i<j（a 已排序）。

    双指针 l/r 从两端往中间收敛；命中后用**值定位法**的改进：把 a[l] 与所有
    等于 a[r] 的位置都配成对（或 a[l]==a[r] 时就是这堆相等的值两两配对），
    然后整体跳过这批重复值。这样不会漏「同一个 l 配多个相等的 r」。

    返回排序后的 (i, j) 下标元组列表。
    """
    a = sorted(nums)
    n = len(a)
    l, r = 0, n - 1
    out = []
    while l < r:
        s = a[l] + a[r]
        if s == target:
            lv, rv = a[l], a[r]
            # 定位这批重复值在 a 中的完整下标区间
            l_end = l
            while l_end + 1 < n and a[l_end + 1] == lv:
                l_end += 1
            r_start = r
            while r_start - 1 >= 0 and a[r_start - 1] == rv:
                r_start -= 1
            if lv == rv:      # 区间 [l, r] 全是同一个值：两两组合
                for i in range(l, r + 1):
                    for j in range(i + 1, r + 1):
                        out.append((i, j))
            else:             # lv < rv：cl 个 lv 与 cr 个 rv 交叉配对
                for i in range(l, l_end + 1):
                    for j in range(r_start, r + 1):
                        out.append((i, j))
            l = l_end + 1
            r = r_start - 1
        elif s < target:
            l += 1
        else:
            r -= 1
    out.sort()
    return out


def two_sum_bruteforce(nums, target):
    """暴力：对所有 i<j 枚举，排序后保证与双指针相同的返回格式。"""
    a = sorted(nums)
    return [(i, j) for i in range(len(a)) for j in range(i + 1, len(a))
            if a[i] + a[j] == target]


def two_sum_any(nums, target):
    """只要一组解（原数组下标）。哈希表 O(n)。"""
    seen = {}
    for i, x in enumerate(nums):
        if target - x in seen:
            return (seen[target - x], i)
        seen.setdefault(x, i)
    return None


# ══════════════════════════════════════════════════════════════
# 二、有序数组的平方排序（从两端按绝对值收敛）
# ══════════════════════════════════════════════════════════════

def sorted_squares(nums):
    """升序数组（含负数）的每个元素平方后，返回升序新数组。O(n) 双指针。"""
    n = len(nums)
    out = [0] * n
    l, r = 0, n - 1
    idx = n - 1
    while l <= r:
        if abs(nums[l]) >= abs(nums[r]):
            out[idx] = nums[l] * nums[l]
            l += 1
        else:
            out[idx] = nums[r] * nums[r]
            r -= 1
        idx -= 1
    return out


# ══════════════════════════════════════════════════════════════
# 三、三数之和（去重）
# ══════════════════════════════════════════════════════════════

def three_sum(nums, target=0):
    """返回所有不重复的三元组 (a<=b<=c)，使 a+b+c == target。

    排序 + 外层固定 i + 内层左右指针。去重靠「跳过重复值」。
    """
    a = sorted(nums)
    n = len(a)
    out = []
    for i in range(n - 2):
        if i > 0 and a[i] == a[i - 1]:
            continue
        if a[i] + a[i + 1] + a[i + 2] > target:     # 已不可能有解（剪枝）
            break
        if a[i] + a[n - 1] + a[n - 2] < target:
            continue
        l, r = i + 1, n - 1
        while l < r:
            s = a[i] + a[l] + a[r]
            if s == target:
                out.append((a[i], a[l], a[r]))
                # 内层去重：跳过重复的 l / r
                while l < r and a[l] == a[l + 1]:
                    l += 1
                while l < r and a[r] == a[r - 1]:
                    r -= 1
                l += 1
                r -= 1
            elif s < target:
                l += 1
            else:
                r -= 1
    return out


def three_sum_bruteforce(nums, target=0):
    """暴力：三重循环排序去重。"""
    a = sorted(nums)
    n = len(a)
    res = set()
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                if a[i] + a[j] + a[k] == target:
                    res.add((a[i], a[j], a[k]))
    return sorted(res)


# ══════════════════════════════════════════════════════════════
# 四、移除元素（快慢指针，原地）
# ══════════════════════════════════════════════════════════════

def remove_element(nums, val):
    """原地删除所有等于 val 的元素，返回新长度（前 k 个为保留部分）。"""
    slow = 0
    for fast in range(len(nums)):
        if nums[fast] != val:
            nums[slow] = nums[fast]
            slow += 1
    return slow


def remove_element_bruteforce(nums, val):
    """暴力：过滤出新列表。"""
    return [x for x in nums if x != val]


# ══════════════════════════════════════════════════════════════
# 五、回文判定（左右指针）
# ══════════════════════════════════════════════════════════════

def is_palindrome(s):
    """忽略非字母数字、忽略大小写的回文判定。"""
    i, j = 0, len(s) - 1
    while i < j:
        while i < j and not s[i].isalnum():
            i += 1
        while i < j and not s[j].isalnum():
            j -= 1
        if s[i].lower() != s[j].lower():
            return False
        i += 1
        j -= 1
    return True


def is_palindrome_bruteforce(s):
    t = [c.lower() for c in s if c.isalnum()]
    return t == t[::-1]


# ══════════════════════════════════════════════════════════════
# 六、合并两个有序数组（原地，从后往前）
# ══════════════════════════════════════════════════════════════

def merge_sorted(a, m, b, n):
    """把有序数组 b（长 n）合并进有序数组 a（有效长度 m，总容量 m+n）。

    原地合并、从后往前写，避免覆盖 a 里还没比较的元素。返回 a。
    """
    i, j, k = m - 1, n - 1, m + n - 1
    while j >= 0:
        if i >= 0 and a[i] > b[j]:
            a[k] = a[i]
            i -= 1
        else:
            a[k] = b[j]
            j -= 1
        k -= 1
    return a


# ══════════════════════════════════════════════════════════════
# 演示与对拍
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    random.seed(2026)

    print('=' * 70)
    print('一、两数之和：双指针 vs 暴力')
    print('=' * 70)
    for _ in range(100):
        n = random.randint(1, 15)
        nums = [random.randint(-10, 10) for _ in range(n)]
        target = random.randint(-10, 10)
        assert two_sum_pairs(nums, target) == two_sum_bruteforce(nums, target)
    print('  100 组随机数组：双指针 == 暴力  [OK]')
    print('  two_sum_any([2,7,11,15], 9) = %s  [OK]'
          % (two_sum_any([2, 7, 11, 15], 9),))
    assert two_sum_any([2, 7, 11, 15], 9) == (0, 1)

    print()
    print('=' * 70)
    print('二、有序数组平方排序 vs sorted(x*x)')
    print('=' * 70)
    for _ in range(100):
        n = random.randint(1, 15)
        nums = sorted(random.randint(-10, 10) for _ in range(n))
        assert sorted_squares(nums) == sorted(x * x for x in nums)
    print('  [-4,-1,0,3,10] -> %s  [OK]' % (sorted_squares([-4, -1, 0, 3, 10]),))
    assert sorted_squares([-4, -1, 0, 3, 10]) == [0, 1, 9, 16, 100]

    print()
    print('=' * 70)
    print('三、三数之和：双指针 vs 三重暴力')
    print('=' * 70)
    for _ in range(80):
        n = random.randint(1, 10)
        nums = [random.randint(-8, 8) for _ in range(n)]
        target = random.randint(-6, 6)
        a = three_sum(nums, target)
        b = three_sum_bruteforce(nums, target)
        assert a == b, (nums, target, a, b)
    print('  80 组随机数组：三数之和 == 三重暴力  [OK]')
    assert three_sum([-1, 0, 1, 2, -1, -4]) == [(-1, -1, 2), (-1, 0, 1)]
    print('  three_sum([-1,0,1,2,-1,-4]) = %s  [OK]' % (three_sum([-1, 0, 1, 2, -1, -4]),))

    print()
    print('=' * 70)
    print('四、移除元素 / 回文 / 合并有序数组')
    print('=' * 70)
    for _ in range(60):
        n = random.randint(0, 12)
        raw = [random.randint(0, 4) for _ in range(n)]
        val = random.randint(0, 4)
        work = raw[:]
        k = remove_element(work, val)
        assert work[:k] == [x for x in raw if x != val]

    for s in ['A man, a plan, a canal: Panama', 'race a car', '', 'ab', '0P',
              'No lemon, no melon']:
        assert is_palindrome(s) == is_palindrome_bruteforce(s), s
    print('  移除元素、回文判定、核对 [OK]')

    for _ in range(60):
        m, n = random.randint(0, 6), random.randint(0, 6)
        a0 = sorted(random.randint(0, 20) for _ in range(m))
        b = sorted(random.randint(0, 20) for _ in range(n))
        a = a0 + [0] * n
        merge_sorted(a, m, b, n)
        assert a == sorted(a0 + b)
    print('  60 组：合并两个有序数组（原地从后往前）== sorted(a0+b)  [OK]')

    print()
    print('=' * 70)
    print('五、规模实测：双指针 vs 暴力（两数之和）')
    print('=' * 70)
    import time

    for n in [2000, 5000, 10000]:
        a = [random.randint(-10 ** 9, 10 ** 9) for _ in range(n)]
        t = time.time()
        two_sum_pairs(a, 0)
        t1 = time.time() - t
        t = time.time()
        # 只对前 800 个元素做暴力（O(n²) 太慢）
        sub = a[:800]
        two_sum_bruteforce(sub, 0)
        t2 = time.time() - t
        print('  n=%5d  双指针 %.2f ms   暴力(仅前 800 个) %.2f ms'
              % (n, t1 * 1000, t2 * 1000))

    print()
    print('全部演示通过。')
