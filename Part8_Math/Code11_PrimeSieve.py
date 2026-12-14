"""素数筛：试除法、埃拉托斯特尼筛、线性筛（欧拉筛）、区间筛

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

求 1..n 之间的所有素数，有四个层次的解法：

一、试除法          O(n * sqrt(n))
    对每个数 x，用 2..sqrt(x) 逐个试。慢，但实现最简单，
    本文件保留它作为「对拍基准」——筛法必须和它结果完全一致。

二、埃氏筛          O(n * log log n)
    从 2 开始，把每个素数的所有倍数标记为合数。
    优化点：内层从 i*i 开始（小于 i*i 的倍数早被更小的素数筛掉了）。

三、线性筛（欧拉筛）O(n)
    每个合数只被它的「最小质因数」筛掉一次，所以是严格 O(n)。
    关键代码：
        for p in primes:
            if p * i > n: break
            is_composite[p * i] = True
            if i % p == 0: break        # 这一行是 O(n) 的灵魂

    为什么这个 break 保证了「只筛一次」？
    设 i 的最小质因数是 p0。
      - p <= p0 时，p*i 的最小质因数就是 p，由 p 来筛，合法；
      - p > p0 时，p*i 的最小质因数应该是 p0 而不是 p，
        这时候如果继续用 p 去筛，p*i 就会被多个素数重复筛，
        所以当 p 第一次整除 i（即 p == p0）时立即 break。
    这样每个合数 x 只在「i = x / (x的最小质因数)」那一轮被筛一次。

四、区间筛          O(sqrt(R) + (R-L) * log log R)
    求 [L, R] 之间的素数，R 很大（比如 1e12）但区间长度不大时用。
    先用埃氏筛求出 sqrt(R) 以内的素数，再用这些素数去筛区间内的倍数。
    经典题：求 [1e12, 1e12+1e5] 内的素数。

另外附带：单个数的质因数分解（用预先筛好的最小质因数表，O(log n)）。
"""


# ---------------------------------------------------------------- 一、试除法

def is_prime(n):
    """试除法判单个素数，O(sqrt(n))

    优化：只试 6k±1 形式的数。因为除 2、3 外，
    所有素数都形如 6k-1 或 6k+1（6k、6k+2、6k+3、6k+4 都能被 2 或 3 整除）。
    """
    if n < 2:
        return False
    if n < 4:
        return True                      # 2, 3
    if n % 2 == 0 or n % 3 == 0:
        return False
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def primes_trial(n):
    """试除法求 1..n 的所有素数（对拍基准用，慢）"""
    return [x for x in range(2, n + 1) if is_prime(x)]


# ---------------------------------------------------------------- 二、埃氏筛

def sieve_eratosthenes(n):
    """埃氏筛，返回 1..n 的素数列表，O(n log log n)

    is_composite[i] 表示 i 是否已确定是合数。
    内层 j 从 i*i 起步：i 的倍数里，i*2、i*3、...、i*(i-1)
    都含有比 i 更小的质因数，前面已经被筛过了，从 i*i 开始才没被筛过。
    """
    if n < 2:
        return []
    is_composite = bytearray(n + 1)          # bytearray 比 list 省内存，速度快
    primes = []
    for i in range(2, n + 1):
        if not is_composite[i]:
            primes.append(i)
            # 从 i*i 开始标记；i*i 可能溢出 int，Python 无此问题
            if i * i <= n:
                for j in range(i * i, n + 1, i):
                    is_composite[j] = 1
    return primes


def sieve_eratosthenes_bitset(n):
    """埃氏筛的内存优化版：只处理奇数，空间减半

    除 2 外所有素数都是奇数，所以只需维护奇数的标记。
    用下标 k 映射到奇数 2k+1（k >= 1 表示从 3 开始）。
    """
    if n < 2:
        return []
    primes = [2]
    # odd_idx[k] 对应数字 2k+1，k 从 1 到 (n-1)//2
    limit = (n - 1) // 2
    is_composite = bytearray(limit + 1)
    for k in range(1, limit + 1):
        if is_composite[k]:
            continue
        v = 2 * k + 1
        if v > n:
            break
        primes.append(v)
        # v*v 对应下标 (v*v-1)//2；每次步进 v 个奇数位
        start = (v * v - 1) // 2
        for k2 in range(start, limit + 1, v):
            is_composite[k2] = 1
    return primes


