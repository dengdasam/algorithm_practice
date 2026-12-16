"""区间 DP 第二篇：石子合并（Stone Merge）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
石子合并问题
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

有 n 堆石子排成一排，第 i 堆有 stones[i] 颗。每次可以选**相邻的两堆**合并成
一堆，合并的代价是这两堆石子之和（新堆的石子数也是这个和）。反复合并直到只剩
一堆，求总代价的最小值（和最大值）。

    状态：dp[i][j] = 把区间 [i, j] 内的石子合并成一堆的最小代价
    边界：dp[i][i] = 0（一堆不用合并）
    转移：dp[i][j] = min over k in [i, j-1] of
                      dp[i][k] + dp[k+1][j] + sum(i..j)
    其中 sum(i..j) 是区间石子总数（前缀和 O(1) 取）——**不管 k 怎么切，
    最后一步合并的总代价都是这一整段的和**，所以这一项与 k 无关，放在 min 外面。

    答案：dp[0][n-1]

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
和矩阵链乘放在一起看：同一副骨架，三处不同
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

矩阵链乘和石子合并都是区间 DP 的经典入门（本篇与 Code14 共用同一个递推骨架），
但细看有三处值得并排比较：

    对比项            矩阵链乘（Code14）          石子合并（本文件）
    ───────────────  ──────────────────────────  ──────────────────────────
    状态 dp[i][j]    算 Ai..Aj 的最少乘法次数    合并 i..j 堆石子的最少代价
    合并代价项        p[i]*p[k+1]*p[j+1]           sum(i..j)  ← 与 k 无关
    代价是否依赖 k    依赖（不同切法结果矩阵形状不同）  不依赖（最后一步总和固定）
    k 的枚举范围      i..j-1                        i..j-1（相同）
    复杂度            O(n^2) 状态 × O(n) 分割点     O(n^2) 状态 × O(n) 分割点
    经典优化          无（一般情形下）              四边形不等式 → O(n^2)
    典型变形          无                            环形石子合并（破环成链）

最容易写错的两处：

1. **代价项是 sum(i..j)，不是 prefix[j] - prefix[k] 或别的什么**。
   这一步是把「合并好的左堆 [i,k]」和「合并好的右堆 [k+1,j]」合在一起，
   总代价 = 左堆石子数 + 右堆石子数 = sum(i..j)。写成 prefix[j] - prefix[k]
   只是右半段的和，漏掉了左半段，会得到偏小的错误答案。
   更直接的理解：最后一步的代价固定，所以可以直接移到 min 外面；
   矩阵链乘没有这个性质（乘法代价随 k 变），这是两者最大的区别。

2. **边界 dp[i][i] = 0**。单堆不需要合并。很多实现错把 dp 初始化为
   大值然后 dp[i][i] = stones[i]，那是「代价 = 堆数」一类问题的写法。
   本题 2 堆合并的代价是 stones[i]+stones[i+1]，所以 dp[i][i+1] 应该是
   这个和；dp[i][i] = 0 才能让长度 2 的区间递推正确。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
环形石子合并（破环成链）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

把石子排成一个环，任意相邻两堆可以合并（包括第 n 堆和第 1 堆）。
因为环上「最后剩下的一堆」可能来自任意一段连续区间，做法是把序列复制一遍
接在末尾，变成长度 2n-1 的链，然后对每个起始位置 s ∈ [0, n-1] 取
dp[s][s+n-1]，答案 = min（或 max）over s。

    dp 只需算到长度 n（因为区间长度超过 n 没有意义），复杂度仍是 O(n^3)，
    只是 n 变 2n、常数变大；长度上限仍是 n 而不是 2n，所以不是 8 倍。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
四边形不等式优化（把 O(n^3) 降到 O(n^2)）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

石子合并的代价函数 w(i, j) = sum(i..j) 满足「四边形不等式」：

    w(a, c) + w(b, d) <= w(a, d) + w(b, c)   （a <= b <= c <= d）

这保证最优分割点单调：opt[i][j-1] <= opt[i][j] <= opt[i+1][j]。
于是枚举 k 时只需从 opt[i][j-1] 枚举到 opt[i+1][j]，均摊 O(1) 个，
总复杂度 O(n^2)（Knuth 优化）。本篇给出实现并实测对比，验证两条：

    1. 四边形不等式优化的正确性（与 O(n^3) 版本随机对拍）
    2. 实测加速比：n=30 约 1.8 倍，n=150 约 7.6 倍，n=500 约 27 倍

注意：Knuth 优化**只对 w 满足四边形不等式的区间 DP 有效**，矩阵链乘的
代价项 p[i]*p[k+1]*p[j+1] 不满足，不能套用。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
本文件提供什么
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    stone_merge_min             自底向上区间 DP，最小代价            O(n^3)
    stone_merge_max             同上，最大代价                        O(n^3)
    stone_merge_min_with_split  额外返回 split 表
    stone_merge_min_recursive   自顶向下记忆化（交叉验证）
    stone_merge_bruteforce      枚举所有合并顺序（每步选相邻对合并）  Catalan 级
    stone_merge_min_knuth       Knuth 优化版，O(n^2)
    stone_merge_circular_min    环形石子合并（破环成链）              O(n^3)
    stone_merge_circular_max    环形石子合并（最大）
    stone_merge_circular_bruteforce  环形暴力（n<=7），独立对拍
    min_merge_steps             合并次数（恒为 n-1）—— 与「代价」对照用
    all_merge_orders            枚举所有合并执行顺序（数量 (n-1)!），供暴力对拍
    optimal_merge_plan          split 表还原最优合并方案
    plan_cost                   按给定方案独立算代价（不碰 dp 表）

对拍策略（不能自证）：
    DP ↔ 记忆化搜索（同状态不同实现）
    DP ↔ 暴力枚举合并顺序（完全不同范式：模拟相邻两堆合并）
    DP ↔ 还原方案 + 独立代价计算
    Knuth 优化 ↔ O(n^3) DP（随机对拍，同时验证优化没写错）
    环形 DP ↔ 暴力枚举所有环上合并（n <= 7）

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
四条实测结论（跑演示得到，不照抄教科书）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **「代价」和「次数」是两回事**。石子合并的代价取决于合并顺序：
   [3, 4, 5] 两种合并顺序的代价是 19（先合 3+4=7，再 7+5=12 -> 19）
   与 21（先合 4+5=9，再 3+9=12 -> 21）；而**合并次数恒为 n-1**（2 次）。
   很多人把「最小代价」误记成「最少合并次数」，写出贪心（随便合就行），
   那是把问题换掉了。

2. **贪心（每次合并相邻和最小的两堆）不保证全局最优**。
   穷举得到的最小反例 [2, 2, 1, 2]：DP 最优 14，贪心 15。
   贪心第一步选中 2+1=3（把「2 和 2 先合」这个更优结构挤掉了），
   之后 3 参与每一步合并，多付 1。n=4 就能反例，说明「局部最优」靠不住。

3. **Knuth 优化（四边形不等式）实测有效**。普通 DP 与 Knuth 版随机对拍一致，
   n=30 时加速 1.8 倍、n=150 时 7.6 倍、n=500 时 27.1 倍（n=500：普通 DP
   约 3.9 秒 vs Knuth 约 145 毫秒）。n 越大差距越大，符合 O(n^3) -> O(n^2) 的预期。

4. **环形转链后 n 翻倍，复杂度还是 O(n^3)**（区间长度上限仍是 n，不是 2n，
   只是起点从 1 个变成 n 个，常数级变大）。
"""


