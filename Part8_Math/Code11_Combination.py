"""组合数：帕斯卡递推、阶乘+逆元、卢卡斯定理

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

C(n, k) 表示从 n 个元素中取 k 个的方案数，是计数问题的核心。四种求法：

一、帕斯卡递推（杨辉三角）  O(n^2) 预处理，O(1) 查询
    核心恒等式：
        C(n, k) = C(n-1, k-1) + C(n-1, k)
    含义（从「选不选第 n 个元素」分类）：
        选第 n 个  → 剩下 k-1 个从 n-1 个里选 → C(n-1, k-1)
        不选第 n 个 → k 个全从 n-1 个里选     → C(n-1, k)
    边界：C(n, 0) = C(n, n) = 1。
    这是唯一不涉及除法的求法，所以【可以精确求大数而不取模】。

二、阶乘 + 逆元          O(n) 预处理，O(1) 查询
        C(n, k) = n! / (k! * (n-k)!)
    直接算会有除法，在模意义下除法不存在，必须换成乘逆元：
        C(n, k) ≡ fact[n] * inv_fact[k] * inv_fact[n-k]  (mod p)
    其中 inv_fact[i] = (i!)^(-1) mod p。
    求 inv_fact 的巧妙做法（只需一次求逆）：
        inv_fact[n] = inv(fact[n])                 # 一次扩展欧几里得或费马
        inv_fact[i-1] = inv_fact[i] * i            # 由 inv(i!) * i = inv((i-1)!)
    这样避免了每个 i! 都求一次逆，总复杂度降到 O(n + log p)。

三、卢卡斯定理 Lucas   O(p log_p n)
        C(n, k) mod p = Π C(n_i, k_i) mod p
    其中 n_i、k_i 是 n、k 在 p 进制下的各位数字。
    适用于 n 很大（如 1e18）但 p 较小（如 1e5）的情况。
    前提：p 必须是质数。
    为什么成立？基于多项式恒等式 (1+x)^p ≡ 1 + x^p (mod p)（二项式系数 C(p,i) 对 0<i<p 都被 p 整除）。

四、组合数的常见性质
    C(n, k) = C(n, n-k)            对称性，编程时可用 k = min(k, n-k) 减半计算量
    Σ C(n, k) = 2^n                （k 取 0..n），这是二项式定理 (1+1)^n
    C(n, k) = 0  当 k < 0 或 k > n
"""


# ---------------------------------------------------------------- 一、帕斯卡递推

def comb_pascal(n, k):
    """用帕斯卡递推求单个 C(n, k)，只保留一行，O(n*k) 时间 O(k) 空间

    不取模，可得到精确大整数。n 到几千时可接受；再大就该用 math.comb。

    写法说明：滚动数组必须「按行推进」，且每行只更新到 min(i, k)：
        row[j]（新值） = row[j]（旧的 C(i-1, j)） + row[j-1]（已更新的 C(i-1, j-1)）
    这里 row[j] 在被覆盖前就是 C(i-1, j)，所以原地倒序更新是对的——
    倒序保证用到的 row[j-1] 还是上一行（i-1）的值。

    陷阱：如果每轮都把整行 [1..k] 全部 += 一遍，会把已经等于
    C(i-1, k) 的 row[k] 也重复累加，结果偏大。必须限定 j <= min(i, k)，
    因为第 i 行只有前 i 项有意义（C(i, j) 当 j > i 时为 0）。
    """
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)                    # 对称性，减少计算量
    row = [0] * (k + 1)
    row[0] = 1                           # 第 0 行：[1]
    for i in range(1, n + 1):
        # 第 i 行：C(i, j) = C(i-1, j-1) + C(i-1, j)
        # 从 min(i, k) 倒序到 1；j > i 的位置本来就该是 0，不动
        for j in range(min(i, k), 0, -1):
            row[j] = row[j] + row[j - 1]
        # j = 0 恒为 1，不用动
    return row[k]


