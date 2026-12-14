"""只出现一次的数字：异或的五个经典应用

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

异或（XOR, 符号 ^）是位运算里最"有魔法感"的一个，原因在于它三条性质：

    a ^ a = 0        自己异或自己归零
    a ^ 0 = a        0 是异或的单位元
    a ^ b ^ c = a ^ (b ^ c)   满足结合律、交换律

这三条合起来意味着：**一串数异或起来，成对出现的会被全部消掉，
只剩那个落单的**。这就是所有「只出现一次」题目的共同基础。

另外两条常用性质：
    a ^ b ^ b = a              自反性：异或两次还原
    (a ^ b) 的第 i 位 = 1  ⇔  a、b 的第 i 位不同

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
题目一：只有一个数出现一次，其余都出现两次     O(n) / O(1)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

全部异或一遍，成对的抵消，剩下的就是答案。最简单，也是最经典的一题。
注意：答案可能为 0（当数组里唯一的数就是 0 时），所以不能用「异或和是否为 0」
判断有没有落单的数——异或和本来就是答案，0 也是合法答案。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
题目二：只有一个数出现一次，其余出现三次        O(n) / O(1) 或 O(32)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

异或不再直接可用（三次异或不为 0）。两种解法：

(a) 按位计数法（推荐，思路清晰）
    对每一个二进制位 i，统计所有数第 i 位上有多少个 1，记作 cnt。
    因为其余每个数都出现 3 次，所以 cnt % 3 就是「答案数」第 i 位的值。
    O(32n)，与 n 的规模无关。

(b) 位状态机法（O(n)，常数更小，但难懂）
    用两个变量 ones、twos 表示每一位上「出现了 1 次」和「出现了 2 次」：
        twos |= ones & x       # x 把 ones 里的位推进到 twos
        ones ^= x              # x 让 ones 里的状态翻转
        three = ones & twos    # 出现 3 次的位
        ones &= ~three         # 归零
        twos &= ~three
    最后 ones 就是答案。本文件也实现了，用来和 (a) 对拍。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
题目三：只有两个数出现一次，其余都出现两次     O(n) / O(1)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

设两个答案为 a、b。全部异或得到 xorsum = a ^ b ≠ 0（因为 a ≠ b）。
xorsum 中至少有一位是 1，取最低的那个 1（lowbit），它说明：
    a 和 b 在这一位上必然不同。
于是用这一位把所有数分成两组（该位为 0 的、该位为 1 的），
a 和 b 必然分在不同组，每组各自异或，就分别得到 a 和 b。

关键：lowbit = xorsum & (-xorsum)，见 Code12_BitBasics.py。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
题目四：数字范围 [0, n] 中缺失的一个数              O(n) / O(1)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

把 0..n 全部异或起来，再把数组里所有数异或起来，两者再异或。
两两抵消，剩下的就是缺失的那个数。
避开了「求和再相减」的溢出问题（n 很大时 1+2+...+n 可能溢出 int）。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
题目五：不使用 ± 做加法                            O(32) / O(1)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    sum   = a ^ b          # 不进位加：异或就是「无进位加法」
    carry = (a & b) << 1   # 进位：两位都为 1 才产生进位，且要左移一位
    反复 sum 和 carry，直到 carry == 0

为什么这样对？加法可以分解成「不带进位的和」+「进位」，
而这两部分本身又可以继续相加，递归下去进位总有被消化完的时候
（每轮 carry 至少左移一位，最多 32 轮）。
这是异或作为「无进位加法」的直接应用。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
注意：Python 负数的坑
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Python 整数是任意精度，负数用「无限长补码」表示，
所以 `~x` 不是 32 位的按位取反，而是 -(x+1)。
做「不使用 + 的加法」时若允许负数，carry 会向左无限延伸，
循环无法终止（如 -1 + 1 会不断产生新的进位）。
本文件的两数相加只支持非负整数，负数直接抛异常。
"""