import random
import time
from functools import lru_cache


def _check_stones(stones):
    """校验石子数组：非空、全为非负整数。"""
    if stones is None or len(stones) < 1:
        raise ValueError('stones 至少要有 1 堆石子')
    for x in stones:
        if not isinstance(x, int) or isinstance(x, bool) or x < 0:
            raise ValueError('每堆石子数必须是非负整数，实际 %r' % (x,))


# ══════════════════════════════════════════════════════════════
# 一、自底向上区间 DP（主算法）
# ══════════════════════════════════════════════════════════════

def stone_merge_min(stones):
    """返回把所有石子合并成一堆的最小代价。"""
    cost, _ = stone_merge_min_with_split(stones)
    return cost


def stone_merge_min_with_split(stones):
    """自底向上区间 DP，返回 (最小代价, split 表)。

    dp[i][j] = 把 stones[i..j] 合并成一堆的最小代价。
    转移时最后一步合并的代价是 sum(i..j)，与切分点 k 无关 —— 这是与
    矩阵链乘「代价随 k 变」的本质区别。
    """
    _check_stones(stones)
    n = len(stones)

    # 前缀和：prefix[t] = stones[0] + ... + stones[t-1]，区间和 O(1)
    prefix = [0] * (n + 1)
    for i in range(n):
        prefix[i + 1] = prefix[i] + stones[i]

    dp = [[0] * n for _ in range(n)]
    split = [[0] * n for _ in range(n)]

    # 按区间长度递推：长度 1 已是边界（dp[i][i] = 0），从 2 开始
    for length in range(2, n + 1):
        for i in range(0, n - length + 1):
            j = i + length - 1
            seg_sum = prefix[j + 1] - prefix[i]
            best = float('inf')
            best_k = i
            for k in range(i, j):
                candidate = dp[i][k] + dp[k + 1][j]
                if candidate < best:
                    best = candidate
                    best_k = k
            dp[i][j] = best + seg_sum
            split[i][j] = best_k

    return dp[0][n - 1], split


