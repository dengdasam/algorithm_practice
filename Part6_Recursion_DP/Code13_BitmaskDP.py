"""状态压缩 DP：用整数表示状态集合，在 2^n 个状态上做 DP

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
什么是「状态压缩」
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

普通 DP 的状态是「一个整数」（比如第 i 天、容量 j）。
但有些问题的状态是「一个集合」——比如「已经去过哪些城市」
「第 1..n 行分别放了哪个棋子」。这种集合状态没法用单个下标表示，
如果暴力用 tuple 存，既慢又难当数组下标。

**状态压缩**就是把这 n 个元素的「选/不选」编码成一个 n 位二进制整数：
    mask 的第 i 位 = 1  ⇔  第 i 个元素在当前集合里
于是状态空间从「所有子集」变成「0 .. 2^n - 1」的整数，
可以直接当数组下标，并复用「子集枚举」的所有位技巧。

    前提：n 必须很小（一般 n ≤ 20），因为 2^n 是指数级。
    n = 20 时状态数约 100 万，可以承受；
    n = 25 时 3300 万，Python 里已经吃力；
    n = 30 时 10 亿，必须换算法（如 meet-in-the-middle）。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
本文件覆盖四个经典场景（难度递进）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

一、TSP 旅行商问题                      O(2^n * n^2)
    最经典的状压 DP 入门题，状态就是「已访问的城市集合 + 当前所在城市」。
    这是理解「状态压缩」最好的例子，因为集合的含义非常直观。

二、N 皇后（位运算版）                  O(n!) 但常数极小
    严格说它不是「DP」而是「回溯 + 位压缩」，但它用位运算同时表达
    「同列冲突」「两个方向的斜线冲突」，是位运算最漂亮的应用之一。
    用三个整数代替三个布尔数组，递归时只需移位。

三、棋盘覆盖型 DP（蒙德里安的梦想 / 铺砖问题）   O(n * 2^m * 2^m)
    逐列（或逐行）推进，状态是「上一列的突出情况」。
    这是状压 DP 最典型的「轮廓线」思路，也是「相邻行转移」模板。

四、集合覆盖型 DP（划分为 k 个等和子集）        O(2^n * n)
    状态是「已经用了哪些元素」，转移是「尝试把一个子集整体赋给一组」。
    用到了前面 Code12_SubsetEnum.py 的「枚举子集的子集」技巧。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
状压 DP 的通用套路（四个模板）
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **定状态**：找出「哪些信息必须记住」，把它压成 mask。
2. **定转移**：从 mask 出发，枚举「下一步能做什么」得到 nmask。
3. **定边界**：通常是 mask = 0（什么都没选）或 mask = 全 1（全选完）。
4. **定答案**：从哪些完整状态里取 min / max / sum。

写代码时有个通用优化：**先做可行性剪枝**（比如 n 皇后先排除相邻位同为 1
的 mask），把 2^n 个状态里不可能的那些提前丢掉，能省一大半时间。
"""


# ══════════════════════════════════════════════════════════════
# 一、TSP 旅行商问题
# ══════════════════════════════════════════════════════════════

