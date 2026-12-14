"""最大公约数：辗转相除法、扩展欧几里得、求模逆元

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

一、欧几里得算法（辗转相除）
    核心恒等式：gcd(a, b) = gcd(b, a % b)，边界 gcd(a, 0) = a
    为什么成立？因为 a 和 b 的公约数集合，与 b 和 (a % b) 的公约数集合完全相同。
    记 a = q*b + r（r = a % b），任何同时整除 a、b 的数必整除 r，
    反之同时整除 b、r 的数必整除 a，两边互相包含，所以最大公约数相等。

    时间复杂度 O(log min(a, b))：
    每两步余数至少减半，因为 a % b < a/2 在 b <= a/2 时成立，
    而 b > a/2 时下一步直接 a % b = a - b < a/2。

二、扩展欧几里得
    不仅能求 gcd(a, b)，还能顺带求出一组整数解 (x, y) 满足：
        a*x + b*y = gcd(a, b)        —— 这个等式叫贝祖等式（Bézout's identity）
    推导是「反着推回去」：
        假设已知 b*x1 + (a % b)*y1 = g
        把 a % b = a - (a//b)*b 代进去：
        b*x1 + (a - (a//b)*b)*y1 = g
        a*y1 + b*(x1 - (a//b)*y1) = g
    对比 a*x + b*y = g，得 x = y1，y = x1 - (a//b)*y1。

三、模逆元
    模逆元指满足 a*x ≡ 1 (mod m) 的 x，记作 a^(-1)。
    存在条件：gcd(a, m) = 1（互质），否则无解。
    求法：扩展欧几里得解 a*x + m*y = 1，取 x % m 即为逆元。
    用途：在模意义下做除法（除以 a 等于乘以 a 的逆元），
          组合数取模、CRT 都要用。

时间复杂度均为 O(log min(a, b))。
"""


# ---------------------------------------------------------------- 基础版

def gcd(a, b):
    """辗转相除法求最大公约数（迭代版）

    参数 a、b 允许为负数，返回值恒为非负。
    gcd(a, 0) = |a|，gcd(0, 0) = 0（按约定）。
    """
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def gcd_recursive(a, b):
    """递归版，代码更短，但有递归深度限制（其实深度只有 O(log n)，很安全）"""
    b = abs(b)
    a = abs(a)
    if b == 0:
        return a
    return gcd_recursive(b, a % b)


def lcm(a, b):
    """最小公倍数：a*b // gcd(a,b)

    注意不能直接写 a*b//gcd，a、b 很大时 a*b 会先溢出（C 语言里），
    所以规范写法是先除后乘：a // g * b。Python 大整数无所谓，
    但养成好习惯，移植到 C/Java 时不会踩坑。
    """
    g = gcd(a, b)
    if g == 0:
        return 0
    return abs(a) // g * abs(b)


# ---------------------------------------------------------------- 扩展欧几里得

def ext_gcd(a, b):
    """扩展欧几里得：返回 (g, x, y) 满足 a*x + b*y = g = gcd(a, b)

    迭代版实现，避免递归。用两个变量记录系数，边递推边回代：

        初始：old_r = a, r = b,  old_x = 1, x = 0,  old_y = 0, y = 1
        每轮：q = old_r // r
              old_r, r = r, old_r - q*r
              old_x, x = x, old_x - q*x
              old_y, y = y, old_y - q*y
        结束：old_r 就是 gcd，old_x、old_y 就是对应的系数

    这本质上是把「欧几里得算法的每一步」和「系数矩阵的行变换」同步进行。
    """
    old_r, r = a, b
    old_x, x = 1, 0
    old_y, y = 0, 1

    while r != 0:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_x, x = x, old_x - q * x
        old_y, y = y, old_y - q * y

    # 保证 gcd 非负：a、b 全负或部分负时，old_r 可能是负的
    if old_r < 0:
        old_r, old_x, old_y = -old_r, -old_x, -old_y

    return old_r, old_x, old_y


