"""区间 DP 第一篇：矩阵链乘（Matrix Chain Multiplication）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
什么是「区间 DP」
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

普通 DP 的阶段是「第 i 个物品」「容量 j」这类一维下标。
区间 DP 的状态则是一个**区间** dp[i][j]，表示「只考虑第 i..j 个元素这一段」的最优值。

它的递推有一个固定套路：

    1. 边界：长度为 1 的区间 dp[i][i] 通常直接可求（这里是 0，一个矩阵不用乘）。
    2. 阶段：按**区间长度** len 从 2 递增到 n。因为 dp[i][j] 只依赖更短的区间，
       按长度递推能保证依赖已经算好。
    3. 转移：枚举分割点 k ∈ [i, j-1]，把 [i,j] 拆成 [i,k] 和 [k+1,j] 两段，
       用两个子问题的最优值 + 合并代价，更新 dp[i][j]。
    4. 答案：dp[0][n-1]（整个区间）。

复杂度通常 O(n^3)：n^2 个区间 × 每个区间 O(n) 个分割点。
这和背包 DP 的「阶段 = 物品数」是完全不同的组织方式。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
矩阵链乘问题
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

给定 n 个矩阵 A1..An，用数组 p[0..n] 描述它们的维度：
    第 i 个矩阵（0-based）Ai 的形状是 p[i] × p[i+1]
所以**维度数组的长度是 n+1，矩阵个数是 len(p)-1**，这是最容易搞错的地方。

矩阵乘法满足结合律但不满足「代价无关」：
    (A1 * A2) * A3  和  A1 * (A2 * A3)  结果相同，标量乘法次数却可能差几十倍。
问题就是找一种加括号方式，使总标量乘法次数最少。

    状态：dp[i][j] = 计算 Ai..Aj（闭区间，0-based）的最少标量乘法次数
    转移：dp[i][j] = min over k in [i, j-1] of
                    dp[i][k] + dp[k+1][j] + p[i] * p[k+1] * p[j+1]
    其中 p[i]*p[k+1]*p[j+1] 是把 (Ai..Ak) 与 (A(k+1)..Aj) 两个结果矩阵相乘的代价：
    Ai..Ak 的结果是 p[i] × p[k+1]，A(k+1)..Aj 的结果是 p[k+1] × p[j+1]。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
本文件提供什么
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    matrix_chain_order           自底向上区间 DP，返回最小代价          O(n^3)
    matrix_chain_order_with_split 同上，额外返回 split 表用于还原方案
    matrix_chain_recursive       自顶向下记忆化搜索，同一套状态（交叉验证）
    matrix_chain_bruteforce      枚举所有加括号方式 + 栈式求值器，取最小
    all_parenthesizations        生成全部加括号字符串（数量是 Catalan(n-1)）
    parenthesization_cost        **独立的栈式求值器**，按括号结构模拟矩阵相乘，
                                 不用 DP，用来验证还原出的方案真的达到最优
    optimal_parenthesization     还原最优加括号方案，如 ((A1(A2A3))(A4A5))
    matrix_chain_greedy          贪心版（不保证最优），演示「为什么必须用 DP」

对拍策略（不能自证）：
    DP ↔ 记忆化搜索（同状态不同实现）
    DP ↔ 暴力枚举（完全不同范式：枚举 + 栈式求值）
    DP ↔ 还原方案经独立求值器算出的代价
暴力枚举是指数级（Catalan(n-1)），只对 n ≤ 10 的小数据跑。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
三条实测结论（跑演示得到，不照抄教科书）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **加括号方式选错，代价能差好几倍**。CLRS 教材的 6 矩阵用例
   p = [30,35,15,5,10,20,25]，最优加括号 ((A1(A2A3))((A4A5)A6)) 代价 15125，
   而最坏的加括号方式要 58000，是 3.8 倍。矩阵乘法结合律只保证结果相同，
   不保证代价相同——这正是本题存在的意义。

2. **贪心（每步选当前最便宜的合并）不保证最优**。随机找到的反例
   p = [11,27,5,6,36,8]：DP 最优 3893，贪心得到 6210，差 59.5%。
   原因是局部最便宜的合并会改变后续段的维度形状，把便宜的机会挤掉。

3. **记忆化搜索在这里比自底向上慢约 2 倍**（n=60/80/100 实测倍率 2.13/1.89/2.07）。
   通常说「记忆化只算需要的状态」所以更快，但矩阵链乘要求的是整个 [0,n-1]，
   所有 O(n²) 个区间都会被访问到，记忆化省不了状态，反而多付递归调用和
   lru_cache 字典操作的开销。本题应当直接用自底向上 DP。
"""


