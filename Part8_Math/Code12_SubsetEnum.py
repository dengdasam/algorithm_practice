"""子集枚举：二进制枚举、Gosper 位技巧、枚举子集的子集

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

位运算在算法里最重要的应用之一就是「用整数表示集合」。
n 个元素的集合，用 n 位二进制数 mask 表示：
    第 i 位为 1  ⇔  第 i 个元素在这个子集里

于是「枚举所有子集」就变成「枚举 0 .. 2^n - 1 的所有整数」。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
一、枚举全部子集                      O(n * 2^n)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    for mask in range(1 << n):        # 0 .. 2^n - 1
        ...

每个 mask 对应一个子集，第 i 位为 1 表示取第 i 个元素。

优化（重要）：不要用 `if mask >> i & 1` 逐位判断，那样每个子集要
做 n 次移位。更好的写法是「一次取一个 1」：

    m = mask
    while m:
        b = m & -m          # 最低位的 1
        i = b.bit_length()-1
        ...
        m -= b

代价从「n 次移位」降到「popcount 次」，在稀疏子集上快得多。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
二、按 popcount 枚举（固定大小的子集）  C(n,k) 个
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

要找「恰好含 k 个元素的所有子集」，暴力的写法是枚举 2^n 个再筛 popcount，
复杂度 O(2^n)。用 **Gosper's Hack** 可以只枚举出合法的那些，复杂度
     O(C(n,k) * k)  —— 与结果数量成正比，不浪费。

Gosper 的步骤（求「下一个 popcount 相同、且数值更大」的数）：

    c = x & -x                  # 最低位的 1
    r = x + c                   # 把最低位那个 1 加到它左边（相当于把
                                #   一串连续的 1 变成 1 个更高位的 1）
    x = r | (((x ^ r) >> 2) // c)

为什么对？设 x 的二进制形如  ...0 1(1...1) 0(0...0)
                                              ↑t个1  ↑s个0
    c = 2^s
    r = ...1 0(0...0) 0(0...0)     ← 那个 1 进位到左边，t 个 1 全变 0
    x ^ r 得到中间的「t+s+1 位」全 1 的片段
    (x^r)>>2 // c  把那段 1 右移 2 位再除以 2^s，得到 t-1 个 1 贴在最低位
    最后 r | 它，就把那 t-1 个 1 挪到最低处 —— 这正是「同样多的 1，下一个更大的数」。

初值：x = (1 << k) - 1（最低 k 位全 1，最小的那个）。
终止条件：若 r 超过 n 位，说明已经越过（用 x < (1 << n) 判断，但要小心溢出）。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
三、枚举一个 mask 的所有子集（子集的子集）  O(3^n) 总量
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    sub = mask
    while True:
        # 处理 sub
        if sub == 0: break
        sub = (sub - 1) & mask

原理：sub-1 把最低位的 1 借位变成 0、后面的 0 变 1；
      再 & mask 就清掉所有不在 mask 里的位。
      这样 sub 单调递减，并穷尽 mask 的所有子集（含 0 和 mask 自身）。

复杂度：这个写法对单个 mask 是 O(2^popcount(mask))，
        对所有 mask 求和 = Σ C(n,k) * 2^k = 3^n。
        所以「枚举所有子集的子集」是 O(3^n)，这是很多状压 DP 的复杂度来源。

循环次数 = 2^popcount(mask)，注意含空集，一共 2^k 个（含 0）。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
四、常见配套操作
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    取集合大小        mask.bit_count()          （popcount）
    判断元素 i 是否在   mask >> i & 1  或  mask & (1 << i)
    加入元素 i        mask | (1 << i)
    删除元素 i        mask & ~(1 << i)   或  mask ^ (1 << i)（已知 i 在里面时）
    取补集（全集 U）   U ^ mask   或   U & ~mask
    两个集合的并/交    a | b / a & b
    枚举一个 mask 里的元素   while m: b = m & -m; ...
"""