def ext_gcd_recursive(a, b):
    """递归版扩展欧几里得，把「回代」这一步交给函数返回时自动完成，更好懂

    注意：b 为负数时 a // b 向负无穷取整，回代出来的 gcd 会是负数，
    所以最后统一翻正。迭代版在循环结束后处理同样的问题，两处保持一致。
    """
    if b == 0:
        return (a if a >= 0 else -a), (1 if a >= 0 else -1), 0
    g, x1, y1 = ext_gcd_recursive(b, a % b)
    # 回代：a*x + b*y = g  <=  b*x1 + (a%b)*y1 = g
    x = y1
    y = x1 - (a // b) * y1
    if g < 0:
        g, x, y = -g, -x, -y
    return g, x, y


def mod_inverse(a, m):
    """求 a 在模 m 下的逆元，即满足 a*x ≡ 1 (mod m) 的 x ∈ [0, m)

    不存在时返回 None（当且仅当 gcd(a, m) != 1）。
    """
    if m <= 1:
        return None
    g, x, _ = ext_gcd(a, m)
    if g != 1:
        return None
    return x % m


def mod_inverse_fermat(a, m):
    """用费马小定理求逆元，仅当 m 为质数时可用

    费马小定理：a^(m-1) ≡ 1 (mod m)，所以 a^(-1) ≡ a^(m-2) (mod m)。
    实现上调用内置三参 pow(a, m-2, m)（模幂），和扩展欧几里得复杂度同阶，
    但只有质数模才能用，扩展欧几里得没这个限制。
    """
    if not is_prime_trial(m):
        return None
    if a % m == 0:
        return None
    return pow(a, m - 2, m)


def is_prime_trial(n):
    """试除法判素数，O(sqrt(n))。这里只作为 mod_inverse_fermat 的前置校验用。"""
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0:
        return False
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True


# ---------------------------------------------------------------- 对拍用的朴素实现

def gcd_bruteforce(a, b):
    """暴力求 gcd：从 min(a,b) 往下逐个试除。只用于对拍，复杂度 O(n)。"""
    a, b = abs(a), abs(b)
    if a == 0 and b == 0:
        return 0
    # min(a,b) 为 0 时循环一次都不进，此时 gcd = max(a,b)
    for d in range(min(a, b), 0, -1):
        if a % d == 0 and b % d == 0:
            return d
    return max(a, b)


def lcm_bruteforce(a, b):
    """暴力求 lcm：从 max 开始往上逐个试。只用于对拍。"""
    a, b = abs(a), abs(b)
    if a == 0 or b == 0:
        return 0
    m = max(a, b)
    x = m
    while True:
        if x % a == 0 and x % b == 0:
            return x
        x += m


def mod_inverse_bruteforce(a, m):
    """暴力求逆元：在 [0, m) 里逐个试 a*x % m == 1。只用于对拍。"""
    if m <= 1:
        return None
    for x in range(m):
        if (a * x) % m == 1:
            return x
    return None


# ---------------------------------------------------------------- 演示

if __name__ == '__main__':
    import math
    import random

    print('=' * 60)
    print('一、辗转相除')
    print('=' * 60)
    for a, b in [(12, 18), (100, 75), (17, 5), (0, 7), (0, 0), (-12, 18), (2 ** 60, 3 ** 30)]:
        print('gcd(%s, %s) = %s   （内置 math.gcd = %s）'
              % (a, b, gcd(a, b), math.gcd(a, b)))
        assert gcd(a, b) == math.gcd(a, b)
        assert gcd_recursive(a, b) == math.gcd(a, b)

    print()
    print('lcm(4, 6)   =', lcm(4, 6), '（应为 12）')
    print('lcm(21, 6)  =', lcm(21, 6), '（应为 42）')
    print('lcm(0, 5)   =', lcm(0, 5), '（应为 0）')

    print()
    print('=' * 60)
    print('二、扩展欧几里得：求 a*x + b*y = gcd(a,b)')
    print('=' * 60)
    # 经典教材例子：240*x + 46*y = 2
    for a, b in [(240, 46), (12, 18), (35, 15), (7, 3)]:
        g, x, y = ext_gcd(a, b)
        g2, x2, y2 = ext_gcd_recursive(a, b)
        print('%d * (%d) + %d * (%d) = %d   （gcd = %d）'
              % (a, x, b, y, a * x + b * y, g))
        assert g == math.gcd(a, b) == g2
        assert a * x + b * y == g              # 迭代版真的解出了贝祖等式
        assert a * x2 + b * y2 == g            # 递归版也一样

    print()
    print('240*46 这组的解：g=%d, x=%d, y=%d' % ext_gcd(240, 46))
    print('240*(-9) + 46*47 =', 240 * (-9) + 46 * 47, '（2，验证手算）')

    print()
    print('=' * 60)
    print('三、模逆元')
    print('=' * 60)
    print('3 在模 11 下的逆元 =', mod_inverse(3, 11), '（3*4=12≡1，应为 4）')
    print('7 在模 13 下的逆元 =', mod_inverse(7, 13), '（7*2=14≡1，应为 2）')
    print('3 在模 11 下的逆元（费马）=', mod_inverse_fermat(3, 11), '（应为 4）')
    print('4 在模 8 下的逆元  =', mod_inverse(4, 8), '（gcd(4,8)=4≠1，应为 None）')
    print('10 在模 17 下的逆元 =', mod_inverse(10, 17), '（10*12=120=7*17+1，应为 12）')
    assert mod_inverse(10, 17) == 12

    # 逆元的关键性质：a * a^(-1) ≡ 1
    print()
    print('验证 a * a^(-1) mod m == 1：')
    for a, m in [(3, 11), (10, 17), (12345, 998244353)]:
        inv = mod_inverse(a, m)
        print('  %d * %d mod %d = %d' % (a, inv, m, a * inv % m))
        assert a * inv % m == 1

    print()
    print('用逆元做模意义下的除法（等价于乘逆元）：')
    print('(7 / 3) mod 11 =', 7 * mod_inverse(3, 11) % 11, '（因为 3*6=18≡7，应为 6）')
    assert 7 * mod_inverse(3, 11) % 11 == 6

    print()
    print('=' * 60)
    print('四、对拍：与暴力实现逐一比对')
    print('=' * 60)

    # gcd / lcm 对拍
    random.seed(20260707)
    for _ in range(500):
        a = random.randint(0, 500)
        b = random.randint(0, 500)
        assert gcd(a, b) == gcd_bruteforce(a, b) == math.gcd(a, b)
        assert gcd_recursive(a, b) == gcd(a, b)
        assert lcm(a, b) == lcm_bruteforce(a, b)
    print('gcd / lcm：500 组随机数，三种实现完全一致  [OK]')

    # 扩展欧几里得对拍：只要 a*x+b*y == gcd 且 gcd 正确即通过
    for _ in range(500):
        a = random.randint(-200, 200)
        b = random.randint(-200, 200)
        if a == 0 and b == 0:
            continue
        g, x, y = ext_gcd(a, b)
        g2, x2, y2 = ext_gcd_recursive(a, b)
        assert g == math.gcd(a, b) == g2
        assert a * x + b * y == g
        assert a * x2 + b * y2 == g
    print('扩展欧几里得：500 组随机数，贝祖等式全部成立  [OK]')

    # 模逆元对拍
    for _ in range(500):
        a = random.randint(0, 200)
        m = random.randint(2, 200)
        inv = mod_inverse(a, m)
        inv_bf = mod_inverse_bruteforce(a, m)
        assert inv == inv_bf
        # 费马版本只在质数模上有意义，且要和扩展欧几里得结果一致
        if is_prime_trial(m) and a % m != 0:
            assert mod_inverse_fermat(a, m) == inv
    print('模逆元：500 组随机 (a, m)，扩展欧几里得 == 暴力枚举  [OK]')

    print()
    print('全部演示通过。')