def tsp(dist):
    """旅行商问题：从 0 号城市出发，访问所有城市恰好一次后回到 0，求最短总距离。

    dist[i][j] 是 i 到 j 的距离，不要求对称。

    状态定义：
        dp[mask][u] = 已访问集合为 mask、当前停在城市 u 时的最小总代价
    mask 的第 i 位表示「城市 i 已访问」。起点固定为 0，所以初始 mask 至少含第 0 位。

    转移：
        从 (mask, u) 出发，去一个未访问的 v：
            dp[mask | (1<<v)][v] = min(..., dp[mask][u] + dist[u][v])

    答案：
        min over u of  dp[全 1][u] + dist[u][0]      （最后回到 0）

    复杂度 O(2^n * n^2)，空间 O(2^n * n)。n <= 15 左右可用。

    注意 dp 表大小 = 2^n * n，n=18 时约 470 万个数，Python 会占几百 MB，
    所以这里对 n 做了上限检查。
    """
    n = len(dist)
    if n == 0:
        return 0, []
    if n == 1:
        return 0, [0]
    if n > 18:
        raise ValueError('TSP 状压 DP 只适合 n <= 18（2^n * n 太大）')

    INF = float('inf')
    full = (1 << n) - 1
    dp = [[INF] * n for _ in range(1 << n)]
    parent = [[-1] * n for _ in range(1 << n)]   # 用于还原路径

    dp[1][0] = 0                                 # 只访问了 0，停在 0，代价 0

    for mask in range(1 << n):
        row = dp[mask]
        for u in range(n):
            cur = row[u]
            if cur == INF:
                continue
            du = dist[u]
            # 枚举所有未访问的 v
            remaining = full ^ mask
            r = remaining
            while r:
                b = r & -r                           # 最低位的未访问城市
                v = b.bit_length() - 1
                r -= b
                nmask = mask | b
                nd = cur + du[v]
                if nd < dp[nmask][v]:
                    dp[nmask][v] = nd
                    parent[nmask][v] = u

    # 收尾：回到起点 0
    best = INF
    last = -1
    for u in range(1, n):
        if dp[full][u] == INF:
            continue
        total = dp[full][u] + dist[u][0]
        if total < best:
            best = total
            last = u

    # 还原路径
    path = []
    mask = full
    u = last
    while u != -1:
        path.append(u)
        prev = parent[mask][u]
        mask ^= (1 << u)
        u = prev
    path.reverse()

    return best, path


def tsp_bruteforce(dist):
    """暴力：枚举所有访问顺序（固定从 0 出发），取最短。只用于对拍。

    复杂度 O(n!)，n > 10 就跑不动了，但对拍够用。
    """
    import itertools
    n = len(dist)
    if n <= 1:
        return 0, [0] if n == 1 else []
    best = float('inf')
    best_perm = None
    for perm in itertools.permutations(range(1, n)):
        total = 0
        prev = 0
        for v in perm:
            total += dist[prev][v]
            prev = v
        total += dist[prev][0]                   # 回到起点
        if total < best:
            best = total
            best_perm = perm
    return best, [0] + list(best_perm)


def path_length(dist, path):
    """计算一条巡回路径的总长度，用于验证还原出来的 path 是否合理"""
    n = len(path)
    if n == 0:
        return 0
    total = 0
    for i in range(n):
        total += dist[path[i]][path[(i + 1) % n]]
    return total


# ══════════════════════════════════════════════════════════════
# 二、N 皇后（位运算版）
# ══════════════════════════════════════════════════════════════

def n_queens_count(n):
    """N 皇后解的个数，位运算回溯

    三个整数表示冲突情况（都只用到低 n 位）：
        cols  第 i 位为 1 ⇔ 第 i 列已被占用
        diag1 第 i 位为 1 ⇔ 「主对角线方向」第 i 列被占用
        diag2 第 i 位为 1 ⇔ 「副对角线方向」第 i 列被占用

    核心一句话：
        avail = full & ~(cols | diag1 | diag2)
    就是「这一行所有合法列」的位掩码。然后逐位取出试放。

    斜线的位运算怎么理解？
        在行 r、列 c 放一个皇后，它会占用「主方向」的 c 这一条线。
        到了下一行（r+1），这条线会向左「平移」一列（在列号上表现为 +1，
        因为下一行要避开的是 c+1），所以是 (diag1 | p) << 1。
        副方向则相反，是右移 >> 1。
        超出 n 位的部分会被 full 掩码挡掉，不用手动清理。
    """
    if n <= 0:
        return 0
    if n == 2 or n == 3:
        return 0                                 # 2、3 皇后无解，快速返回
    full = (1 << n) - 1
    count = [0]

    def dfs(row, cols, diag1, diag2):
        if row == n:
            count[0] += 1
            return
        avail = full & ~(cols | diag1 | diag2)
        while avail:
            p = avail & -avail                   # 最低位的可放位置
            avail -= p
            # 递归到下一行：列占用并上 p，两个斜线各自移位
            dfs(row + 1, cols | p, (diag1 | p) << 1, (diag2 | p) >> 1)

    dfs(0, 0, 0, 0)
    return count[0]