# ---------------------------------------------------------------- 三、线性筛

def sieve_linear(n):
    """线性筛（欧拉筛），O(n)，返回 (素数列表, 最小质因数表)

    最小质因数表 spf[i] = i 的最小质因数（i >= 2），
    有了它可以在 O(log n) 内完成质因数分解。
    """
    if n < 2:
        return [], []
    spf = [0] * (n + 1)
    primes = []
    for i in range(2, n + 1):
        if spf[i] == 0:                 # i 没被筛过，是素数
            spf[i] = i
            primes.append(i)
        for p in primes:
            if p * i > n:
                break
            spf[p * i] = p              # p 是 p*i 的最小质因数（因为 p <= spf[i]）
            if i % p == 0:
                break                   # 关键：保证每个合数只被最小质因数筛一次
    return primes, spf


def factorize(n, spf):
    """用最小质因数表做质因数分解，返回 [(质因数, 指数), ...]

    复杂度 O(log n)：每除一次 n 至少减半。
    """
    result = []
    while n > 1:
        p = spf[n]
        cnt = 0
        while n % p == 0:
            n //= p
            cnt += 1
        result.append((p, cnt))
    return result


def factorize_simple(n):
    """不用预筛表的质因数分解，O(sqrt(n))，作为对拍基准"""
    result = []
    d = 2
    while d * d <= n:
        if n % d == 0:
            cnt = 0
            while n % d == 0:
                n //= d
                cnt += 1
            result.append((d, cnt))
        d += 1
    if n > 1:
        result.append((n, 1))
    return result


# ---------------------------------------------------------------- 四、区间筛