def pascal_triangle(n):
    """生成杨辉三角的前 n 行（n 从 0 开始算，第 0 行是 [1]）"""
    triangle = []
    row = [1]
    for _ in range(n + 1):
        triangle.append(row)
        # 下一行：首尾是 1，中间是上一行相邻两项之和
        row = [1] + [row[i] + row[i + 1] for i in range(len(row) - 1)] + [1]
    return triangle


def comb_pascal_table(n, mod=None):
    """预处理 n×n 的杨辉三角表格，支持 O(1) 查询任意 C(i, j)

    mod 为 None 时是精确大数表（增长极快，n 只建议到几百）。
    """
    table = [[0] * (n + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        table[i][0] = 1
        table[i][i] = 1
        for j in range(1, i):
            v = table[i - 1][j - 1] + table[i - 1][j]
            table[i][j] = v if mod is None else v % mod
    return table


# ---------------------------------------------------------------- 二、阶乘 + 逆元

def precompute_factorials(n, mod):
    """预处理 fact[0..n] 与 inv_fact[0..n]，O(n + log mod)

    inv_fact 的递推是关键：
        inv_fact[i-1] = inv_fact[i] * i % mod
    因为 inv_fact[i] = 1/(i!)，两边乘 i 得 1/((i-1)!)，正好是 inv_fact[i-1]。
    """
    fact = [1] * (n + 1)
    for i in range(1, n + 1):
        fact[i] = fact[i - 1] * i % mod

    inv_fact = [1] * (n + 1)
    inv_fact[n] = pow(fact[n], mod - 2, mod)      # 费马小定理求逆（要求 mod 为质数）
    for i in range(n, 0, -1):
        inv_fact[i - 1] = inv_fact[i] * i % mod
    return fact, inv_fact


def comb_fact(n, k, fact, inv_fact, mod):
    """用预处理的阶乘表求 C(n, k) mod mod，O(1)

    要求 n 不超过预处理范围，mod 为质数。
    """
    if k < 0 or k > n:
        return 0
    return fact[n] * inv_fact[k] % mod * inv_fact[n - k] % mod


def comb_fact_single(n, k, mod):
    """不求预处理表，直接算 C(n, k) mod mod，O(k + log mod)

    思路：C(n,k) = n*(n-1)*...*(n-k+1) / k!，分子分母都乘起来，
    最后一次性乘分母的逆元。k 较小时比预处理整张表划算。
    """
    if k < 0 or k > n:
        return 0
    k = min(k, n - k)
    num = 1
    den = 1
    for i in range(k):
        num = num * ((n - i) % mod) % mod
        den = den * (i + 1) % mod
    return num * pow(den, mod - 2, mod) % mod


# ---------------------------------------------------------------- 三、卢卡斯定理

def comb_lucas(n, k, p):
    """卢卡斯定理求 C(n, k) mod p，要求 p 为质数

    C(n,k) mod p = Π C(n_i, k_i) mod p，其中 n_i、k_i 为 p 进制各位。
    每一位的 C(n_i, k_i) 里 n_i < p < 可能很小，直接用小阶乘算即可。
    """
    if k < 0 or k > n:
        return 0
    # 预先把 p 以内的阶乘表建好（p 小时很快）
    fact = [1] * p
    for i in range(1, p):
        fact[i] = fact[i - 1] * i % p
    inv_fact = [1] * p
    inv_fact[p - 1] = pow(fact[p - 1], p - 2, p)
    for i in range(p - 1, 0, -1):
        inv_fact[i - 1] = inv_fact[i] * i % p

    result = 1
    while n > 0 or k > 0:
        ni = n % p
        ki = k % p
        if ki > ni:
            return 0                       # 这一位取不出来，整体为 0
        result = result * fact[ni] % p * inv_fact[ki] % p * inv_fact[ni - ki] % p
        n //= p
        k //= p
    return result


# ---------------------------------------------------------------- 对拍基准

def comb_bruteforce(n, k):
    """暴力：直接用 math.comb（Python 3.8+ 内置，精确大数）"""
    import math
    if k < 0 or k > n:
        return 0
    return math.comb(n, k)


def comb_bruteforce_slow(n, k):
    """纯暴力：枚举所有子集的组合数公式展开，n 很小时才用

    C(n,k) = n!/(k!(n-k)!)，这里用最直白的阶乘实现，用于交叉验证。
    """
    if k < 0 or k > n:
        return 0

    def fact(x):
        r = 1
        for i in range(2, x + 1):
            r *= i
        return r

    return fact(n) // (fact(k) * fact(n - k))


# ---------------------------------------------------------------- 演示

if __name__ == '__main__':
    import math
    import random
    import time

    print('=' * 62)
    print('一、帕斯卡递推 / 杨辉三角')
    print('=' * 62)
    tri = pascal_triangle(7)
    for i, row in enumerate(tri):
        print('n=%d: %s' % (i, ' '.join('%3d' % v for v in row)))
    assert tri[5] == [1, 5, 10, 10, 5, 1]
    assert tri[7] == [1, 7, 21, 35, 35, 21, 7, 1]

    print()
    print('C(10, 3) =', comb_pascal(10, 3), '（120）')
    print('C(20, 10) =', comb_pascal(20, 10), '（184756）')
    print('C(5, 0) =', comb_pascal(5, 0), '（1）')
    print('C(5, 5) =', comb_pascal(5, 5), '（1）')
    print('C(5, 6) =', comb_pascal(5, 6), '（0，k > n）')
    print('C(5, -1) =', comb_pascal(5, -1), '（0，k < 0）')
    assert comb_pascal(10, 3) == 120
    assert comb_pascal(20, 10) == 184756
    assert comb_pascal(5, 6) == 0

    print()
    print('=' * 62)
    print('二、阶乘 + 逆元（模 1e9+7）')
    print('=' * 62)
    MOD = 10 ** 9 + 7
    N = 200
    fact, inv_fact = precompute_factorials(N, MOD)
    print('C(10, 3) mod p   =', comb_fact(10, 3, fact, inv_fact, MOD))
    print('C(100, 50) mod p =', comb_fact(100, 50, fact, inv_fact, MOD))
    print('（精确值 mod p    =', math.comb(100, 50) % MOD, '）')
    assert comb_fact(100, 50, fact, inv_fact, MOD) == math.comb(100, 50) % MOD

    print()
    print('验证 inv_fact 递推的正确性（inv_fact[i] * fact[i] ≡ 1）：')
    for i in [0, 1, 5, 50, 200]:
        assert inv_fact[i] * fact[i] % MOD == 1
        print('  i=%3d  inv_fact[i] * fact[i] mod p = %d' % (i, inv_fact[i] * fact[i] % MOD))

    print()
    print('=' * 62)
    print('三、卢卡斯定理（n 很大、p 较小）')
    print('=' * 62)
    n_big = 10 ** 18
    for p in [7, 13, 97, 1009]:
        v = comb_lucas(n_big, 12345, p)
        print('C(10^18, 12345) mod %-5d = %d' % (p, v))
    print()
    print('用小规模的 n 验证 Lucas 与直接取模一致：')

    print()
    print('=' * 62)
    print('四、对拍')
    print('=' * 62)

    # 帕斯卡 vs math.comb（小规模穷举）
    for n in range(0, 60):
        for k in range(0, n + 1):
            assert comb_pascal(n, k) == math.comb(n, k), (n, k)
            assert comb_pascal(n, k) == comb_bruteforce_slow(n, k), (n, k)
    print('帕斯卡递推：n=0..59 的所有 k，与 math.comb 及阶乘暴力完全一致  [OK]')

    # 查表 vs 单点
    table = comb_pascal_table(50)
    for n in range(0, 51):
        for k in range(0, n + 1):
            assert table[n][k] == math.comb(n, k), (n, k)
    print('杨辉三角表：50×50 全表与 math.comb 一致  [OK]')

    # 阶乘逆元 vs math.comb % mod
    MOD2 = 998244353
    fact2, inv_fact2 = precompute_factorials(500, MOD2)
    for n in range(0, 501):
        for k in range(0, n + 1, 7):          # 步进 7 采样，避免 12 万次循环
            got = comb_fact(n, k, fact2, inv_fact2, MOD2)
            assert got == math.comb(n, k) % MOD2, (n, k, got)
    print('阶乘+逆元：n=0..500 采样，与 math.comb 取模结果完全一致  [OK]')

    # 单点版 vs 表版
    for n in range(0, 200):
        k = random.randint(0, n)
        assert comb_fact_single(n, k, MOD2) == comb_fact(n, k, fact2, inv_fact2, MOD2), (n, k)
    print('comb_fact_single：200 组随机 (n,k)，与查表版一致  [OK]')

    # Lucas vs 直接取模（n 较小时两者都能算，可交叉验证）
    for p in [2, 3, 5, 7, 11, 13, 101]:
        for n in range(0, 200):
            for k in range(0, n + 1, 11):
                got = comb_lucas(n, k, p)
                want = math.comb(n, k) % p
                assert got == want, (n, k, p, got, want)
    print('卢卡斯定理：7 个质数模 × n=0..199 采样，与 math.comb 取模结果完全一致  [OK]')

    print()
    print('=' * 62)
    print('五、组合数的性质验证')
    print('=' * 62)
    print('对称性 C(10,3) == C(10,7)：', comb_pascal(10, 3) == comb_pascal(10, 7))
    assert comb_pascal(10, 3) == comb_pascal(10, 7)
    print('C(10,3) 与 C(10,7) =', comb_pascal(10, 3))

    print()
    print('Σ C(n,k) = 2^n：')
    for n in [5, 10, 15, 20]:
        s = sum(comb_pascal(n, k) for k in range(n + 1))
        print('  n=%2d  Σ = %-9d  2^n = %d  %s'
              % (n, s, 2 ** n, 'OK' if s == 2 ** n else 'FAIL'))
        assert s == 2 ** n

    print()
    print('=' * 62)
    print('六、规模对比')
    print('=' * 62)

    print('求 C(2000, 1000) 的精确值：')
    t = time.time()
    v1 = comb_pascal(2000, 1000)
    t1 = time.time() - t
    t = time.time()
    v2 = math.comb(2000, 1000)
    t2 = time.time() - t
    assert v1 == v2
    print('  帕斯卡递推  : %7.2f ms  （%d 位数字）' % (t1 * 1000, len(str(v1))))
    print('  math.comb   : %7.2f ms  （C 实现，快得多）' % (t2 * 1000))

    print()
    print('C(10^18, 10^6) mod 1009（n 天文数字，只能靠 Lucas）：')
    t = time.time()
    v = comb_lucas(10 ** 18, 10 ** 6, 1009)
    print('  结果 = %d，耗时 %.2f ms' % (v, (time.time() - t) * 1000))
    print('  结果为 0 是【正确】的，不是 bug：')
    print('  Lucas 拆成各位后，只要某一层出现 k_i > n_i，整式即为 0。')
    print('  用 n=10^18, k=10^6, p=1009 代入，逐位拆解验证：')

    # 手算拆位，解释为什么是 0
    nn, kk = 10 ** 18, 10 ** 6
    pos = 0
    while nn > 0 or kk > 0:
        ni, ki = nn % 1009, kk % 1009
        flag = '← k_i > n_i，整体为 0' if ki > ni else ''
        if ki > ni or pos < 3:
            print('    第%d位: n_i=%-4d k_i=%-4d %s' % (pos, ni, ki, flag))
        if ki > ni:
            break
        nn //= 1009
        kk //= 1009
        pos += 1
    assert v == 0

    print()
    print('换个能出非零结果的例子，确认 Lucas 确实在工作：')
    v2 = comb_lucas(10 ** 18, 12345, 1009)
    print('  C(10^18, 12345) mod 1009 =', v2, '（非 0）')

    print()
    print('全部演示通过。')