import random
import time
from functools import lru_cache


def _check_p(p):
    """校验维度数组。p 长度为 n+1，每个维度都必须是正整数。"""
    if p is None or len(p) < 2:
        raise ValueError('p 至少要有两个维度（即至少一个矩阵）')
    if any(not isinstance(x, int) or isinstance(x, bool) or x <= 0 for x in p):
        raise ValueError('所有维度必须是正整数')


# ══════════════════════════════════════════════════════════════
# 一、自底向上区间 DP（主算法）
# ══════════════════════════════════════════════════════════════

def matrix_chain_order(p):
    """返回计算矩阵链 Ai..An 的最少标量乘法次数。

    p 是维度数组，长度 n+1，第 i 个矩阵（0-based）形状为 p[i] × p[i+1]。
    只有一个矩阵时返回 0（不需要乘）。
    """
    cost, _ = matrix_chain_order_with_split(p)
    return cost


def matrix_chain_order_with_split(p):
    """自底向上区间 DP，返回 (最小代价, split 表)。

    split[i][j] 记录使 dp[i][j] 最小的分割点 k，用于还原加括号方案。
    """
    _check_p(p)
    n = len(p) - 1

    # dp[i][j]：只算区间 [i,j]；长度为 1 的区间初值就是 0
    dp = [[0] * n for _ in range(n)]
    split = [[0] * n for _ in range(n)]

    # 按区间长度递推，len=1 已成边界，从 2 开始
    for length in range(2, n + 1):
        for i in range(0, n - length + 1):
            j = i + length - 1
            best = float('inf')
            best_k = i
            for k in range(i, j):
                # 左段结果 p[i] × p[k+1]，右段结果 p[k+1] × p[j+1]
                candidate = dp[i][k] + dp[k + 1][j] + p[i] * p[k + 1] * p[j + 1]
                if candidate < best:
                    best = candidate
                    best_k = k
            dp[i][j] = best
            split[i][j] = best_k

    return dp[0][n - 1], split


# ══════════════════════════════════════════════════════════════
# 二、自顶向下记忆化搜索（交叉验证）
# ══════════════════════════════════════════════════════════════

def matrix_chain_recursive(p):
    """记忆化搜索版：状态定义与转移和 DP 版完全相同，只是换成自顶向下。

    两者算的是同一张表，因此结果必须一致——这是一层交叉验证。
    Python 里递归版通常更慢：函数调用开销 + lru_cache 的字典操作，
    而且本题要求的是整个 [0, n-1]，记忆化并不能跳过任何区间。
    """
    _check_p(p)
    n = len(p) - 1

    @lru_cache(maxsize=None)
    def solve(i, j):
        if i == j:
            return 0
        best = float('inf')
        for k in range(i, j):
            candidate = solve(i, k) + solve(k + 1, j) + p[i] * p[k + 1] * p[j + 1]
            if candidate < best:
                best = candidate
        return best

    return solve(0, n - 1)


# ══════════════════════════════════════════════════════════════
# 三、暴力枚举 + 独立求值器（真正的独立对拍）
# ══════════════════════════════════════════════════════════════

def all_parenthesizations(n):
    """生成 n 个矩阵 A1..An 的全部合法加括号字符串。

    返回 tuple（可缓存），元素如 '(A1(A2A3))'、'((A1A2)A3)'。
    数量是 Catalan(n-1)：n=8 时 429 种，n=10 时 4862 种，
    n=15 时已到 267 万种，所以只适合小规模对拍。
    """
    if not isinstance(n, int) or isinstance(n, bool) or n < 1:
        raise ValueError('n 必须是正整数')
    if n > 12:
        raise ValueError('n > 12 时加括号方案数量爆炸（Catalan(n-1)），拒绝生成')

    @lru_cache(maxsize=None)
    def gen(i, j):
        if i == j:
            return ('A%d' % i,)
        out = []
        for k in range(i, j):
            for left in gen(i, k):
                for right in gen(k + 1, j):
                    out.append('(' + left + right + ')')
        return tuple(out)

    return list(gen(1, n))


