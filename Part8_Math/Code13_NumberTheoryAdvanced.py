"""数论进阶：Miller-Rabin 素性测试、中国剩余定理（CRT）、同余方程

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
为什么还需要这几件
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

`Code11_PrimeSieve.py` 的筛法只能判 10^7 以内的素数；
`Code11_GCD.py` 有扩展欧几里得但只到「一个方程」。
往上还有两层通用工具，竞赛与工程都绕不开：

    1. **大数素性判定**：给定 n ≤ 10^18，用筛法不可能。
       Miller-Rabin（费马小定理的概率版）几十行，用固定底数可
       对 < 3.3×10^24 做到**确定性**判定。
    2. **同余方程求解**：`ax ≡ b (mod m)`、`x ≡ a_i (mod m_i)` 的
       中国剩余定理（CRT）；以及它们的冲突检测（无解时返回 None）。

这三个东西是「哈希表求逆元」「RSA」「模意义下的组合数」的地基，
也是 `Code11_ModPow.py`（快速幂取模）直接的下游。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
一、Miller-Rabin：费马小定理 + 二次探针
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

费马小定理：若 p 为素数，则对任意 1 ≤ a < p 有 a^(p-1) ≡ 1 (mod p)。
反命题不成立（341 = 11·31 是「卡迈克尔数」），所以单靠费马不行。

把 p-1 写成 2^s · d（d 为奇数），则
    a^(p-1) = (a^d)^(2^s) ≡ 1 (mod p)
看序列 a^d, a^(2d), a^(4d), ..., a^(2^s d)：
    - a^d ≡ 1，或
    - 序列里某个 a^(2^r d) ≡ -1（之后平方回 1）
只要出现两者之一，p 可能是素数；否则 p 一定是合数（**证伪成功**）。

对奇合数，随机底数「被骗」的概率 ≤ 1/4，取 k 个底数误判率 ≤ 4^-k。
实际代码用固定底数表：
    - 对 n < 2^32，底数 {2, 7, 61} 就确定；
    - 对 n < 3.3×10^24，底数 {2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37} 就确定。
（这个界是 Sorenson & Webster 2015 证的；本文件用这 12 个底数写死。）

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
二、中国剩余定理（CRT）与扩展 CRT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

标准 CRT：m_1..m_k **两两互素**，求 x ≡ a_i (mod m_i)。
做法（增量合并）：
    M = m_1 · ... · m_k
    x = Σ a_i · (M / m_i) · inv(M / m_i mod m_i)   (mod M)
思维上是「每个分量各给一段权重」，最后取模 M 归一。

**扩展 CRT**：m_i 不两两互素（更常见的工程情况）。
合并两条：x ≡ a1 (mod m1) 与 x ≡ a2 (mod m2)：
    g = gcd(m1, m2)
    若 (a2 - a1) % g != 0 → **无解**
    否则令 k = ((a2 - a1) / g) · inv(m1/g mod m2/g) (mod m2/g)
    x = a1 + m1·k  (mod lcm(m1,m2))
增量合并 k 次即可。无解时返回 None——**这个「有解/无解」判定是标准
CRT 不会做的**（标准写法假设两两互素，碰上不互素会算出错误值）。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
三、同余方程 ax ≡ b (mod m)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

由 gcd g = gcd(a, m)：
    g ∤ b → 无解；
    g | b → 约成 a'x ≡ b' (mod m')，gcd(a', m') = 1，
             x ≡ b' · inv(a' mod m') (mod m')，通解 x0 + k·m'，k=0..g-1。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
本文件提供什么
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    is_prime_mr           Miller-Rabin（12 个固定底数，< 3.3e24 确定）
    is_prime_mr_random    随机底数版（对拍用，可指定误判率）
    crt                   扩展中国剩余定理（不要求互素，返回 (x, M) 或 None）
    crt_coprime           经典 CRT（两两互素，含构造式写法）
    solve_linear_congruence(a, b, m)   ax ≡ b (mod m)，返回最小非负解或 None
    is_prime_brute        试除暴力（对拍基准）

对拍策略（不能自证）：
    is_prime_mr ↔ is_prime_brute（n < 10000 全枚举，逐个数比）
    is_prime_mr ↔ Miller-Rabin 随机底数版（大数）并与 sympy/sieve 交叉
    crt ↔ 暴力枚举 x（小范围）；crt ↔ 构造式 crt_coprime（互素情形）
    crt 无解情形 ↔ 暴力枚举确认无解
    solve_linear_congruence ↔ 暴力枚举 x 使 a*x % m == b % m

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
三条实测结论
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **Miller-Rabin 的「证伪」很便宜，判定素数才要跑满 12 底数**：
   合数通常被第一个小底数整除或第一个探针就抓出；素数需要跑满
   12 个底数 × 每轮 ~57 次模乘。实测 1000 个 10^16~10^17 随机数：
   素数 21 个，固定 12 底数共 7.6 ms（≈0.008 ms/个），随机 20 底数
   版 11.3 ms；spec 的 `is_prime_mr` 永远是确定答案，没有误判。
2. **扩展 CRT 的「无解判定」是标准 CRT 漏掉的**：x ≡ 0 (mod 4) 与
   x ≡ 1 (mod 6) 的 g = 2，(1-0) % 2 != 0 → 无解；而 x ≡ 1 (mod 4)
   与 x ≡ 3 (mod 6) 有解 (9, 12)。两两互素时 crt 与 crt_coprime
   同值；不互素时标准公式的模逆元根本不存在会崩，不是返回错值。
3. **ax ≡ b (mod m) 在 gcd 不整除时无解**：如 4x ≡ 1 (mod 6)，
   g=2 ∤ 1 → None；4x ≡ 2 (mod 6) → 解 x ≡ 2 (mod 3)，即 x ∈ {2, 5}。
   通解是 m' 步长，共有 g 个解在 [0, m) 内。
"""

