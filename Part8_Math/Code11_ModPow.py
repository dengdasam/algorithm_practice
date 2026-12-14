"""快速幂与快速幂取模：二进制拆分、矩阵快速幂、斐波那契

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

说明：本仓库根目录已有一个 getPower.py 实现了「快速幂」，
      但它【不带取模】，也没有 __main__ 保护，且只在 k**N 不溢出时可用。
      本文件把它补全为完整的、可用于竞赛/工程的版本，并给出对拍。

一、核心思想：二进制拆分
    要把 a^n 算出来，朴素做法是乘 n 次，O(n)。
    快速幂利用指数 n 的二进制表示，把 n 拆成若干个 2 的幂之和：
        n = b_k * 2^k + ... + b_1 * 2 + b_0        （b_i ∈ {0,1}）
    于是
        a^n = a^(b_k*2^k) * ... * a^(b_0)
    而 a^(2^i) 可以由 a^(2^(i-1)) 平方得到（底数不断自乘）。

    算法：
        res = 1
        while n > 0:
            if n & 1:  res *= base        # 这一位是 1，累乘进答案
            base *= base                  # 底数平方，对应指数左移一位
            n >>= 1
    循环次数 = n 的二进制位数 = O(log n)。

二、快速幂取模
    每一步乘法后都对 m 取模。利用同余性质：
        (a * b) mod m = ((a mod m) * (b mod m)) mod m
    这样中间结果永远不超过 m^2，不会溢出（C/Java 里 m < 2^31 时 m*m 仍在 long 范围内，
    更保险可以用 Python 的任意精度整数或 C 的 __int128）。

    注意：Python 的 pow(a, n) 是内置函数已经是快速幂，
          pow(a, n, m) 也是内置的快速幂取模。本文件是为了展示原理，
          所以仍然手写实现，并与内置函数对拍。

三、矩阵快速幂
    把「数」换成「矩阵」，「乘法」换成「矩阵乘」，算法完全一样。
    用途：线性递推的加速。例如斐波那契：
        [F(n+1)]   [1 1]^n   [F(1)]
        [F(n)  ] = [1 0]   * [F(0)]
    于是求 F(n) 从 O(n) 变成 O(log n)，每次矩阵乘法是 2x2 所以是 O(8 log n)。

四、注意事项
    - 指数为 0 时结果是 1（含 0^0，按约定为 1，和 Python 的 pow(0,0) 一致）
    - 取模时底数可能为负，要先规整到 [0, m)
    - m = 1 时任何数取模都是 0，要单独处理，否则结果会是 1（错）
"""


# ---------------------------------------------------------------- 一、快速幂（不取模）

def power(base, exp):
    """快速幂 base^exp，O(log exp)。exp 必须为非负整数。

    负数指数这里不支持：那属于模逆元的范畴（见 Code11_GCD.py 的 mod_inverse）。
    """
    if exp < 0:
        raise ValueError('exp 必须为非负整数')
    result = 1
    while exp > 0:
        if exp & 1:
            result *= base
        base *= base
        exp >>= 1
    return result


def power_recursive(base, exp):
    """递归版快速幂，展示「分治」视角

        a^n = (a^(n/2))^2            n 为偶数
        a^n = (a^((n-1)/2))^2 * a    n 为奇数
    """
    if exp == 0:
        return 1
    half = power_recursive(base, exp >> 1)
    if exp & 1:
        return half * half * base
    return half * half


# ---------------------------------------------------------------- 二、快速幂取模

def power_mod(base, exp, mod):
    """快速幂取模 base^exp % mod，O(log exp)

    边界：
      mod == 1  → 恒为 0（任何数 mod 1 都是 0；若不特判，res 初值 1 会导致返回 1）
      exp == 0  → 1 % mod
      负数底数  → 先规整到 [0, mod)
    """
    if mod == 1:
        return 0
    if exp < 0:
        raise ValueError('exp 必须为非负整数')
    base %= mod
    result = 1 % mod
    while exp > 0:
        if exp & 1:
            result = result * base % mod
        base = base * base % mod
        exp >>= 1
    return result


def power_mod_naive(base, exp, mod):
    """朴素累乘取模，O(exp)。只用于对拍（exp 小时可用）。"""
    if mod == 1:
        return 0
    result = 1 % mod
    base %= mod
    for _ in range(exp):
        result = result * base % mod
    return result


# ---------------------------------------------------------------- 三、矩阵快速幂

def mat_mul(a, b, mod=None):
    """矩阵乘法。mod 为 None 表示不取模。"""
    n, k, m = len(a), len(b), len(b[0])
    res = [[0] * m for _ in range(n)]
    for i in range(n):
        ri = res[i]
        ai = a[i]
        for t in range(k):
            v = ai[t]
            if v == 0:
                continue                 # 稀疏矩阵时跳过，纯属常数优化
            bt = b[t]
            for j in range(m):
                ri[j] += v * bt[j]
        if mod is not None:
            for j in range(m):
                ri[j] %= mod
    return res