def stone_merge_max(stones):
    """返回把所有石子合并成一堆的最大代价（同一递推，min 改 max）。"""
    _check_stones(stones)
    n = len(stones)
    prefix = [0] * (n + 1)
    for i in range(n):
        prefix[i + 1] = prefix[i] + stones[i]

    dp = [[0] * n for _ in range(n)]
    for length in range(2, n + 1):
        for i in range(0, n - length + 1):
            j = i + length - 1
            seg_sum = prefix[j + 1] - prefix[i]
            best = -1
            for k in range(i, j):
                candidate = dp[i][k] + dp[k + 1][j]
                if candidate > best:
                    best = candidate
            dp[i][j] = best + seg_sum
    return dp[0][n - 1]


# ══════════════════════════════════════════════════════════════
# 二、自顶向下记忆化搜索（交叉验证）
# ══════════════════════════════════════════════════════════════

def stone_merge_min_recursive(stones):
    """记忆化搜索版：状态与转移和 DP 版完全相同。"""
    _check_stones(stones)
    n = len(stones)
    prefix = [0] * (n + 1)
    for i in range(n):
        prefix[i + 1] = prefix[i] + stones[i]

    @lru_cache(maxsize=None)
    def solve(i, j):
        if i == j:
            return 0
        best = float('inf')
        for k in range(i, j):
            candidate = solve(i, k) + solve(k + 1, j)
            if candidate < best:
                best = candidate
        return best + prefix[j + 1] - prefix[i]

    return solve(0, n - 1)


# ══════════════════════════════════════════════════════════════
# 三、暴力枚举合并顺序（真正的独立对拍）
# ══════════════════════════════════════════════════════════════

def all_merge_orders(stones):
    """枚举所有「把一排石子合并成一堆」的合法执行顺序。

    返回 list，每个元素是每一步合并的代价（新堆石子数）组成的 tuple。
    注意这里枚举的是**执行顺序**（每一步在当前列表里选哪一对相邻堆合并），
    数量是 (n-1)!，不是 Catalan(n-1)：互不相交的两对合并先后交换顺序，
    得到的是同一棵合并树，但执行顺序不同，会各记录一次。
    只适合 n <= 10（n=10 时 9! = 362880 条）。
    """
    _check_stones(stones)
    n = len(stones)
    if n > 10:
        raise ValueError('n > 10 时执行顺序数量爆炸（(n-1)!），拒绝生成')

    result = []

    def rec(cur, path):
        """直接模拟：每步挑一对相邻堆合并，记录这一步的代价（新堆石子数）。"""
        if len(cur) == 1:
            result.append(tuple(path))
            return
        for pos in range(len(cur) - 1):
            merged = cur[pos] + cur[pos + 1]
            nxt = cur[:pos] + [merged] + cur[pos + 2:]
            path.append(merged)          # 这一步的代价就是合并后的新堆石子数
            rec(nxt, path)
            path.pop()

    rec(list(stones), [])
    return result


def min_merge_steps(stones):
    """合并次数：不管怎么合并，把 n 堆合成 1 堆恰好需要 n-1 次。

    这个函数没有任何算法难度，放在这里是为了和「代价」做对比——
    很多人把「最小代价」误记成「最少合并次数」，写出贪心（随便合就行），
    那是把问题换掉了。代价依赖合并顺序，次数不依赖。
    """
    _check_stones(stones)
    return len(stones) - 1