# ══════════════════════════════════════════════════════════════
# 题目一：一个数出现一次，其余出现两次
# ══════════════════════════════════════════════════════════════

def single_number(nums):
    """全部异或，成对的抵消。O(n) 时间，O(1) 空间。"""
    result = 0
    for x in nums:
        result ^= x
    return result


def single_number_bruteforce(nums):
    """暴力：数每个数的出现次数，返回出现 1 次的那个。只用于对拍。"""
    from collections import Counter
    for x, cnt in Counter(nums).items():
        if cnt == 1:
            return x
    return None


# ══════════════════════════════════════════════════════════════
# 题目二：一个数出现一次，其余出现三次
# ══════════════════════════════════════════════════════════════

def single_number_ii_bitcount(nums):
    """按位计数法：每一位统计 1 的个数，对 3 取余就是答案的该位。

    O(32n)，与 n 的规模无关，思路最清晰，优先用这个。

    注意 Python 里没有 32 位限制，所以这里固定看 32 位（覆盖常见 int 范围）。
    如果输入可能超过 32 位，把 range(32) 换成 range(max_bit) 即可。
    """
    result = 0
    for i in range(32):
        cnt = 0
        for x in nums:
            if (x >> i) & 1:
                cnt += 1
        if cnt % 3:
            result |= 1 << i
    return result


def single_number_ii_state_machine(nums):
    """位状态机法，O(n)，常数更小

    ones 记录「出现次数对 3 取余为 1」的位，
    twos 记录「出现次数对 3 取余为 2」的位。
    每读入一个数 x，所有位的状态按 0→1→2→0 循环推进。
    """
    ones = twos = 0
    for x in nums:
        twos |= ones & x              # 原本在 ones 且 x 也有这一位 → 升到 twos
        ones ^= x                     # 0 → 1，1 → 0（2 的位稍后处理）
        three = ones & twos           # 同时出现在 ones 和 twos = 出现 3 次
        ones &= ~three                # 归零
        twos &= ~three
    return ones


def single_number_ii_bruteforce(nums):
    """暴力：Counter 找出现 1 次的。只用于对拍。"""
    from collections import Counter
    for x, cnt in Counter(nums).items():
        if cnt == 1:
            return x
    return None


# ══════════════════════════════════════════════════════════════
# 题目三：两个数出现一次，其余出现两次
# ══════════════════════════════════════════════════════════════

def two_single_numbers(nums):
    """返回 (a, b)，a < b。

    步骤：全体异或得 a^b → 取 lowbit 作为分组依据 → 分两组各自异或。
    """
    xorsum = 0
    for x in nums:
        xorsum ^= x
    if xorsum == 0:
        raise ValueError('数据不合法：不存在「恰好两个」落单的数')

    # xorsum 中最低位的 1，说明 a、b 在这一位上必然不同
    group_bit = xorsum & -xorsum

    a = b = 0
    for x in nums:
        if x & group_bit:
            a ^= x
        else:
            b ^= x
    return (a, b) if a < b else (b, a)


def two_single_numbers_bruteforce(nums):
    """暴力：Counter 找所有出现 1 次的，排序返回。只用于对拍。"""
    from collections import Counter
    singles = sorted(x for x, cnt in Counter(nums).items() if cnt == 1)
    if len(singles) != 2:
        return None
    return tuple(singles)


# ══════════════════════════════════════════════════════════════
# 题目四：0..n 中缺失的一个数
# ══════════════════════════════════════════════════════════════

def missing_number(nums):
    """nums 是 0..n 中缺了一个数后的 n 个元素，找出缺失的那个。

    把「完整的 0..n」和「实际的 nums」一起异或，成对抵消，剩的就是缺的。
    相比「求和相减」，没有溢出风险。
    """
    n = len(nums)
    result = 0
    for i in range(n + 1):                # 0..n 全异或
        result ^= i
    for x in nums:                        # 再异或掉实际存在的
        result ^= x
    return result