def sieve_segment(low, high):
    """求 [low, high] 之间的所有素数（要求 low >= 1）

    步骤：
      1. 筛出 2..sqrt(high) 的素数；
      2. 对每个素数 p，把 [low, high] 里 p 的倍数标记为合数；
         起点取 max(p*p, ceil(low/p)*p)，p*p 以前的倍数有更小的质因数；
      3. 剩下的就是素数。
    注意 low 可能为 1，1 不是素数，要单独排除。
    """
    if high < 2 or high < low:
        return []
    low = max(low, 2)
    limit = int(high ** 0.5)
    while (limit + 1) * (limit + 1) <= high:
        limit += 1
    while limit * limit > high:
        limit -= 1
    base_primes = sieve_eratosthenes(limit)

    size = high - low + 1
    is_composite = bytearray(size)
    for p in base_primes:
        # 区间内第一个 >= low 的 p 的倍数
        start = max(p * p, ((low + p - 1) // p) * p)
        for m in range(start, high + 1, p):
            is_composite[m - low] = 1
    return [low + i for i in range(size) if not is_composite[i]]


# ---------------------------------------------------------------- 演示

if __name__ == '__main__':
    print('=' * 62)
    print('一、试除法')
    print('=' * 62)
    for x in [1, 2, 3, 4, 17, 25, 97, 100, 7919, 7917]:
        print('is_prime(%d) = %s' % (x, is_prime(x)))
    print('2..50 的素数：', primes_trial(50))

    print()
    print('=' * 62)
    print('二、埃氏筛 vs 奇数优化版')
    print('=' * 62)
    print('n=100 :', sieve_eratosthenes(100))
    print('奇数版:', sieve_eratosthenes_bitset(100))
    assert sieve_eratosthenes(100) == sieve_eratosthenes_bitset(100)
    print('100 以内共 %d 个素数' % len(sieve_eratosthenes(100)))

    print()
    print('=' * 62)
    print('三、线性筛 + 质因数分解')
    print('=' * 62)
    primes, spf = sieve_linear(100)
    print('n=100 :', primes)
    assert primes == sieve_eratosthenes(100)

    print()
    print('质因数分解（用 spf 表）：')
    # 注意：factorize 要求 x <= 表的长度，所以演示时单独筛一张更大的表
    _, spf_big = sieve_linear(100000)
    for x in [12, 97, 360, 1001, 65536]:
        print('  %d = %s' % (x, ' * '.join('%d^%d' % (p, c) for p, c in factorize(x, spf_big))))

    print()
    print('99999 =', factorize(99999, spf_big), '（应 = 3^2 * 41 * 271）')
    assert factorize(99999, spf_big) == [(3, 2), (41, 1), (271, 1)]

    print()
    print('=' * 62)
    print('四、区间筛：大区间的小窗口')
    print('=' * 62)
    low, high = 10 ** 12, 10 ** 12 + 200
    res = sieve_segment(low, high)
    print('[10^12, 10^12+200] 内素数共 %d 个：' % len(res))
    print(' ', res)

    print()
    print('[100, 130] =', sieve_segment(100, 130), '（与全筛一致：', 
          [p for p in sieve_eratosthenes(130) if p >= 100], '）')
    assert sieve_segment(100, 130) == [p for p in sieve_eratosthenes(130) if p >= 100]
    print('[1, 30]    =', sieve_segment(1, 30), '（1 不是素数，应被排除）')
    assert sieve_segment(1, 30) == sieve_eratosthenes(30)
    print('[14, 16]   =', sieve_segment(14, 16), '（应为空）')
    assert sieve_segment(14, 16) == []

    print()
    print('=' * 62)
    print('五、对拍：三种筛法与试除法结果必须完全一致')
    print('=' * 62)
    for n in [0, 1, 2, 3, 10, 100, 1000, 5000]:
        a = primes_trial(n)
        b = sieve_eratosthenes(n)
        c = sieve_eratosthenes_bitset(n)
        d, _ = sieve_linear(n)
        assert a == b == c == d, 'n=%d 不一致' % n
    print('n = 0/1/2/3/10/100/1000/5000，四种实现结果完全一致  [OK]')

    # 质因数分解对拍
    for n in range(2, 3001):
        assert factorize(n, spf_big if n <= 100000 else spf) == factorize_simple(n), n
    print('质因数分解：2..3000 与 sqrt 朴素分解逐一比对一致  [OK]')

    # 区间筛对拍
    for (lo, hi) in [(1, 1), (1, 2), (2, 2), (4, 4), (90, 200), (999, 1200), (500000, 500500)]:
        assert sieve_segment(lo, hi) == [p for p in sieve_eratosthenes(hi) if p >= lo], (lo, hi)
    print('区间筛：7 个区间与全筛结果比对一致  [OK]')

    print()
    print('=' * 62)
    print('六、规模对比（1e6）')
    print('=' * 62)
    import time
    n = 10 ** 6

    t = time.time()
    a = sieve_eratosthenes(n)
    t1 = time.time() - t

    t = time.time()
    b = sieve_eratosthenes_bitset(n)
    t2 = time.time() - t

    t = time.time()
    c, _ = sieve_linear(n)
    t3 = time.time() - t

    assert a == b == c
    print('埃氏筛      : %6.1f ms  （%d 个素数）' % (t1 * 1000, len(a)))
    print('奇数优化版  : %6.1f ms' % (t2 * 1000))
    print('线性筛      : %6.1f ms' % (t3 * 1000))
    print()
    print('注意：这里线性筛【反而更慢】。原因是线性筛的循环体里有 Python 级的')
    print('      内层 for + break 判断，每轮都有解释器开销；而埃氏筛内层是')
    print('      简单的 range 步进赋值。理论 O(n) 的优势被常数因子吃掉了。')
    print('      线性筛的真正价值在于：同时得到最小质因数表 spf，')
    print('      从而支持 O(log n) 的质因数分解，而不单是「筛得更快」。')
    print('      在 C/C++ 里常数因子小，两者的差距才会体现为线性筛更优。')

    print()
    print('全部演示通过。')