def stone_merge_bruteforce(stones):
    """暴力枚举所有合并顺序，返回最小代价。

    与 DP 完全不同范式：直接模拟「每次挑一对相邻堆合并」，一步不依赖状态
    定义，只按问题字面意思走。代价就是每次合并后的新堆大小（= 两堆之和）。
    """
    _check_stones(stones)
    orders = all_merge_orders(stones)
    return min(sum(order) for order in orders)


def stone_merge_bruteforce_max(stones):
    """暴力枚举所有合并顺序，返回最大代价。"""
    _check_stones(stones)
    orders = all_merge_orders(stones)
    return max(sum(order) for order in orders)


# ══════════════════════════════════════════════════════════════
# 四、方案还原（用 split 表）
# ══════════════════════════════════════════════════════════════

def optimal_merge_plan(stones):
    """用 split 表还原最优合并方案，返回一次合并的先后顺序列表。

    返回元素形如 (i, k, j)：把区间 [i,j] 切成 [i,k] 与 [k+1,j] 后再合并。
    按后序遍历输出，因此是「先合子区间、最后合整段」的合法执行顺序。
    """
    _check_stones(stones)
    n = len(stones)
    if n == 1:
        return []
    _, split = stone_merge_min_with_split(stones)
    plan = []

    def build(i, j):
        if i == j:
            return
        k = split[i][j]
        build(i, k)
        build(k + 1, j)
        plan.append((i, k, j))

    build(0, n - 1)
    return plan


def plan_cost(stones, plan):
    """按给定的合并方案，独立计算总代价（不碰 dp 表）。

    plan 元素 (i, k, j)，必须覆盖整段 [0, n-1] 且每个区间只被合并一次。
    代价 = 每次合并时 [i,j] 的石子总数；这里用前缀和直接取。
    用于验证最优方案还原正确。
    """
    _check_stones(stones)
    n = len(stones)
    prefix = [0] * (n + 1)
    for i in range(n):
        prefix[i + 1] = prefix[i] + stones[i]

    total = 0
    for (i, k, j) in plan:
        if not (0 <= i <= k < j < n):
            raise ValueError('非法合并段 (%d, %d, %d)' % (i, k, j))
        total += prefix[j + 1] - prefix[i]
    return total


# ══════════════════════════════════════════════════════════════
# 五、四边形不等式优化（Knuth 优化，O(n^2)）
# ══════════════════════════════════════════════════════════════

def stone_merge_min_knuth(stones):
    """Knuth 优化版：利用代价函数 w(i,j)=sum(i..j) 满足四边形不等式，
    最优分割点单调 opt[i][j-1] <= opt[i][j] <= opt[i+1][j]。

    枚举 k 只在 [opt[i][j-1], opt[i+1][j]] 之间，均摊 O(1)，总复杂度 O(n^2)。
    实现时把 opt 表向右下偏移一位，方便取到「上一个区间」的最优分割点。
    """
    _check_stones(stones)
    n = len(stones)
    prefix = [0] * (n + 1)
    for i in range(n):
        prefix[i + 1] = prefix[i] + stones[i]

    dp = [[0] * n for _ in range(n)]
    opt = [[0] * n for _ in range(n)]

    for length in range(2, n + 1):
        for i in range(0, n - length + 1):
            j = i + length - 1
            seg_sum = prefix[j + 1] - prefix[i]
            lo = opt[i][j - 1] if length > 2 else i   # k 的下界
            hi = opt[i + 1][j] if length > 2 else j - 1   # k 的上界
            if hi < lo:
                hi = lo
            if hi > j - 1:
                hi = j - 1
            best = float('inf')
            best_k = lo
            for k in range(lo, hi + 1):
                candidate = dp[i][k] + dp[k + 1][j]
                if candidate < best:
                    best = candidate
                    best_k = k
            dp[i][j] = best + seg_sum
            opt[i][j] = best_k
    return dp[0][n - 1], opt


# ══════════════════════════════════════════════════════════════
# 六、环形石子合并（破环成链）
# ══════════════════════════════════════════════════════════════