# ══════════════════════════════════════════════════════════════
# 一、枚举全部子集
# ══════════════════════════════════════════════════════════════

def all_subsets(n):
    """枚举 {0..n-1} 的所有子集，返回 list of list

    n 稍大（>20）就该用生成器，否则内存爆掉。演示用 list 方便打印。
    """
    result = []
    for mask in range(1 << n):
        subset = []
        for i in range(n):
            if mask >> i & 1:
                subset.append(i)
        result.append(subset)
    return result


def all_subsets_generator(n):
    """生成器版，逐个产出 (mask, 元素列表)，不一次性占内存

    内层用「一次取一个 1」的方式提取元素，比逐位判断快：
    循环次数从 n 次降到 popcount 次。
    """
    for mask in range(1 << n):
        elems = []
        m = mask
        while m:
            b = m & -m                       # 最低位的 1
            elems.append(b.bit_length() - 1)
            m -= b
        yield mask, elems


def all_subsets_by_bitcheck(n):
    """朴素逐位判断版，作为对拍基准

    每个子集扫全部 n 位，O(n * 2^n)。这是最直白的写法，
    也是初学者最常写的版本。
    """
    result = []
    for mask in range(1 << n):
        subset = [i for i in range(n) if (mask >> i) & 1]
        result.append(subset)
    return result


def all_subsets_recursive(n):
    """递归版：对每个元素做「选 / 不选」的分支，天然生成 2^n 个叶子

    这个视角更接近「回溯」的思路，用来对照理解二进制枚举的等价性。

    注意顺序不同：二进制枚举按 mask 数值从小到大，等价于「以最低位为
    最快的变动位」；而这里先递归「不选」分支，所以最高位变动最慢、
    最后一个被选。两者**产生的集合完全相同，但顺序不同**，
    对拍时必须先排序再比较。
    """
    result = []

    def dfs(i, current):
        if i == n:
            result.append(list(current))
            return
        dfs(i + 1, current)                  # 不选 i
        current.append(i)
        dfs(i + 1, current)                  # 选 i
        current.pop()

    dfs(0, [])
    return result


# ══════════════════════════════════════════════════════════════
# 二、Gosper's Hack：按 popcount 枚举固定大小的子集
# ══════════════════════════════════════════════════════════════