def mat_pow(mat, exp, mod=None):
    """矩阵快速幂，O(n^3 log exp)。exp 为 0 时返回单位矩阵。"""
    n = len(mat)
    result = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    base = [row[:] for row in mat]
    while exp > 0:
        if exp & 1:
            result = mat_mul(result, base, mod)
        exp >>= 1
        if exp:                          # 最后一步不用再平方，省一次乘法
            base = mat_mul(base, base, mod)
    return result


def fib_matrix(n, mod=None):
    """用矩阵快速幂求第 n 个斐波那契数（F(0)=0, F(1)=1）"""
    if n == 0:
        return 0
    m = [[1, 1], [1, 0]]
    p = mat_pow(m, n, mod)
    # [F(n+1), F(n)]^T = [[1,1],[1,0]]^n * [F(1), F(0)]^T = [[1,1],[1,0]]^n * [1,0]^T
    # 所以 F(n) = p[1][0] * 1 + p[1][1] * 0 = p[1][0]
    return p[1][0]


def fib_naive(n, mod=None):
    """朴素递推求斐波那契，O(n)。用于对拍。"""
    a, b = 0, 1
    for _ in range(n):
        if mod is None:
            a, b = b, a + b
        else:
            a, b = b, (a + b) % mod
    return a


# ---------------------------------------------------------------- 四、应用示例

def euler_phi(n):
    """欧拉函数 φ(n)：1..n 中与 n 互质的数的个数，O(sqrt(n))

    算法：φ(n) = n * Π(1 - 1/p)，遍历 n 的每个不同质因数 p 即可。
    用途：欧拉降幂 a^b mod m = a^((b mod φ(m)) + φ(m)) mod m，
          当且仅当 b >= φ(m) 时成立——这个前提很容易被漏掉。
    """
    if n <= 0:
        return 0
    result = n
    p = 2
    x = n
    while p * p <= x:
        if x % p == 0:
            result -= result // p
            while x % p == 0:
                x //= p
        p += 1
    if x > 1:
        result -= result // x
    return result


# ---------------------------------------------------------------- 演示