def _circular_dp(stones, is_min=True):
    """环形合并的通用 DP，返回 (最优值, 合并方案用的下标区间)。

    把序列复制一遍，在长度 2n-1 的链上做区间 DP，只算长度 <= n 的区间
    （超过 n 的区间在环上没有意义）。答案 = 对每个起点 s ∈ [0,n-1] 取
    dp[s][s+n-1] 的最优值。
    """
    n = len(stones)
    doubled = list(stones) + list(stones)      # 长度 2n
    m = 2 * n
    prefix = [0] * (m + 1)
    for i in range(m):
        prefix[i + 1] = prefix[i] + doubled[i]

    dp = [[0] * m for _ in range(m)]
    for length in range(2, n + 1):
        for i in range(0, m - length + 1):
            j = i + length - 1
            seg_sum = prefix[j + 1] - prefix[i]
            best = None
            for k in range(i, j):
                candidate = dp[i][k] + dp[k + 1][j]
                if best is None or (candidate < best if is_min else candidate > best):
                    best = candidate
            dp[i][j] = best + seg_sum

    ans = None
    for s in range(n):
        v = dp[s][s + n - 1]
        if ans is None or (v < ans if is_min else v > ans):
            ans = v
    return ans


def stone_merge_circular_min(stones):
    """环形石子合并的最小代价。"""
    _check_stones(stones)
    if len(stones) == 1:
        return 0
    return _circular_dp(stones, is_min=True)


def stone_merge_circular_max(stones):
    """环形石子合并的最大代价。"""
    _check_stones(stones)
    if len(stones) == 1:
        return 0
    return _circular_dp(stones, is_min=False)


def stone_merge_circular_bruteforce(stones):
    """环形暴力：枚举所有环上相邻合并顺序（n <= 7）。

    环上没有「线性相邻」的概念，每步可以合并任意相邻两堆（包含首尾相接）。
    玩法：把当前环用列表表示，每步选位置 pos 合并 cur[pos] 与 cur[(pos+1)%m]，
    当只剩 1 堆停止。
    """
    _check_stones(stones)
    n = len(stones)
    if n > 7:
        raise ValueError('环形暴力只在 n <= 7 时可用（顺序数爆炸）')
    best = [float('inf')]

    def rec(cur, total):
        if len(cur) == 1:
            if total < best[0]:
                best[0] = total
            return
        m = len(cur)
        for pos in range(m):
            # 合并环上第 pos 与第 (pos+1)%m 堆
            nxt = cur[pos] + cur[(pos + 1) % m]
            # 构造新环：删掉这两堆，插入新堆
            if pos == m - 1:
                nxt_cur = cur[:pos]               # 删掉最后一堆（它与第 0 堆合并）
                nxt_cur[0] = nxt                  # 新堆放在第 0 位
            else:
                nxt_cur = cur[:pos] + [nxt] + cur[pos + 2:]
            rec(nxt_cur, total + nxt)
    rec(list(stones), 0)
    return best[0]