def n_queens_solutions(n):
    """返回所有解，每个解是长度为 n 的列表，元素为每行皇后所在列号

    便于人工核对和与朴素解法对拍。
    """
    if n <= 0:
        return []
    if n == 2 or n == 3:
        return []
    full = (1 << n) - 1
    solutions = []
    board = [0] * n

    def dfs(row, cols, diag1, diag2):
        if row == n:
            solutions.append(board[:])
            return
        avail = full & ~(cols | diag1 | diag2)
        while avail:
            p = avail & -avail
            avail -= p
            board[row] = p.bit_length() - 1
            dfs(row + 1, cols | p, (diag1 | p) << 1, (diag2 | p) >> 1)

    dfs(0, 0, 0, 0)
    return solutions


def n_queens_plain(n):
    """朴素回溯：用布尔数组记录列和两条斜线的占用，不涉及位运算。

    作为对拍基准。斜线用 (row+col) 和 (row-col+n-1) 两个下标区分。
    """
    if n <= 0:
        return []
    solutions = []
    col = [False] * n
    d1 = [False] * (2 * n - 1)                   # row + col
    d2 = [False] * (2 * n - 1)                   # row - col + n - 1
    board = [0] * n

    def dfs(row):
        if row == n:
            solutions.append(board[:])
            return
        for c in range(n):
            if col[c] or d1[row + c] or d2[row - c + n - 1]:
                continue
            col[c] = d1[row + c] = d2[row - c + n - 1] = True
            board[row] = c
            dfs(row + 1)
            col[c] = d1[row + c] = d2[row - c + n - 1] = False

    dfs(0)
    return solutions


def check_queens(solution):
    """校验一个解是否合法（每行每列每条斜线最多一个皇后）"""
    n = len(solution)
    if sorted(solution) != list(range(n)):
        return False, '列不唯一'
    if len(set(solution[i] + i for i in range(n))) != n:
        return False, '主对角线冲突'
    if len(set(solution[i] - i for i in range(n))) != n:
        return False, '副对角线冲突'
    return True, 'OK'


# ══════════════════════════════════════════════════════════════
# 三、棋盘覆盖：蒙德里安的梦想（铺砖问题）
# ══════════════════════════════════════════════════════════════

def tiling_ways(rows, cols):
    """rows × cols 的棋盘用 1×2 或 2×1 的多米诺骨牌铺满，求方案数。

    经典「按列推进 + 轮廓线」状压 DP。

    状态定义（这里的描述最容易写错，务必分清「进入」和「离开」）：
        dp[mask] = 处理到「即将铺第 c 列」时，第 c 列中已有哪几行
                   被第 c-1 列横放的骨牌**占住**（伸过来了），方案数。
        mask 的第 r 位为 1 ⇔ 第 r 行已被上一列的骨牌占用，本列不能再放。

    转移（枚举本列怎么摆）：
        给定进入状态 mask，本列被占的行不能再放任何骨牌。
        本列剩下的空格，要么自己用竖骨牌（占本列 r、r+1 两格）填，
        要么横放骨牌伸向下一列——伸出去的行组成 cur。
        放完之后，本列所有格子必须正好填满（这是关键约束），
        而 cur 就是下一列的进入状态。

    所以真正的约束是：**mask 和 cur 不重叠，且 mask|cur 之外的格子
    能被竖骨牌恰好填满**，也就是「mask|cur 中所有连续 0 段长度为偶数」，
    且 mask & cur == 0。

    初始 dp[0] = 1（第一列之前没有任何行被占）；
    答案 dp[0]（最后一列不能有骨牌伸出去）。

    复杂度 O(cols * 合法状态对)，所以让 rows = min(rows, cols) 更省。
    """
    if rows <= 0 or cols <= 0:
        return 0
    # 状态位数取较小的那一边，减少 2^rows
    if rows > cols:
        rows, cols = cols, rows
    if rows > 15:
        raise ValueError('铺砖问题状态位不宜超过 15（2^rows 过大）')

    full = (1 << rows) - 1

    # 预处理所有 (mask, cur) 合法对：
    #   1) 不重叠：mask & cur == 0
    #   2) 并集之外的空位能被竖骨牌填满：即 mask|cur 的连续 0 段长度为偶数
    trans = [[] for _ in range(1 << rows)]
    for mask in range(1 << rows):
        for cur in range(full + 1):
            if mask & cur:
                continue
            if _fillable(mask | cur, rows):
                trans[mask].append(cur)

    dp = [0] * (1 << rows)
    dp[0] = 1
    for _ in range(cols):
        ndp = [0] * (1 << rows)
        for mask in range(1 << rows):
            v = dp[mask]
            if v == 0:
                continue
            for cur in trans[mask]:
                ndp[cur] += v
        dp = ndp
    return dp[0]