def missing_number_by_sum(nums):
    """求和相减版，作为对拍基准。n 很大时在 C 里会溢出，Python 不会。"""
    n = len(nums)
    return n * (n + 1) // 2 - sum(nums)


# ══════════════════════════════════════════════════════════════
# 题目五：不用 ± 做加法
# ══════════════════════════════════════════════════════════════

def add_without_plus(a, b):
    """不用 + - 求 a + b，仅支持 [0, 2^32) 且结果不溢出

    sum   = a ^ b            无进位和
    carry = (a & b) << 1     进位
    循环直到进位为 0。

    两点必须注意：
    1) 输入必须非负：Python 负数补码无限长，carry 会无限左移导致死循环。
    2) 结果必须能放进 32 位：循环里用 mask 模拟 C 的 int 截断，
       但【调用前就要检查】，否则 a=0xFFFFFFFF, b=1 会被静默截断成 0。
       这里直接按 a + b > mask 预判，而不是等掩码吃掉进位。
    """
    if a < 0 or b < 0:
        raise ValueError('add_without_plus 仅支持非负整数'
                         '（Python 负数补码无限长，进位不会终止）')
    mask = 0xFFFFFFFF
    if a > mask or b > mask:
        raise ValueError('只支持 32 位无符号范围内的加数')
    if a + b > mask:
        raise ValueError('结果超出 32 位无符号范围，会溢出')
    while b != 0:
        carry = ((a & b) << 1) & mask
        a = (a ^ b) & mask
        b = carry
    return a


def add_without_plus_simple(a, b):
    """不设位宽限制的非负整数版本（Python 大整数可直接用）"""
    if a < 0 or b < 0:
        raise ValueError('仅支持非负整数')
    while b:
        a, b = a ^ b, (a & b) << 1
    return a