def parenthesization_cost(p, expr):
    """独立计算一个加括号表达式的标量乘法次数（栈式求值器，不用 DP）。

    expr 形如 '((A1(A2A3))((A4A5)A6))'，矩阵 Ai 的形状是 p[i-1] × p[i]。

    求值方式：栈里每一项是「同一层括号内的操作数列表」。
        '('  →  压入新的一层
        'A数字' →  把该矩阵的 (行数, 列数) 压入当前层
        ')'  →  当前层恰好应有两项，相乘后把结果 (行数, 列数) 压回父层
    这个函数不参考 dp 表，因此能独立验证 DP 的结果和还原出的方案。
    """
    _check_p(p)
    n = len(p) - 1
    if not expr or not isinstance(expr, str):
        raise ValueError('expr 必须是非空字符串')

    stack = [[]]          # 根层，使得单个矩阵 'A1' 也能统一处理
    total = 0
    i = 0
    while i < len(expr):
        ch = expr[i]
        if ch == '(':
            stack.append([])
            i += 1
        elif ch == 'A':
            j = i + 1
            while j < len(expr) and expr[j].isdigit():
                j += 1
            if j == i + 1:
                raise ValueError('矩阵编号缺失：%r' % expr[i:j + 1])
            idx = int(expr[i + 1:j])
            if idx < 1 or idx > n:
                raise ValueError('矩阵编号 %d 超出 1..%d' % (idx, n))
            stack[-1].append((p[idx - 1], p[idx]))
            i = j
        elif ch == ')':
            if len(stack) <= 1:
                raise ValueError('多余的右括号')
            dims = stack.pop()
            if len(dims) != 2:
                raise ValueError('一个括号内必须恰好两个操作数，实际 %d 个' % len(dims))
            (r1, c1), (r2, c2) = dims
            if c1 != r2:
                raise ValueError('维度不匹配：(%d×%d) * (%d×%d)' % (r1, c1, r2, c2))
            total += r1 * c1 * c2
            stack[-1].append((r1, c2))
            i += 1
        else:
            raise ValueError('非法字符 %r' % ch)

    if len(stack) != 1 or len(stack[0]) != 1:
        raise ValueError('括号未闭合或表达式不完整：%r' % expr)
    return total


def matrix_chain_bruteforce(p):
    """枚举所有加括号方式，返回最小标量乘法次数。

    这是与 DP 完全不同的范式：先生成全部括号化字符串，再用栈式求值器逐个算代价。
    复杂度是 O(Catalan(n-1) * n)，只用于 n ≤ 10 的小数据对拍。
    """
    _check_p(p)
    return min(parenthesization_cost(p, expr)
               for expr in all_parenthesizations(len(p) - 1))


def matrix_chain_worst(p):
    """枚举所有加括号方式，返回最坏（代价最大）的标量乘法次数。

    与 matrix_chain_bruteforce 配合，用来展示「加括号方式选错会有多贵」。
    """
    _check_p(p)
    return max(parenthesization_cost(p, expr)
               for expr in all_parenthesizations(len(p) - 1))


# ══════════════════════════════════════════════════════════════
# 四、还原最优加括号方案
# ══════════════════════════════════════════════════════════════

def optimal_parenthesization(p):
    """返回最优加括号方案字符串，如 '((A1(A2A3))(A4A5))'。

    用 split 表递归还原：split[i][j] 是把 [i,j] 切成 [i,k] 与 [k+1,j] 的那个 k。
    内部下标 0-based，输出时矩阵编号转成 1-based 的 A1..An。
    """
    _check_p(p)
    n = len(p) - 1
    if n == 1:
        return 'A1'

    _, split = matrix_chain_order_with_split(p)

    def build(i, j):
        if i == j:
            return 'A%d' % (i + 1)
        k = split[i][j]
        return '(' + build(i, k) + build(k + 1, j) + ')'

    return build(0, n - 1)


# ══════════════════════════════════════════════════════════════
# 五、贪心版（反例演示，不保证最优）
# ══════════════════════════════════════════════════════════════

def _greedy_detail(p):
    """贪心的逐步版本，返回 (总代价, 每步合并信息)，供演示打印。"""
    n = len(p) - 1
    segs = [[i, i] for i in range(n)]
    total = 0
    steps = []
    while len(segs) > 1:
        best_cost = None
        best_t = 0
        for t in range(len(segs) - 1):
            a, b = segs[t], segs[t + 1]
            cost = p[a[0]] * p[a[1] + 1] * p[b[1] + 1]
            if best_cost is None or cost < best_cost:
                best_cost = cost
                best_t = t
        a, b = segs[best_t], segs[best_t + 1]
        total += best_cost
        steps.append((a, b, best_cost))
        segs[best_t:best_t + 2] = [[a[0], b[1]]]
    return total, steps