def _fillable(mask, rows):
    """mask 中所有连续的 0 段长度是否都是偶数（能被竖放的 2×1 骨牌填满）

    逐位扫：遇到连续 0 计数，遇到 1 时检查累计的 0 个数是否为偶数。
    末尾也要检查一次。
    """
    zeros = 0
    for i in range(rows):
        if (mask >> i) & 1:
            if zeros & 1:                        # 奇数个连续 0，填不满
                return False
            zeros = 0
        else:
            zeros += 1
    return not (zeros & 1)


def tiling_ways_bruteforce(rows, cols):
    """暴力：逐格回溯放置骨牌。只用于对拍（规模必须很小）。

    在每个空格处尝试「横放」「竖放」两种，全部铺满记一种方案。
    复杂度指数级，仅适合 rows*cols <= 20 左右。
    """
    if rows <= 0 or cols <= 0:
        return 0
    if (rows * cols) % 2:
        return 0                                 # 奇数格必然铺不满
    grid = [[False] * cols for _ in range(rows)]
    count = [0]

    def dfs(pos):
        # 找到第一个空格
        while pos < rows * cols and grid[pos // cols][pos % cols]:
            pos += 1
        if pos == rows * cols:
            count[0] += 1
            return
        r, c = pos // cols, pos % cols
        # 横放
        if c + 1 < cols and not grid[r][c + 1]:
            grid[r][c] = grid[r][c + 1] = True
            dfs(pos + 1)
            grid[r][c] = grid[r][c + 1] = False
        # 竖放
        if r + 1 < rows and not grid[r + 1][c]:
            grid[r][c] = grid[r + 1][c] = True
            dfs(pos + 1)
            grid[r][c] = grid[r + 1][c] = False

    dfs(0)
    return count[0]


# ══════════════════════════════════════════════════════════════
# 四、集合覆盖型 DP：划分为 k 个等和子集
# ══════════════════════════════════════════════════════════════

def can_partition_k_subsets(nums, k):
    """能否把 nums 划分成 k 个和相等的子集。

    状态：mask = 已使用的元素集合
    额外信息：为了知道「当前这组还差多少」，需要知道已累计的和。
             但和可以由 mask 唯一推出（sum(nums 中被选的部分)），
             所以不必额外存，直接算——这是状压 DP 常见的「状态去冗余」。

    转移：
        设 target = 总和 / k。
        对每个 mask，当前正在填的那组已累计 cur = sum(mask)。
        remaining = target - (cur % target)，如果 mod 为 0 则要开始新组。
        尝试把任意一个未选元素 v 加入：若 nums[v] <= remaining，则 nmask = mask | (1<<v) 可达。

    答案：dp[full] == True

    复杂度 O(2^n * n)，n <= 16 左右可用。
    """
    n = len(nums)
    if n == 0:
        return k == 0
    if k <= 0:
        return False
    total = sum(nums)
    if total % k:
        return False
    target = total // k
    if max(nums) > target:
        return False

    full = (1 << n) - 1
    # 预先算好每个 mask 的元素和，避免在内层循环里重复求和
    sums = [0] * (1 << n)
    for mask in range(1, 1 << n):
        low = mask & -mask
        i = low.bit_length() - 1
        sums[mask] = sums[mask ^ low] + nums[i]

    dp = [False] * (1 << n)
    dp[0] = True
    for mask in range(1 << n):
        if not dp[mask]:
            continue
        if mask == full:
            break
        room = target - (sums[mask] % target)     # 当前组还能放多少
        remaining = full ^ mask
        r = remaining
        while r:
            b = r & -r
            v = b.bit_length() - 1
            r -= b
            if nums[v] <= room:                   # 放得进当前组才转移
                dp[mask | b] = True
    return dp[full]


def can_partition_k_subsets_bruteforce(nums, k):
    """暴力：把每个元素分配到 k 个桶之一，检查能否都恰好填满。只用于对拍。

    用「桶」的回溯，剪枝效果不错，n <= 12 可以跑。
    """
    n = len(nums)
    if n == 0:
        return k == 0
    if k <= 0:
        return False
    total = sum(nums)
    if total % k:
        return False
    target = total // k
    if max(nums) > target:
        return False
    buckets = [0] * k
    nums = sorted(nums, reverse=True)             # 大的先放，剪枝更强

    def dfs(i):
        if i == n:
            return all(b == target for b in buckets)
        seen = set()
        for j in range(k):
            if buckets[j] in seen:                # 同和的空桶等价，跳过重复
                continue
            seen.add(buckets[j])
            if buckets[j] + nums[i] <= target:
                buckets[j] += nums[i]
                if dfs(i + 1):
                    return True
                buckets[j] -= nums[i]
        return False

    return dfs(0)


def min_subset_sum_diff(nums):
    """把一个非负数组分成两组，使两组和的差的绝对值最小，返回最小差值。

    这是「子集和」型状压 DP 的极简版，但更适合用 bitset / 普通背包。
    放在这里是为了展示「mask 不一定要显式建表」的思想演变。
    状态：mask 表示选取了哪些元素，sums[mask] 是它们的和。
    答案：min over mask of |total - 2*sums[mask]|。

    n <= 20 可用（2^20 = 100 万），n 再大就该用 bitset 背包。
    """
    n = len(nums)
    if n == 0:
        return 0
    if n > 20:
        raise ValueError('n > 20 请改用 bitset 背包')
    total = sum(nums)
    full = 1 << n
    sums = [0] * full
    best = total
    for mask in range(1, full):
        low = mask & -mask
        i = low.bit_length() - 1
        s = sums[mask ^ low] + nums[i]
        sums[mask] = s
        diff = abs(total - 2 * s)
        if diff < best:
            best = diff
    return best


def min_subset_sum_diff_dp(nums):
    """普通背包做法（不做状态压缩），O(n * total)，作为对拍基准。

    布尔数组 f[s] 表示「能否凑出和 s」，比状压 DP 快得多——
    正好用来展示「状压不是万能，能用一维背包就别用 2^n」。
    """
    total = sum(nums)
    if total == 0:
        return 0
    reachable = bytearray(total + 1)
    reachable[0] = 1
    for x in nums:
        if x == 0:
            continue
        for s in range(total, x - 1, -1):
            if reachable[s - x]:
                reachable[s] = 1
    best = total
    for s in range(total + 1):
        if reachable[s]:
            d = abs(total - 2 * s)
            if d < best:
                best = d
    return best


# ══════════════════════════════════════════════════════════════
# 演示
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    import itertools
    import random
    import time

    print('=' * 70)
    print('一、TSP 旅行商问题（最经典的状压 DP 入门）')
    print('=' * 70)
    # 用欧氏距离造一个 6 城市的实例
    cities = [(0, 0), (1, 5), (5, 2), (6, 6), (3, 3), (8, 1)]
    n = len(cities)

    def d2(a, b):
        return int(round(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5))

    dist = [[d2(cities[i], cities[j]) for j in range(n)] for i in range(n)]
    print('6 个城市的距离矩阵：')
    for row in dist:
        print('  ', row)

    best, path = tsp(dist)
    print()
    print('最优巡回：%s  总距离 = %d' % (' -> '.join(map(str, path)), best))
    print('验证该路径的距离 =', path_length(dist, path))
    assert best == path_length(dist, path)

    bf_best, bf_path = tsp_bruteforce(dist)
    print('暴力枚举结果 = %d（路径 %s）' % (bf_best, bf_path))
    assert best == bf_best

    print()
    print('状态数与规模的关系：')
    for k in [5, 8, 10, 12]:
        print('  n = %2d -> 状态数 2^n * n = %d * %d = %d'
              % (k, 1 << k, k, (1 << k) * k))

    print()
    print('=' * 70)
    print('二、N 皇后（位运算版）')
    print('=' * 70)
    print('各 n 的解数：')
    for k in range(1, 11):
        print('  n = %2d -> %d' % (k, n_queens_count(k)))

    print()
    print('n = 8 的一个解（每行皇后所在列，用 Q/. 画出来）：')
    sol = n_queens_solutions(8)[0]
    for r in range(8):
        print('   ' + ''.join('Q ' if c == sol[r] else '. ' for c in range(8)))
    ok, msg = check_queens(sol)
    print('   校验：', msg)
    assert ok

    print()
    print('位运算的核心一行：')
    print('    avail = full & ~(cols | diag1 | diag2)')
    print('  cols   第 i 位为 1 -> 第 i 列已被占')
    print('  diag1  斜线「主方向」占用，下一行要 << 1')
    print('  diag2  斜线「副方向」占用，下一行要 >> 1')
    print('  三个整数就替代了三个布尔数组，且查询冲突是一次位与，无需循环。')

    print()
    print('=' * 70)
    print('三、棋盘覆盖：蒙德里安的梦想')
    print('=' * 70)
    print('rows × cols 用 1×2 骨牌铺满的方案数：')
    print('  %-12s %s' % ('尺寸', '方案数'))
    for r, c in [(2, 2), (2, 3), (2, 4), (3, 2), (3, 4), (4, 4), (4, 5), (5, 6)]:
        ways = tiling_ways(r, c)
        bf = tiling_ways_bruteforce(r, c) if r * c <= 20 else None
        print('  %-12s %-8d %s' % ('%d x %d' % (r, c), ways,
                                   '' if bf is None else '（暴力 %d）' % bf))
        if bf is not None:
            assert ways == bf, (r, c, ways, bf)

    print()
    print('奇数格必然为 0：')
    print('  3 x 3 =', tiling_ways(3, 3), '（9 格，2×1 铺不满）')
    assert tiling_ways(3, 3) == 0

    print()
    print('状态定义：mask 的第 r 位为 1 ⇔ 第 r 行被上一列伸来的横向骨牌占住。')
    print('关键约束：mask | cur 中所有连续 0 段必须长度为偶数（能被竖牌填满）。')

    print()
    print('=' * 70)
    print('四、集合覆盖型 DP：划分为 k 个等和子集')
    print('=' * 70)
    cases = [
        ([4, 3, 2, 3, 5, 2, 1], 4),
        ([1, 2, 3, 4], 3),
        ([2, 2, 2, 2, 3, 4, 5], 4),
        ([1, 1, 1, 1], 4),
    ]
    for nums, k in cases:
        got = can_partition_k_subsets(nums, k)
        bf = can_partition_k_subsets_bruteforce(nums, k)
        print('  %-26s k=%d -> %-5s （暴力 %s）' % (str(nums), k, got, bf))
        assert got == bf, (nums, k, got, bf)

    print()
    print('顺带一个「子集和」的极简变体：两组和的最小差')
    for nums in [[1, 6, 11, 5], [3, 1, 4, 2, 2, 1], [10, 20, 15]]:
        a = min_subset_sum_diff(nums)
        b = min_subset_sum_diff_dp(nums)
        print('  %-22s 状压 DP = %-3d 背包 = %-3d' % (str(nums), a, b))
        assert a == b

    print()
    print('=' * 70)
    print('五、对拍')
    print('=' * 70)

    random.seed(20261215)

    # TSP：与暴力全排列一致
    for _ in range(40):
        k = random.randint(2, 7)
        m = [[0 if i == j else random.randint(1, 50) for j in range(k)] for i in range(k)]
        got, gp = tsp(m)
        want, wp = tsp_bruteforce(m)
        assert got == want, (m, got, want)
        assert path_length(m, gp) == got          # 还原的路径长度必须等于答案
        assert sorted(gp) == list(range(k))       # 必须恰好访问每个城市一次
    print('TSP：40 组随机实例（n=2..7），与全排列暴力一致，还原路径可复算  [OK]')

    # N 皇后：位运算版与朴素布尔数组版一致
    for k in range(1, 10):
        a = n_queens_solutions(k)
        b = n_queens_plain(k)
        assert len(a) == len(b) == n_queens_count(k), k
        # 两个版本的解集合（归一化后）必须相同
        assert sorted(map(tuple, a)) == sorted(map(tuple, b)), k
        for s in a:
            ok, _ = check_queens(s)
            assert ok, (k, s)
    print('N 皇后：n = 1..9，位运算版与朴素版解集完全相同，且每个解都通过合法性校验  [OK]')

    # 铺砖：与暴力逐格回溯一致
    for r in range(1, 5):
        for c in range(1, 7):
            if r * c > 20:
                continue
            a = tiling_ways(r, c)
            b = tiling_ways_bruteforce(r, c)
            assert a == b, (r, c, a, b)
    print('铺砖：1×1 到 4×6 内所有尺寸，状压 DP 与逐格回溯暴力一致  [OK]')

    # k 等和子集：与桶回溯一致
    ok_cnt = 0
    for _ in range(200):
        k = random.randint(2, 4)
        m = random.randint(3, 9)
        nums = [random.randint(1, 10) for _ in range(m)]
        a = can_partition_k_subsets(nums, k)
        b = can_partition_k_subsets_bruteforce(nums, k)
        assert a == b, (nums, k, a, b)
        ok_cnt += 1
    print('k 等和子集：200 组随机用例（n=3..9, k=2..4），与桶回溯一致  [OK]')

    # 子集和最小差：状压 vs 背包
    for _ in range(150):
        m = random.randint(1, 12)
        nums = [random.randint(0, 40) for _ in range(m)]
        assert min_subset_sum_diff(nums) == min_subset_sum_diff_dp(nums), nums
    print('子集和最小差：150 组随机用例，状压 DP 与一维背包一致  [OK]')

    print()
    print('=' * 70)
    print('六、规模对比：状压 DP 的可行性边界')
    print('=' * 70)

    print('TSP（随机矩阵）：')
    for k in [8, 10, 12, 14]:
        m = [[0 if i == j else random.randint(1, 100) for j in range(k)] for i in range(k)]
        t = time.time()
        tsp(m)
        dt = time.time() - t
        print('  n = %2d  状态数 %8d  耗时 %8.1f ms' % (k, (1 << k) * k, dt * 1000))

    print()
    print('N 皇后：')
    for k in [8, 10, 12]:
        t = time.time()
        cnt = n_queens_count(k)
        dt = time.time() - t
        print('  n = %2d  解数 %6d  耗时 %8.1f ms' % (k, cnt, dt * 1000))

    print()
    print('铺砖（固定 6 列，增加行数）：')
    print('  注意：内部会自动把 rows/cols 换成「小边做状态位」，')
    print('        所以 r×6 实际是 6 行 × r 列，状态数恒为 2^6 = 64，')
    print('        耗时几乎不变，但方案数随列数指数增长——这正是状压 DP 的威力。')
    for r in [6, 8, 10, 12]:
        t = time.time()
        ways = tiling_ways(r, 6)
        dt = time.time() - t
        print('  %d x 6  方案数 %14d  耗时 %8.2f ms' % (r, ways, dt * 1000))

    print()
    print('子集和最小差：状压 O(2^n) vs 一维背包 O(n*total)')
    for m in [16, 18, 20]:
        nums = [random.randint(1, 100) for _ in range(m)]
        t = time.time()
        a = min_subset_sum_diff(nums)
        t1 = time.time() - t
        t = time.time()
        b = min_subset_sum_diff_dp(nums)
        t2 = time.time() - t
        assert a == b
        print('  n = %2d (总和 %5d)  状压 %8.1f ms   背包 %8.1f ms'
              % (m, sum(nums), t1 * 1000, t2 * 1000))
    print()
    print('结论：这个题目上背包法明显更快，因为 total 远小于 2^n。')
    print('      状压 DP 不是万能锤子——只有当状态「必须记住是哪几个元素」时')
    print('      （如 TSP 的访问顺序、等和子集的具体分组），才值得付出 2^n 的代价。')

    print()
    print('全部演示通过。')