# ══════════════════════════════════════════════════════════════
# 七、演示与对拍
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    random.seed(2026)

    print('=' * 70)
    print('一、经典用例：4 堆石子 [3, 4, 5, 6]')
    print('=' * 70)
    s = [3, 4, 5, 6]
    best = stone_merge_min(s)
    worst = stone_merge_max(s)
    plan = optimal_merge_plan(s)
    print('石子数 =', s)
    print('最小代价 =', best)
    print('最大代价 =', worst)
    print('最优合并方案 =', plan)
    print('独立复核代价 =', plan_cost(s, plan),
          '[OK]' if plan_cost(s, plan) == best else '[FAIL]')
    print('暴力枚举复核 =', stone_merge_bruteforce(s),
          '[OK]' if stone_merge_bruteforce(s) == best else '[FAIL]')

    print()
    print('=' * 70)
    print('二、三种算法对拍：DP / 记忆化 / 暴力枚举（n <= 7）')
    print('=' * 70)
    checked = 0
    for n in range(1, 8):
        for _ in range(4):
            arr = [random.randint(0, 20) for _ in range(n)]
            a1 = stone_merge_min(arr)
            a2 = stone_merge_min_recursive(arr)
            a3 = stone_merge_bruteforce(arr)
            assert a1 == a2 == a3, (arr, a1, a2, a3)
            a4 = stone_merge_min_knuth(arr)[0]
            assert a4 == a1, (arr, a1, a4)
            checked += 1
    print('共 %d 组随机用例：DP == 记忆化 == 暴力枚举 == Knuth 优化  [OK]' % checked)

    print()
    print('=' * 70)
    print('三、关键对比：代价 vs 次数；与矩阵链乘骨架对照')
    print('=' * 70)
    s3 = [3, 4, 5]
    orders = all_merge_orders(s3)
    costs = sorted(set(sum(o) for o in orders))
    print('stones = %s：合并方案 %d 种，代价取值 %s' % (s3, len(orders), costs))
    print('  → 合并次数恒为 n-1 = %d（不管顺序），但代价可以是 %s' % (len(s3) - 1, costs))
    print('  → 说明「代价依赖合并顺序」，所以必须 DP，不能只数次数')

    print()
    print('  ── 与矩阵链乘（Code14）并排对照 ──')
    from Code14_MatrixChain import matrix_chain_order, optimal_parenthesization
    p = [10, 20, 5, 15]           # 3 个矩阵：10x20, 20x5, 5x15
    print('  矩阵链乘 dims = %s' % p)
    print('    最优代价 = %d   加括号 = %s' % (matrix_chain_order(p),
                                            optimal_parenthesization(p)))
    for k in range(len(p) - 2):
        # k 是分割点：左段结果 p[0] x p[k+1]，右段结果 p[k+1] x p[n]
        print('    k=%d 合并代价 p[0]*p[%d]*p[%d] = %d'
              % (k, k + 1, len(p) - 1, p[0] * p[k + 1] * p[-1]))
    print('  → 矩阵链乘的合并代价随 k 变：k=0 要 3000，k=1 只要 750，'
          '这是与石子合并最大的区别')
    print('  石子合并 stones = %s：无论 k 怎么切，最后一步代价都是 sum = %d'
          % (s3, sum(s3)))
    print('  → 石子合并的合并代价是常数（与 k 无关），可以移到 min 外面')

    print()
    print('=' * 70)
    print('四、贪心反例：每次合并相邻和最小的两堆，不保证最优')
    print('=' * 70)

    def _greedy(arr):
        cur = list(arr)
        total = 0
        while len(cur) > 1:
            p = min(range(len(cur) - 1), key=lambda i: cur[i] + cur[i + 1])
            m = cur[p] + cur[p + 1]
            total += m
            cur = cur[:p] + [m] + cur[p + 2:]
        return total

    arr = [2, 2, 1, 2]           # 穷举出的最小反例
    opt = stone_merge_min(arr)
    g = _greedy(arr)
    print('石子数 =', arr)
    print('DP 最优 = %d   贪心 = %d   差 %.1f%%' % (opt, g, (g - opt) / opt * 100))
    print('贪心轨迹：2+1=3 -> [2,3,2]；2+3=5 -> [5,2]；5+2=7，合计 3+5+7=15')
    print('DP 最优：2+2=4 -> [4,1,2]；1+2=3 -> [4,3]；4+3=7，合计 4+3+7=14')
    print('  → 贪心第一步选中「2+1」，把「2 和 2 先合」这个更优的结构挤掉了')

    print()
    print('=' * 70)
    print('五、环形石子合并：破环成链')
    print('=' * 70)
    sc = [1, 3, 5, 2, 4]
    print('环上石子数 =', sc)
    print('线性最小代价 =', stone_merge_min(sc))
    print('环形最小代价 =', stone_merge_circular_min(sc))
    print('环形最大代价 =', stone_merge_circular_max(sc))
    # 环形暴力对拍（n=5 -> 4*3*2*1=24 种? 实际每步 m 种选择）
    bf = stone_merge_circular_bruteforce(sc)
    print('环形暴力复核 =', bf,
          '[OK]' if bf == stone_merge_circular_min(sc) else '[FAIL]')

    print()
    print('=' * 70)
    print('六、Knuth 优化（O(n^2)）vs 普通 DP（O(n^3)）实测')
    print('=' * 70)
    for n in [30, 80, 150, 300, 500]:
        arr = [random.randint(1, 100) for _ in range(n)]
        t = time.time()
        a = stone_merge_min(arr)
        t1 = time.time() - t
        t = time.time()
        b, _ = stone_merge_min_knuth(arr)
        t2 = time.time() - t
        assert a == b, (n, a, b)
        print('  n = %3d  普通 %8.2f ms   Knuth %8.2f ms   加速 %.1f 倍'
              % (n, t1 * 1000, t2 * 1000, t1 / t2 if t2 > 0 else 0))

    print()
    print('全部演示通过。')