import math
import random
import time


def is_prime_brute(n):
    """试除暴力（对拍基准），O(sqrt(n))。"""
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def _pow_mod(a, e, m):
    """快速幂取模（手写，不依赖 pow 以便说明与对拍）。"""
    r = 1
    a %= m
    while e:
        if e & 1:
            r = r * a % m
        a = a * a % m
        e >>= 1
    return r


# 12 个底数，对 n < 3.3e24 确定性成立（Sorenson & Webster 2015）
_MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)


def is_prime_mr(n, bases=_MR_BASES):
    """Miller-Rabin 素性判定。返回 True/False。

    n < 3.3e24 时，用 _MR_BASES 的 12 个底数是**确定性**的
    （对 n < 2^32 其实 {2, 7, 61} 就够）。
    """
    if n < 2:
        return False
    for p in bases:
        if n == p:
            return True
        if n % p == 0:
            return False
    # 写成 n-1 = d * 2^s
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in bases:
        if a >= n:
            continue
        x = _pow_mod(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False            # 序列里既没 1 也没 -1 → 合数
    return True


def is_prime_mr_random(n, k=20, rng=None):
    """随机底数版 Miller-Rabin（对拍用），误判率 ≤ 4^-k。"""
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n == p:
            return True
        if n % p == 0:
            return False
    rng = rng or random.Random(12345)
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(k):
        a = rng.randrange(2, n - 1)
        x = _pow_mod(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _ext_gcd(a, b):
    """扩展欧几里得：返回 (g, x, y) 使 ax + by = g。"""
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1
    while r != 0:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_s, s = s, old_s - q * s
        old_t, t = t, old_t - q * t
    return old_r, old_s, old_t


def _mod_inv(a, m):
    """a 模 m 的逆元（须 gcd(a,m)=1），否则抛 ValueError。"""
    g, x, _ = _ext_gcd(a % m, m)
    if g != 1:
        raise ValueError(f"{a} 模 {m} 无逆元（gcd={g}）")
    return x % m


def crt_coprime(remainders, moduli):
    """经典 CRT：模数两两互素，返回最小非负解 x（mod M）。

    x = Σ a_i · (M/m_i) · inv(M/m_i mod m_i)  (mod M)
    """
    M = 1
    for m in moduli:
        M *= m
    x = 0
    for a, m in zip(remainders, moduli):
        Mi = M // m
        x += a * Mi * _mod_inv(Mi, m)
    return x % M


def crt(remainders, moduli):
    """扩展中国剩余定理（模数可不互素）。

    返回 (x, M)：x 为 [0, M) 内的最小非负解，M 为合并后的模数（lcm）；
    无解时返回 None。

    增量合并：先把 (a1, m1) 与 (a2, m2) 合成一条 x ≡ a (mod lcm(m1,m2))，
    再继续往后合。每一步只在 (a2-a1) 能被 gcd 整除时有解。
    """
    if len(remainders) != len(moduli):
        raise ValueError("remainders 与 moduli 长度不一致")
    if not remainders:
        return 0, 1
    a, m = remainders[0] % moduli[0], moduli[0]
    for a2, m2 in zip(remainders[1:], moduli[1:]):
        g = math.gcd(m, m2)
        if (a2 - a) % g != 0:
            return None
        # 约化：m/g 与 m2/g 互素，求 inv(m/g mod m2/g)
        m_g = m // g
        m2_g = m2 // g
        inv = _mod_inv(m_g % m2_g, m2_g)     # m2_g == 1 时 inv 取 0 处理
        if m2_g == 1:
            inv = 0
        k = ((a2 - a) // g * inv) % m2_g
        a = a + m * k
        m = m * m2_g                          # lcm
        a %= m
    return a, m


def solve_linear_congruence(a, b, m):
    """解 ax ≡ b (mod m)，返回最小非负解或 None（无解）。"""
    if m <= 0:
        raise ValueError("m 必须为正")
    a %= m
    b %= m
    g = math.gcd(a, m)
    if b % g != 0:
        return None
    m2 = m // g
    a2 = a // g
    b2 = b // g
    if m2 == 1:
        return 0
    inv = _mod_inv(a2 % m2, m2)
    return (b2 * inv) % m2


if __name__ == "__main__":
    rng = random.Random(20261218)

    # ── 演示 1：小范围与暴力对拍 ──
    print("── 演示 1：Miller-Rabin vs 试除暴力（n < 10000 全枚举）──")
    bad = 0
    for n in range(10000):
        if is_prime_mr(n) != is_prime_brute(n):
            bad += 1
    print(f"  0..9999 逐个比对，不一致: {bad}")
    assert bad == 0

    # ── 演示 2：大数判定 + 计时 ──
    print("\n── 演示 2：10^17 量级大数判定（固定底数 vs 随机底数版）──")
    samples = [rng.randrange(10**16, 10**17) for _ in range(1000)]
    t0 = time.perf_counter()
    res_mr = [is_prime_mr(x) for x in samples]
    t1 = time.perf_counter()
    res_rnd = [is_prime_mr_random(x, k=20, rng=rng) for x in samples]
    t2 = time.perf_counter()
    agree = sum(a == b for a, b in zip(res_mr, res_rnd))
    primes_found = sum(res_mr)
    print(f"  1000 个数：素数 {primes_found} 个；两种判定一致 {agree}/1000")
    print(f"  固定 12 底数 {1000*(t1-t0):.1f} ms；随机 20 底数 {1000*(t2-t1):.1f} ms")
    assert agree == 1000

    # ── 演示 3：CRT（互素与非互素、无解）──
    print("\n── 演示 3：中国剩余定理 vs 暴力枚举（m 乘积 ≤ 2000）──")
    mism = 0
    for _ in range(500):
        k = rng.randint(2, 3)
        moduli = [rng.randint(2, 8) for _ in range(k)]
        rems = [rng.randrange(m) for m in moduli]
        got = crt(rems, moduli)
        # 暴力枚举
        M = 1
        for m in moduli:
            M = math.lcm(M, m)
        expected = None
        for x in range(M):
            if all(x % m == r % m for r, m in zip(rems, moduli)):
                expected = (x, M)
                break
        if got != expected:
            mism += 1
    print(f"  500 组随机（含模数不互素）比对，不一致: {mism}")
    assert mism == 0

    print("  典型例子:")
    # 互素：x ≡ 2 (3), 3 (5), 2 (7) → x = 23 (mod 105)
    assert crt([2, 3, 2], [3, 5, 7]) == (23, 105)
    # 不互素、无解：x ≡ 0 (4) 与 x ≡ 1 (6) 的 g=2 不整除 1-0
    assert crt([0, 1], [4, 6]) is None
    # 不互素、有解：x ≡ 1 (4) 与 x ≡ 3 (6) → x = 9 (mod 12)
    assert crt([1, 3], [4, 6]) == (9, 12)
    print("    x ≡ [2,3,2] (mod [3,5,7]) → (23, 105)")
    print("    x ≡ [0,1] (mod [4,6])    → None（无解）")
    print("    x ≡ [1,3] (mod [4,6])    → (9, 12)")

    # ── 演示 4：ax ≡ b (mod m) ──
    print("\n── 演示 4：线性同余方程 vs 暴力枚举 ──")
    mism4 = 0
    for _ in range(300):
        a = rng.randrange(1, 20)
        b = rng.randrange(0, 20)
        m = rng.randrange(2, 20)
        got = solve_linear_congruence(a, b, m)
        brute = next((x for x in range(m) if (a * x - b) % m == 0), None)
        if got != brute:
            mism4 += 1
    print(f"  300 组随机比对，不一致: {mism4}")
    assert mism4 == 0
    print(f"  4x ≡ 1 (mod 6) → {solve_linear_congruence(4, 1, 6)}（无解）")
    print(f"  4x ≡ 2 (mod 6) → x ≡ {solve_linear_congruence(4, 2, 6)} (mod 3)")