def gosper_next(x):
    """返回「下一个 popcount 相同、且数值更大」的整数。x 必须 > 0。

    这是 Gosper's Hack 的单步函数。若 x 的所有 1 都挤在最高位，
    r 可能超出常规位宽，Python 大整数能处理（不会溢出），
    但调用方仍需自行判断是否越过 n 位边界。
    """
    if x <= 0:
        raise ValueError('gosper_next 要求 x > 0')
    c = x & -x                               # 最低位的 1
    r = x + c                                # 把连续的一串 1 进位
    return r | (((x ^ r) >> 2) // c)


def subsets_of_size(n, k):
    """枚举 {0..n-1} 中恰好大小为 k 的所有子集，用 Gosper's Hack

    只遍历 C(n,k) 个值，而不是 2^n 个。k=0 时返回 [0]（空集）。
    越界（k > n 或 k < 0）返回空列表。

    注意 k=0 必须特判：此时初值 x = (1<<0)-1 = 0，而 Gosper 要求 x > 0。
    但半空集恰好只有一个，直接返回就行。
    """
    if k < 0 or k > n:
        return []
    if k == 0:
        return [0]                           # 唯一的空集
    result = []
    limit = 1 << n
    x = (1 << k) - 1                         # 最小的 k 位全 1
    while x < limit:
        result.append(x)
        x = gosper_next(x)
    return result


def subsets_of_size_bruteforce(n, k):
    """暴力版：枚举 2^n 个再按 popcount 筛。只用于对拍。"""
    return [mask for mask in range(1 << n) if mask.bit_count() == k]


def subsets_of_size_recursive(n, k):
    """递归组合枚举（选/不选），与位运算版对拍"""
    result = []

    def dfs(start, left, mask):
        if left == 0:
            result.append(mask)
            return
        for i in range(start, n - left + 1):
            dfs(i + 1, left - 1, mask | (1 << i))

    dfs(0, k, 0)
    return result


# ══════════════════════════════════════════════════════════════
# 三、枚举一个 mask 的所有子集
# ══════════════════════════════════════════════════════════════

def submasks(mask):
    """枚举 mask 的所有子集（含 mask 自身和 0），按从大到小返回

    核心：sub = (sub - 1) & mask
    """
    if mask < 0:
        raise ValueError('mask 必须非负')
    result = []
    sub = mask
    while True:
        result.append(sub)
        if sub == 0:
            break
        sub = (sub - 1) & mask
    return result


def submasks_generator(mask):
    """生成器版，避免一次性分配 2^popcount 个元素"""
    if mask < 0:
        raise ValueError('mask 必须非负')
    sub = mask
    while True:
        yield sub
        if sub == 0:
            break
        sub = (sub - 1) & mask


def submasks_bruteforce(mask):
    """暴力：遍历 0..mask，保留 (s & mask) == s 的。只用于对拍，O(mask) 很慢。"""
    if mask < 0:
        raise ValueError('mask 必须非负')
    return [s for s in range(mask + 1) if s & mask == s]


def submasks_desc_bruteforce(mask):
    """暴力版但按从大到小，便于和 submasks 的顺序严格对齐"""
    return sorted(submasks_bruteforce(mask), reverse=True)


# ══════════════════════════════════════════════════════════════
# 四、配套集合操作
# ══════════════════════════════════════════════════════════════

def set_size(mask):
    """集合大小 = popcount"""
    return mask.bit_count()


def has_element(mask, i):
    """元素 i 是否在集合里"""
    return bool(mask >> i & 1)


def add_element(mask, i):
    """加入元素 i（若已存在则不变）"""
    return mask | (1 << i)


def remove_element(mask, i):
    """删除元素 i（若不存在则不变）"""
    return mask & ~(1 << i)


def toggle_element(mask, i):
    """翻转元素 i 的存在性"""
    return mask ^ (1 << i)


def complement(mask, n):
    """在 n 个元素的全集下的补集"""
    return ((1 << n) - 1) ^ mask


def mask_to_set(mask):
    """转成 Python set，便于人工核对"""
    result = set()
    m = mask
    while m:
        b = m & -m
        result.add(b.bit_length() - 1)
        m -= b
    return result


def set_to_mask(elems):
    """从可迭代对象构造 mask"""
    mask = 0
    for e in elems:
        mask |= 1 << e
    return mask


# ══════════════════════════════════════════════════════════════
# 演示
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    import itertools
    import random
    import time

    print('=' * 68)
    print('一、枚举全部子集')
    print('=' * 68)
    n = 3
    print('n = %d 的全部子集（%d 个）：' % (n, 1 << n))
    for mask, elems in all_subsets_generator(n):
        print('  mask = %s = %d  ->  {%s}'
              % (bin(mask)[2:].rjust(n, '0'), mask, ', '.join(map(str, elems))))

    print()
    print('对照：all_subsets / all_subsets_by_bitcheck / all_subsets_recursive 内容一致')
    a = all_subsets(3)
    b = all_subsets_by_bitcheck(3)
    c = all_subsets_recursive(3)
    print('  迭代版  :', a)
    print('  逐位检查:', b)
    print('  递归版  :', c)
    print()
    print('  注意前两者顺序相同，递归版顺序不同——')
    print('  二进制枚举让最低位最快变动，递归先走「不选」分支让最高位最慢变动。')
    print('  集合内容等价，顺序不等价，所以对拍要先用 mask 归一化再比。')
    assert a == b
    assert sorted(map(tuple, a)) == sorted(map(tuple, c))
    assert all(sorted(s) == s for s in a)        # 迭代版产出的元素天然有序

    print()
    print('为什么推荐「一次取一个 1」而不是逐位判断：')
    print('  同一个子集 mask=0b1010，逐位判断要做 4 次 (mask>>i)&1；')
    print('  「取最低位 1」只做 2 次（有 2 个 1），稀疏子集上快得多。')

    print()
    print('=' * 68)
    print("二、Gosper's Hack：枚举固定大小的子集")
    print('=' * 68)
    n = 5
    k = 3
    print('n = %d，k = %d，共 C(%d,%d) = %d 个：'
          % (n, k, n, k, len(subsets_of_size(n, k))))
    for mask in subsets_of_size(n, k):
        print('  %s = %2d  ->  %s'
              % (bin(mask)[2:].rjust(n, '0'), mask, sorted(mask_to_set(mask))))

    print()
    print('Gosper 单步演示：从 0b00111 开始不断求「下一个同 popcount 的数」')
    x = 0b00111
    for _ in range(8):
        print('  %s = %2d   popcount = %d' % (bin(x)[2:].rjust(5, '0'), x, x.bit_count()))
        x = gosper_next(x)
    print('  可见 popcount 恒为 3，且数值严格递增')

    print()
    print('对比：暴力枚举 2^n 个再筛 popcount，与 Gosper 结果必须一致')
    print('  n=6, k=2 ->', len(subsets_of_size(6, 2)), '个')
    assert subsets_of_size(6, 2) == subsets_of_size_bruteforce(6, 2)

    print()
    print('效率对比（n=20, k=10，C(20,10) = 184756）：')
    t = time.time()
    r1 = subsets_of_size(20, 10)
    t1 = time.time() - t
    t = time.time()
    r2 = subsets_of_size_bruteforce(20, 10)
    t2 = time.time() - t
    assert r1 == r2
    print('  Gosper      : %8.1f ms  （遍历 %d 个）' % (t1 * 1000, len(r1)))
    print('  暴力筛      : %8.1f ms  （遍历 %d 个）' % (t2 * 1000, 1 << 20))
    print('  加速比约 %.2f 倍' % (t2 / t1))
    print()
    print('注意：加速比远小于「遍历量之比 5.7 倍」，甚至可能小于 1。')
    print('原因是 Python 的 bit_count() 是 C 层实现（走 popcnt 指令），')
    print('暴力筛跑 100 万次 popcount 的开销，比 Gosper 跑 18 万次 Python 级')
    print('位运算+除法还要小。也就是说：')
    print('  - Gosper 的价值在于【结果数本身就是 C(n,k) 个】，不产生废数据；')
    print('    当需要「按顺序处理每个合法子集」时，它是唯一不多跑的选择。')
    print('  - 但在 Python 里若只是「筛出来」，直接用 bit_count 过滤可能更快。')
    print('  - 在 C/C++ 里 Gosper 的阶梯差异才会明显体现（无 C 层捷径可走）。')

    print()
    print('对比 k 很小的情况（n=20, k=3，C(20,3) = 1140，只占 2^20 的 0.1%）：')
    t = time.time()
    r3 = subsets_of_size(20, 3)
    t3 = time.time() - t
    t = time.time()
    r4 = subsets_of_size_bruteforce(20, 3)
    t4 = time.time() - t
    assert r3 == r4
    print('  Gosper      : %8.2f ms  （遍历 %d 个）' % (t3 * 1000, len(r3)))
    print('  暴力筛      : %8.1f ms  （遍历 %d 个）' % (t4 * 1000, 1 << 20))
    print('  加速比约 %.1f 倍 —— k 远小于 n/2 时遍历量差 900 倍，优势才显现。'
          % (t4 / t3))

    print()
    print('=' * 68)
    print('三、枚举一个 mask 的所有子集')
    print('=' * 68)
    mask = 0b1011
    print('mask = 0b1011 = %d = %s' % (mask, mask_to_set(mask)))
    print('它的所有子集（共 2^%d = %d 个，从大到小）：'
          % (mask.bit_count(), 1 << mask.bit_count()))
    for sub in submasks(mask):
        print('  %s = %d  ->  %s'
              % (bin(sub)[2:].rjust(4, '0'), sub, sorted(mask_to_set(sub))))

    print()
    print('注意 mask 只有 3 个 1，但子集有 8 个：')
    print('  子集个数 = 2^popcount(mask) = 2^3 = 8，不是 2^位数。')
    print('  因为 mask 里的 0 位（第 2 位）在所有子集里都必须是 0。')

    print()
    print('为什么总复杂度是 O(3^n)：')
    print('  对每个 mask 枚举其子集要 2^popcount(mask) 步，')
    print('  Σ_{mask} 2^popcount(mask) = Σ_k C(n,k) * 2^k = (1+2)^n = 3^n')
    print('  n=10 时 3^10 = %d，2^n = %d，所以「子集的子集」比「所有子集」多一个量级。'
          % (3 ** 10, 2 ** 10))

    print()
    print('=' * 68)
    print('四、配套集合操作')
    print('=' * 68)
    mask = set_to_mask([0, 2, 3])
    print('mask = set_to_mask([0,2,3]) = 0b%s = %d' % (bin(mask)[2:].rjust(4, '0'), mask))
    print('  set_size          =', set_size(mask), '（3 个元素）')
    print('  has_element(_, 2) =', has_element(mask, 2), '（True）')
    print('  has_element(_, 1) =', has_element(mask, 1), '（False）')
    print('  add_element(_, 1) = 0b%s  -> %s'
          % (bin(add_element(mask, 1))[2:].rjust(4, '0'), sorted(mask_to_set(add_element(mask, 1)))))
    print('  remove_element(_,2)= 0b%s  -> %s'
          % (bin(remove_element(mask, 2))[2:].rjust(4, '0'), sorted(mask_to_set(remove_element(mask, 2)))))
    print('  toggle_element(_,1)= 0b%s  -> %s'
          % (bin(toggle_element(mask, 1))[2:].rjust(4, '0'), sorted(mask_to_set(toggle_element(mask, 1)))))
    print('  complement(_, 4)   = 0b%s  -> %s'
          % (bin(complement(mask, 4))[2:].rjust(4, '0'), sorted(mask_to_set(complement(mask, 4)))))
    assert set_size(mask) == 3
    assert has_element(mask, 2) is True
    assert has_element(mask, 1) is False
    assert mask_to_set(complement(mask, 4)) == {1}

    print()
    print('=' * 68)
    print('五、对拍')
    print('=' * 68)

    # 全部子集：四种实现内容一致（递归版顺序不同，需归一化）
    for n in range(0, 11):
        a = all_subsets(n)
        b = all_subsets_by_bitcheck(n)
        c = all_subsets_recursive(n)
        d = [elems for _, elems in all_subsets_generator(n)]
        assert a == b == d, n                    # 这三个顺序也一致
        assert sorted(map(tuple, a)) == sorted(map(tuple, c)), n
        assert len(a) == 1 << n
        # 与 itertools.combinations 交叉验证：每个大小的子集数应等于 C(n,k)
        for k in range(n + 1):
            cnt = sum(1 for s in a if len(s) == k)
            assert cnt == len(list(itertools.combinations(range(n), k)))
    print('全部子集：n = 0..10，四种实现内容一致，且各大小计数 = C(n,k)  [OK]')

    # Gosper：与暴力筛、递归组合三方一致
    for n in range(0, 13):
        for k in range(0, n + 2):                # 故意含 k = n+1 越界
            g = subsets_of_size(n, k)
            b = subsets_of_size_bruteforce(n, k)
            r = sorted(subsets_of_size_recursive(n, k))
            assert g == b == r, (n, k)
            assert all(x.bit_count() == k for x in g)
            assert g == sorted(g)                # 严格递增
    print('Gosper：n = 0..12 的所有 k（含越界），与暴力筛/递归组合一致  [OK]')

    # Gosper 单步：popcount 必须守恒，数值必须递增
    random.seed(20260707)
    for _ in range(300):
        x = random.randint(1, 1 << 40)
        y = gosper_next(x)
        assert y > x
        if y < (1 << 60):                        # 太高位时必然进位溢出，跳过守恒检查
            assert y.bit_count() == x.bit_count()
    print('Gosper 单步：300 组随机数，popcount 守恒且严格递增  [OK]')

    # 子集的子集：与暴力一致
    for mask in range(0, 512):
        s = submasks(mask)
        assert s == submasks_desc_bruteforce(mask), mask
        assert len(s) == 1 << mask.bit_count()
        assert s[0] == mask                      # 从自身开始
        assert s[-1] == 0                        # 以 0 结束
        assert all(sub & mask == sub for sub in s)
        # 严格递减
        for i in range(1, len(s)):
            assert s[i] < s[i - 1]
    print('子集的子集：mask = 0..511，与暴力筛一致，个数 = 2^popcount  [OK]')

    # 集合操作：与 Python set 语义一致
    for _ in range(300):
        n = random.randint(1, 12)
        elems = [i for i in range(n) if random.random() < 0.5]
        mask = set_to_mask(elems)
        assert mask_to_set(mask) == set(elems)
        assert set_size(mask) == len(elems)
        i = random.randint(0, n)
        assert has_element(mask, i) == (i in elems)
        assert mask_to_set(add_element(mask, i)) == set(elems) | {i}
        assert mask_to_set(remove_element(mask, i)) == set(elems) - {i}
        assert mask_to_set(toggle_element(mask, i)) == set(elems) ^ {i}
        assert mask_to_set(complement(mask, n)) == set(range(n)) - set(elems)
    print('集合操作：300 组随机集合，与 Python set 语义完全一致  [OK]')

    print()
    print('=' * 68)
    print('六、规模对比')
    print('=' * 68)

    print('枚举全部子集（n=18，共 262144 个）：')
    t = time.time()
    total = sum(len(s) for s in all_subsets_by_bitcheck(18))
    t1 = time.time() - t
    t = time.time()
    total2 = sum(len(e) for _, e in all_subsets_generator(18))
    t2 = time.time() - t
    assert total == total2
    print('  逐位检查 (n=18)   : %8.1f ms' % (t1 * 1000))
    print('  一次取一个1 (n=18): %8.1f ms' % (t2 * 1000))
    print('  加速比约 %.1f 倍。' % (t1 / t2))
    print('  说明：两者的元素总数一样，但逐位检查每个子集固定扫 18 位，')
    print('        「取 1」只扫 popcount 位，平均 9 位，理论上应快约 2 倍；')
    print('        实测只到约 1.5 倍，因为 bit_length() 和减法本身也有开销。')
    print('        子集越稀疏（如只枚举小规模子集）这个优势越明显。')

    print()
    print('枚举子集的子集（n=14）：')
    n = 14
    t = time.time()
    cnt = 0
    for mask in range(1 << n):
        for _ in submasks_generator(mask):
            cnt += 1
    t1 = time.time() - t
    print('  总步数 = %d，理论值 3^%d = %d' % (cnt, n, 3 ** n))
    assert cnt == 3 ** n
    print('  耗时 %.0f ms。这就是状压 DP 里 O(3^n) 的真实来源：' % (t1 * 1000))
    print('  3^n 增长极快（3^16 约 4300 万步，3^18 就 3.9 亿步），')
    print('  所以「枚举子集的子集」只适合 n <= 15 左右的规模。')

    print()
    print('全部演示通过。')