def matrix_chain_greedy(p):
    """贪心：每一步在所有可合并的相邻段里，挑「当前相乘代价最小」的一对先合并。

    **不保证全局最优**。局部代价最小的合并可能改变后续段的形状，
    导致总代价反而更高。这个函数只为演示「为什么需要 DP」而存在。
    逐步细节见 _greedy_detail。
    """
    _check_p(p)
    return _greedy_detail(p)[0]


# ══════════════════════════════════════════════════════════════
# 六、演示与对拍
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    random.seed(2026)

    print('=' * 70)
    print('一、经典用例（CLRS 教材）：6 个矩阵')
    print('=' * 70)
    p = [30, 35, 15, 5, 10, 20, 25]
    best = matrix_chain_order(p)
    expr = optimal_parenthesization(p)
    print('维度数组 p =', p)
    print('矩阵链    =', ' '.join('A%d:%dx%d' % (i + 1, p[i], p[i + 1]) for i in range(len(p) - 1)))
    print('最优代价  =', best)
    print('加括号    =', expr)
    print('独立求值器复核 =', parenthesization_cost(p, expr),
          '[OK]' if parenthesization_cost(p, expr) == best else '[FAIL]')
    print('暴力枚举复核   =', matrix_chain_bruteforce(p),
          '[OK]' if matrix_chain_bruteforce(p) == best else '[FAIL]')
    print('最坏加括号代价 =', matrix_chain_worst(p),
          ' 是最优的 %.1f 倍' % (matrix_chain_worst(p) / best))

    print()
    print('=' * 70)
    print('二、三种算法对拍：DP / 记忆化 / 暴力枚举（n ≤ 8）')
    print('=' * 70)
    checked = 0
    for n in range(1, 9):
        for _ in range(4):
            dims = [random.randint(1, 30) for _ in range(n + 1)]
            a1 = matrix_chain_order(dims)
            a2 = matrix_chain_recursive(dims)
            a3 = matrix_chain_bruteforce(dims)
            assert a1 == a2 == a3, (dims, a1, a2, a3)
            expr = optimal_parenthesization(dims)
            assert parenthesization_cost(dims, expr) == a1, (dims, expr)
            checked += 1
    print('共 %d 组随机用例：DP == 记忆化 == 暴力枚举 == 还原方案独立求值  [OK]' % checked)

    print()
    print('=' * 70)
    print('三、为什么贪心不行：找一个贪心失败的例子')
    print('=' * 70)
    found = None
    random.seed(7)
    for _ in range(2000):
        n = random.randint(3, 6)
        dims = [random.randint(2, 40) for _ in range(n + 1)]
        opt = matrix_chain_order(dims)
        greedy = matrix_chain_greedy(dims)
        if greedy > opt:
            found = (dims, opt, greedy)
            break
    if found:
        dims, opt, greedy = found
        detail_total, steps = _greedy_detail(dims)
        assert detail_total == greedy
        print('维度数组 p =', dims)
        print('DP 最优     =', opt)
        print('贪心得到    =', greedy, ' 差 %.1f%%' % ((greedy - opt) / opt * 100))
        print('贪心每步（局部最小的合并）：')
        for a, b, c in steps:
            print('    A%d..A%d * A%d..A%d  当前代价 %d'
                  % (a[0] + 1, a[1] + 1, b[0] + 1, b[1] + 1, c))
        print('→ 局部最优的每一步，加起来并不是全局最优。')
    else:
        print('随机 2000 组里没找到贪心反例（不代表贪心正确，需换维度范围）')

    print()
    print('=' * 70)
    print('四、规模对比：O(n^3) 的耗时增长')
    print('=' * 70)
    for n in [20, 50, 100, 150]:
        dims = [random.randint(5, 100) for _ in range(n + 1)]
        t = time.time()
        cost = matrix_chain_order(dims)
        dt = time.time() - t
        print('  n = %3d  状态数 %7d  分割点尝试 %8d  耗时 %8.1f ms'
              % (n, n * n, n * (n - 1) * (n + 1) // 6, dt * 1000))

    print()
    print('自顶向下记忆化 vs 自底向上 DP（同一批 n=80 数据）：')
    for n in [60, 80, 100]:
        dims = [random.randint(5, 100) for _ in range(n + 1)]
        t = time.time()
        a = matrix_chain_recursive(dims)
        t1 = time.time() - t
        t = time.time()
        b = matrix_chain_order(dims)
        t2 = time.time() - t
        assert a == b
        print('  n = %3d  记忆化 %8.1f ms   自底向上 %8.1f ms   倍率 %.2f'
              % (n, t1 * 1000, t2 * 1000, t1 / t2))

    print()
    print('全部演示通过。')