# ══════════════════════════════════════════════════════════════
# 演示
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    import random

    print('=' * 68)
    print('异或的三条基本性质')
    print('=' * 68)
    print('a ^ a = 0：')
    for a in [0, 1, 5, 255]:
        print('  %d ^ %d = %d' % (a, a, a ^ a))
    print()
    print('a ^ 0 = a：')
    for a in [0, 7, 12345]:
        print('  %d ^ 0 = %d' % (a, a ^ 0))
    print()
    print('成对抵消：7 ^ 3 ^ 7 ^ 3 = ', 7 ^ 3 ^ 7 ^ 3)
    print('自反性：a ^ b ^ b = a，例如 42 ^ 9 ^ 9 =', 42 ^ 9 ^ 9)

    print()
    print('=' * 68)
    print('题目一：一个数出现一次，其余出现两次')
    print('=' * 68)
    nums = [4, 1, 2, 1, 2]
    print('nums =', nums)
    print('  全部异或：', ' ^ '.join(map(str, nums)), '=', single_number(nums))
    print('  推导：4 ^ (1^1) ^ (2^2) = 4 ^ 0 ^ 0 = 4')
    assert single_number(nums) == 4

    print()
    print('答案可以是 0（数组里唯一的数就是 0 时）：')
    print('  nums = [0, 1, 1] ->', single_number([0, 1, 1]))
    assert single_number([0, 1, 1]) == 0

    print()
    print('=' * 68)
    print('题目二：一个数出现一次，其余出现三次')
    print('=' * 68)
    nums = [2, 2, 3, 2]
    print('nums =', nums)
    print('  按位计数法  :', single_number_ii_bitcount(nums))
    print('  位状态机法  :', single_number_ii_state_machine(nums))
    print('  （应 = 3）')
    assert single_number_ii_bitcount(nums) == 3
    assert single_number_ii_state_machine(nums) == 3

    print()
    print('按位计数的过程（以 2,2,3,2 为例，只看前 2 位）：')
    for i in range(2):
        bits = [(x >> i) & 1 for x in nums]
        cnt = sum(bits)
        print('  第%d位: %s  1 的个数 = %d, %%3 = %d'
              % (i, bits, cnt, cnt % 3))

    print()
    print('为什么异或不能直接用：')
    print('  2 ^ 2 ^ 3 ^ 2 =', 2 ^ 2 ^ 3 ^ 2, '（不是 3，因为 2 出现了 3 次没被消干净）')

    print()
    print('=' * 68)
    print('题目三：两个数出现一次，其余出现两次')
    print('=' * 68)
    nums = [1, 2, 1, 3, 2, 5]
    print('nums =', nums)
    a, b = two_single_numbers(nums)
    print('  结果为 %d 和 %d' % (a, b))

    xorsum = 0
    for x in nums:
        xorsum ^= x
    group_bit = xorsum & -xorsum
    print()
    print('  推导过程：')
    print('    全体异或 xorsum = %d = 0b%s   （= 3 ^ 5）' % (xorsum, bin(xorsum)[2:]))
    print('    取 lowbit       = %d = 0b%s   （最低位的 1，说明 3 和 5'
          % (group_bit, bin(group_bit)[2:]))
    print('                                          在这一位上不同）')
    g0 = [x for x in nums if not (x & group_bit)]
    g1 = [x for x in nums if x & group_bit]
    print('    按该位分组：')
    print('      该位为 0：%s  -> 异或 = %d' % (g0, two_single_numbers(nums)[0]))
    print('      该位为 1：%s  -> 异或 = %d' % (g1, two_single_numbers(nums)[1]))
    assert (a, b) == (3, 5)

    print()
    print('=' * 68)
    print('题目四：0..n 中缺失的那个数')
    print('=' * 68)
    nums = [3, 0, 1]
    print('nums = %s（n = 3，0..3 缺了一个）' % nums)
    print('  异或法    :', missing_number(nums))
    print('  求和相减法:', missing_number_by_sum(nums))
    print('  （应 = 2）')

    print()
    print('  推导：完整 0..3 = 0,1,2,3，实际 0,1,3，缺 2')
    print('        0^1^2^3 ^ (3^0^1) = 0^0^1^1^2^3^3 = 2')
    assert missing_number(nums) == 2

    print()
    print('=' * 68)
    print('题目五：不用 + - 做加法')
    print('=' * 68)
    print('  %-10s %-10s %-14s %-14s' % ('a', 'b', 'a^b(无进位)', '(a&b)<<1(进位)'))
    for a, b in [(3, 5), (7, 8), (0, 9), (123, 456)]:
        print('  %-10d %-10d %-12d %d' % (a, b, a ^ b, (a & b) << 1))
    print()
    print('完整过程演示 a=3, b=5：')
    a0, b0 = 3, 5
    print('  初始 a=%d(0b%s), b=%d(0b%s)' % (a0, bin(a0)[2:], b0, bin(b0)[2:]))
    a, b = a0, b0
    step = 0
    while b:
        step += 1
        carry = (a & b) << 1
        a, b = a ^ b, carry
        print('  第%d轮: 无进位和=%d, 新进位=%d' % (step, a, b))
    print('  结果 =', a, '（应为 8）')
    assert add_without_plus(3, 5) == 8

    print()
    print('边界：')
    print('  add_without_plus(0, 0) =', add_without_plus(0, 0), '（应为 0）')
    print('  add_without_plus(0, 7) =', add_without_plus(0, 7), '（应为 7）')
    print('  add_without_plus(2147483647, 0) =', add_without_plus(2147483647, 0))
    try:
        add_without_plus(-1, 1)
    except ValueError as e:
        print('  add_without_plus(-1, 1) -> ValueError:', e)
    try:
        add_without_plus(0xFFFFFFFF, 1)
    except ValueError as e:
        print('  add_without_plus(0xFFFFFFFF, 1) -> ValueError:', e)
    print('  最后这个必须报错：掩码 & 0xFFFFFFFF 会把进位吃掉，')
    print('  (2^32-1)+1 本该是 2^32，静默截断会得到 0，那是错的。')
    print('  所以溢出要【在循环前】用 a + b > mask 预判。')

    print()
    print('=' * 68)
    print('对拍')
    print('=' * 68)

    random.seed(20260707)

    # 题目一
    # 注意：成对的值必须 != val，否则 val 也会成对出现，就不再是「只出现一次」了
    for _ in range(400):
        n = random.randint(1, 30)
        val = random.randint(0, 1000)
        nums = [val]
        for _ in range(n):
            v = random.randint(0, 1000)
            while v == val:
                v = random.randint(0, 1000)
            nums.extend([v, v])
        random.shuffle(nums)
        assert single_number(nums) == val == single_number_bruteforce(nums)
    print('题目一：400 组随机数据，异或法与 Counter 统计一致  [OK]')

    # 题目二
    for _ in range(300):
        n = random.randint(1, 20)
        val = random.randint(0, 500)
        nums = [val]
        for _ in range(n):
            v = random.randint(0, 500)
            while v == val:
                v = random.randint(0, 500)
            nums.extend([v, v, v])
        random.shuffle(nums)
        want = single_number_ii_bruteforce(nums)
        assert single_number_ii_bitcount(nums) == want
        assert single_number_ii_state_machine(nums) == want
    print('题目二：300 组随机数据，按位计数/状态机/Counter 三者一致  [OK]')

    # 题目三
    for _ in range(400):
        n = random.randint(0, 20)
        a = random.randint(0, 1000)
        b = random.randint(0, 1000)
        while b == a:
            b = random.randint(0, 1000)
        nums = [a, b]
        for _ in range(n):
            v = random.randint(0, 1000)
            while v == a or v == b:
                v = random.randint(0, 1000)
            nums.extend([v, v])
        random.shuffle(nums)
        got = two_single_numbers(nums)
        want = two_single_numbers_bruteforce(nums)
        assert got == want, (nums, got, want)
        assert got == (min(a, b), max(a, b))
    print('题目三：400 组随机数据，lowbit 分组法与 Counter 一致  [OK]')

    # 题目四
    for n in range(1, 200):
        for missing in [0, n // 2, n - 1]:
            nums = [i for i in range(n + 1) if i != missing]
            random.shuffle(nums)
            assert missing_number(nums) == missing
            assert missing_number_by_sum(nums) == missing
    print('题目四：n = 1..199 × 3 个缺失位置，异或法与求和法一致  [OK]')

    # 题目五
    for a in range(0, 200):
        for b in range(0, 200):
            assert add_without_plus(a, b) == a + b
            assert add_without_plus_simple(a, b) == a + b
    for _ in range(300):
        a = random.randint(0, 0xFFFFFFFF)
        b = random.randint(0, 0xFFFFFFFF - a)
        assert add_without_plus(a, b) == a + b
    print('题目五：0..199 全组合 + 300 组 32 位随机数，与内置 + 一致  [OK]')

    # 题目三的非法输入
    try:
        two_single_numbers([1, 1, 2, 2])
    except ValueError:
        pass
    else:
        raise AssertionError('全成对的数据应当报错')

    # 题目五的负数应当报错
    for fn in (add_without_plus, add_without_plus_simple):
        try:
            fn(-1, 1)
        except ValueError:
            pass
        else:
            raise AssertionError('%s 对负数未报错' % fn.__name__)
    print('异常路径：全成对数据 / 负数加法 均正确抛 ValueError  [OK]')

    print()
    print('=' * 68)
    print('为什么不能「用异或和是否为 0」判断有没有落单的数')
    print('=' * 68)
    print('  nums = [0, 1, 1]：异或和 =', single_number([0, 1, 1]), '，是 0 但确实有落单的数（就是 0）')
    print('  nums = [1, 1, 2, 2]：异或和 =', 1 ^ 1 ^ 2 ^ 2, '，是 0 且没有落单的数')
    print('  两者异或和都是 0，无法区分。异或和本身就是「答案」（没有落单时答案约定为 0），')
    print('  要判断是否有落单，必须额外统计，不能只看异或和。')

    print()
    print('全部演示通过。')