if __name__ == '__main__':
    import time

    print('=' * 62)
    print('一、快速幂（不取模）')
    print('=' * 62)
    print('2^10   =', power(2, 10), '（应为 1024）')
    print('5^7    =', power(5, 7), '（应为 78125）')
    print('3^0    =', power(3, 0), '（应为 1）')
    print('0^0    =', power(0, 0), '（约定为 1）')
    print('2^100  =', power(2, 100))
    assert power(2, 10) == 1024
    assert power(5, 7) == 78125
    assert power(3, 0) == 1
    assert power(2, 100) == 2 ** 100
    assert power_recursive(2, 100) == 2 ** 100

    print()
    print('为什么快？朴素做法要乘 n 次，快速幂只乘 log2(n) 次：')
    print('  2^1000000 朴素要 100 万次乘法；快速幂只要约 20 次循环的平方运算。')

    print()
    print('=' * 62)
    print('二、快速幂取模')
    print('=' * 62)
    print('2^10 mod 1000      =', power_mod(2, 10, 1000), '（1024 % 1000 = 24）')
    print('3^200 mod 1000000007 =', power_mod(3, 200, 10 ** 9 + 7))
    print('与内置 pow(3,200,1e9+7) =', pow(3, 200, 10 ** 9 + 7))
    assert power_mod(3, 200, 10 ** 9 + 7) == pow(3, 200, 10 ** 9 + 7)
    assert power_mod(2, 10, 1000) == 24

    print()
    print('边界检查：')
    print('  power_mod(5, 3, 1)  =', power_mod(5, 3, 1), '（mod=1 恒为 0）')
    print('  power_mod(5, 0, 7)  =', power_mod(5, 0, 7), '（应为 1）')
    print('  power_mod(0, 0, 7)  =', power_mod(0, 0, 7), '（约定为 1）')
    print('  power_mod(-3, 3, 7) =', power_mod(-3, 3, 7), '（(-3)^3=-27, -27 % 7 = 1）')
    assert power_mod(5, 3, 1) == 0
    assert power_mod(5, 0, 7) == 1
    assert power_mod(0, 0, 7) == 1
    assert power_mod(-3, 3, 7) == pow(-3, 3, 7) == 1

    print()
    print('=' * 62)
    print('三、矩阵快速幂：斐波那契从 O(n) 降到 O(log n)')
    print('=' * 62)
    print('F(0..10) 用矩阵算：', [fib_matrix(i) for i in range(11)])
    print('F(0..10) 用递推算：', [fib_naive(i) for i in range(11)])
    assert [fib_matrix(i) for i in range(11)] == [fib_naive(i) for i in range(11)]

    print()
    print('F(100) =', fib_matrix(100))
    print('（标准答案 354224848179261915075）')
    assert fib_matrix(100) == 354224848179261915075

    print()
    print('F(10^6) mod 1e9+7 =', fib_matrix(10 ** 6, 10 ** 9 + 7))
    print('递推法同值        =', fib_naive(10 ** 6, 10 ** 9 + 7))
    assert fib_matrix(10 ** 6, 10 ** 9 + 7) == fib_naive(10 ** 6, 10 ** 9 + 7)

    print()
    print('=' * 62)
    print('四、对拍')
    print('=' * 62)

    # 快速幂 vs 内置 **
    for b in range(-5, 6):
        for e in range(0, 30):
            assert power(b, e) == b ** e, (b, e)
            assert power_recursive(b, e) == b ** e, (b, e)
    print('快速幂：底数 -5..5 × 指数 0..29，与内置 ** 完全一致  [OK]')

    # 快速幂取模 vs 内置 pow(a,n,m)
    import random
    random.seed(20260707)
    for _ in range(2000):
        b = random.randint(-10 ** 6, 10 ** 6)
        e = random.randint(0, 10 ** 6)
        m = random.randint(1, 10 ** 9 + 7)
        assert power_mod(b, e, m) == pow(b, e, m), (b, e, m)
    print('快速幂取模：2000 组随机 (b, e, m)，与内置 pow(b,e,m) 完全一致  [OK]')

    # 快速幂取模 vs 朴素累乘（小指数）
    for b in range(-10, 11):
        for e in range(0, 40):
            for m in range(1, 15):
                assert power_mod(b, e, m) == power_mod_naive(b, e, m), (b, e, m)
    print('快速幂取模：小规模穷举，与朴素累乘完全一致  [OK]')

    # 斐波那契：矩阵 vs 递推
    for n in range(0, 200):
        assert fib_matrix(n) == fib_naive(n), n
    for n in range(0, 200):
        m = 97
        assert fib_matrix(n, m) == fib_naive(n, m), n
    print('斐波那契：n = 0..199，矩阵法 == 递推法（含取模）  [OK]')

    print()
    print('=' * 62)
    print('五、规模对比：朴素累乘 vs 快速幂（指数 10^6）')
    print('=' * 62)
    MOD = 10 ** 9 + 7
    e = 10 ** 6

    t = time.time()
    power_mod_naive(7, e, MOD)
    t_naive = time.time() - t

    t = time.time()
    power_mod(7, e, MOD)
    t_fast = time.time() - t

    print('朴素累乘（%d 次乘法）: %8.2f ms' % (e, t_naive * 1000))
    print('快速幂  （约 %d 次循环）: %8.4f ms' % (e.bit_length(), t_fast * 1000))
    print('加速比约 %.0f 倍' % (t_naive / t_fast))

    print()
    print('斐波那契 F(10^6)：')
    t = time.time()
    fib_naive(10 ** 5, MOD)
    t_naive = time.time() - t
    t = time.time()
    fib_matrix(10 ** 5, MOD)
    t_mat = time.time() - t
    print('  递推 O(n) 算 1e5 项    : %8.2f ms' % (t_naive * 1000))
    print('  矩阵 O(log n) 算 1e5 项: %8.2f ms' % (t_mat * 1000))
    print('  注意：此规模下矩阵法常数大，不一定更快；')
    print('        n 到 1e18 时递推法根本跑不完，矩阵法毫秒级出结果——')
    print('        这才是矩阵快速幂真正的用武之地。')
    print('  F(10^18) mod 1e9+7 =', fib_matrix(10 ** 18, MOD))

    print()
    print('=' * 62)
    print('六、附：欧拉函数与欧拉降幂')
    print('=' * 62)
    print('φ(1..10) =', [euler_phi(i) for i in range(1, 11)])
    assert [euler_phi(i) for i in range(1, 11)] == [1, 1, 2, 2, 4, 2, 6, 4, 6, 4]
    print('φ(100) =', euler_phi(100), '（应为 40）')
    assert euler_phi(100) == 40

    print()
    print('欧拉降幂：a^b mod m = a^((b mod φ(m)) + φ(m)) mod m，前提是 b >= φ(m)')
    print('（漏掉这个前提就会算错，所以这里先验证前提再降幂）')
    print()
    # 用一个 b 远超 φ(m) 的例子，确保前提成立
    a, b, m = 3, 10 ** 9, 1000
    phi_m = euler_phi(m)
    print('  a=%d, b=%d(=10^9), m=%d, φ(m)=%d，b >> φ(m) 前提成立' % (a, b, m, phi_m))

    exact = pow(a, b, m)                              # Python 内置直接能算
    reduced_exp = (b % phi_m) + phi_m
    reduced = pow(a, reduced_exp, m)                  # 降幂后指数从 10^9 降到 < 2φ(m)
    print('  直接算   pow(%d, %d, %d)          = %d' % (a, b, m, exact))
    print('  降幂后   pow(%d, %d, %d) = %d' % (a, reduced_exp, m, reduced))
    print('  指数规模：10^9  →  %d' % reduced_exp)
    assert exact == reduced

    print()
    print('  再验证一组：a=7, b=10^18, m=998244353')
    a, b, m = 7, 10 ** 18, 998244353
    phi_m = euler_phi(m)
    assert pow(a, b, m) == pow(a, (b % phi_m) + phi_m, m)
    print('  b=10^18 与降幂后结果一致  [OK]')

    print()
    print('全部演示通过。')
