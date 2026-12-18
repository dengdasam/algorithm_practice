"""博弈 DP 与括号匹配（Game DP & Bracket Matching）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
一、博弈 DP：零和游戏里的「必胜态 / 必败态」
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

两人轮流走，**无平局、有限步结束**（这是前提）：当前局面 u 是

    必胜态  ⇔  存在一个后继 v 使得 v 是必败态
    必败态  ⇔  所有后继都是必胜态

终态（不能再走）是**必败态**（轮到走的人没步可走 → 输）。

所以只要把局面按「步数/阶段」排好序，自底向上 DP（或记忆化 DFS）
就能 O(状态数 × 转移) 判出先手必胜还是必败。

经典两道：
  1. **取石子（Nim 的简化版）**：n 个石子，每次取 1..k 个，取完者赢。
     状态只有 n 一个维度；dp[n] = any(not dp[n-t])。
     结论：n % (k+1) != 0 先手胜，否则后手胜——但用 DP 递推能直接验证。
  2. **区间博弈（「我赢你输」型）**：一排数，两人轮流从两端取数，
     各自累加自己取到的和，都取完比大小。区间 DP：
     dp[l][r] = max(v[l] - dp[l+1][r], v[r] - dp[l][r-1])
     （当前玩家在 [l, r] 上相对对手能多拿多少分）——这是「minimax 的差值写法」。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
二、括号匹配
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **合法性判定**：栈（或计数器）扫一遍。右括号必须与栈顶配对，
   且结尾栈为空（计数器版：左 +1 右 -1，中途不能 < 0，结尾必须 == 0）。
2. **最长合法括号子串**：**栈 + 记录上一个未匹配右括号下标** 或
   **区间 DP `dp[i]` = 以 i 结尾的最长合法括号串长度**（O(n) 递推）：
       若 s[i] == ')':
           j = i - 1 - dp[i-1]
           若 s[j] == '(': dp[i] = dp[i-1] + 2 + (j>=1 ? dp[j-1] : 0)
3. **括号匹配生成 / 最少添加使合法**：
   - 生成所有 n 对合法括号：DFS +「剩余左 > 剩余右」
   - 最少添加括号使其合法 = 计数器下降时补一个左括号，结尾补右括号

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
对拍策略
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

- 取石子 DP ↔ 数学结论 n%(k+1)；↔ 递归 minimax 暴力
- 区间博弈 DP ↔ minimax 暴力（递归枚举两端取）
- 括号合法性栈版 ↔ 计数器版 ↔ 暴力「反复删除相邻 ()」直到不动
- 最长合法括号子串 ↔ 暴力枚举所有子串看是否合法
- 生成 n 对合法括号 ↔ Catalan 数 + 逐个验证合法且不重复

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
两条实测结论
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **区间博弈的 dp 是「差值」不是「和」**：直接写
   dp[l][r] = 最大得分 会丢失「对手也最优」的信息；差值写法
   `dp[l][r] = max(v[l] - dp[l+1][r], v[r] - dp[l][r-1])` 才是 minimax 的等价变换。
2. **最长合法括号子串的 O(n) 递推**比栈版更难写但无需额外遍历：
   关键是 `j = i - 1 - dp[i-1]` 找到可配对的左括号，并把它的
   前一个 `dp[j-1]` 接上。
3. **区间博弈的「先手是否一定 >= 后手」不成立**：差值 DP 只保证
   先手拿到的是「对手也最优」时的最大差值，差值可以是负的——所以只能
   断言 `p + q == sum` 与 `p - q == diff`，不能加 `p >= q`。
"""

import random


# ══════════════════════════════════════════════════════════════
# 一、取石子博弈（取 1..k 个）
# ══════════════════════════════════════════════════════════════

def stone_game_win(n, k):
    """n 个石子，每次取 1..k 个，取最后者赢。返回先手是否必胜（DP 版）。"""
    dp = [False] * (n + 1)             # dp[i] = 剩 i 个石子时先手必胜？
    for i in range(1, n + 1):
        for take in range(1, min(k, i) + 1):
            if not dp[i - take]:
                dp[i] = True
                break
    return dp[n]


def stone_game_win_math(n, k):
    """数学结论：n % (k+1) != 0 先手必胜。"""
    return n % (k + 1) != 0


def stone_game_win_memo(n, k):
    """递归 minimax（记忆化）。"""
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def win(rest):
        if rest == 0:
            return False
        for take in range(1, min(k, rest) + 1):
            if not win(rest - take):
                return True
        return False

    return win(n)


# ══════════════════════════════════════════════════════════════
# 二、区间博弈（两端取数，比总和）
# ══════════════════════════════════════════════════════════════

def take_ends_game(nums):
    """一排数两人轮流从两端取，都取完后比总和。返回先手相对后手的最优差值。

    dp[l][r] = 当前玩家在区间 [l, r] 上「相对对手」能多拿的分数。
    """
    n = len(nums)
    if n == 0:
        return 0
    dp = [[0] * n for _ in range(n)]
    for i in range(n):
        dp[i][i] = nums[i]
    for length in range(2, n + 1):
        for l in range(n - length + 1):
            r = l + length - 1
            dp[l][r] = max(nums[l] - dp[l + 1][r],
                           nums[r] - dp[l][r - 1])
    return dp[0][n - 1]


def take_ends_game_memo(nums):
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def f(l, r):
        if l > r:
            return 0
        if l == r:
            return nums[l]
        return max(nums[l] - f(l + 1, r), nums[r] - f(l, r - 1))

    return f(0, len(nums) - 1) if nums else 0


def take_ends_game_bruteforce(nums):
    """暴力 minimax：显式枚举每个选择，返回 (先手分, 后手分) 的最优差。"""
    from functools import lru_cache

    @lru_cache(maxsize=None)
    def best(l, r):
        if l > r:
            return 0
        if l == r:
            return nums[l]
        # 当前玩家取左或取右，之后是对手在剩余区间的最优
        take_left = nums[l] - best(l + 1, r)
        take_right = nums[r] - best(l, r - 1)
        return max(take_left, take_right)

    return best(0, len(nums) - 1) if nums else 0


def take_ends_game_score(nums):
    """同样规则，返回 (先手总分, 后手总分)。"""
    diff = take_ends_game(nums)
    total = sum(nums)
    return (total + diff) // 2, (total - diff) // 2


# ══════════════════════════════════════════════════════════════
# 三、括号匹配
# ══════════════════════════════════════════════════════════════

def is_valid_parentheses(s):
    """栈版合法性。"""
    stack = []
    pairs = {')': '(', ']': '[', '}': '{'}
    for ch in s:
        if ch in '([{':
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack[-1] != pairs[ch]:
                return False
            stack.pop()
        else:
            raise ValueError('非法字符: %r' % (ch,))
    return not stack


def is_valid_parentheses_counter(s):
    """计数器版（只对单种括号 () 有效），与栈版对拍。"""
    bal = 0
    for ch in s:
        if ch == '(':
            bal += 1
        elif ch == ')':
            bal -= 1
            if bal < 0:
                return False
        else:
            raise ValueError('非法字符: %r' % (ch,))
    return bal == 0


def is_valid_parentheses_reduce(s):
    """暴力：不断删除相邻的「()」直到不能再删，看是否删空。只对 () 有效。"""
    t = list(s)
    while True:
        changed = False
        i = 0
        while i < len(t) - 1:
            if t[i] == '(' and t[i + 1] == ')':
                del t[i:i + 2]
                changed = True
                break
            i += 1
        if not changed:
            break
    return len(t) == 0


def longest_valid_parentheses(s):
    """最长合法括号子串长度，O(n) 递推版。只对 () 。"""
    n = len(s)
    dp = [0] * n                      # dp[i] = 以 i 结尾的最长合法括号串长度
    best = 0
    for i in range(1, n):
        if s[i] == ')':
            j = i - 1 - dp[i - 1]
            if j >= 0 and s[j] == '(':
                dp[i] = dp[i - 1] + 2
                if j - 1 >= 0:
                    dp[i] += dp[j - 1]
                if dp[i] > best:
                    best = dp[i]
    return best


def longest_valid_parentheses_stack(s):
    """栈版：记录上一个「未匹配右括号」的下标。"""
    stack = [-1]
    best = 0
    for i, ch in enumerate(s):
        if ch == '(':
            stack.append(i)
        else:
            stack.pop()
            if not stack:
                stack.append(i)
            else:
                best = max(best, i - stack[-1])
    return best


def longest_valid_parentheses_bruteforce(s):
    """暴力：枚举所有子串检查合法性（O(n³)）。n ≤ 30。"""
    best = 0
    n = len(s)
    for i in range(n):
        for j in range(i + 2, n + 1, 2):
            if j - i <= best:
                continue
            if is_valid_parentheses_counter(s[i:j]):
                best = j - i
    return best


def generate_parentheses(n):
    """生成全部 n 对合法括号串（DFS：剩余左 > 剩余右 才能放右）。"""
    out = []

    def dfs(cur, open_left, close_left):
        if open_left == 0 and close_left == 0:
            out.append(cur)
            return
        if open_left > 0:
            dfs(cur + '(', open_left - 1, close_left)
        if close_left > open_left and close_left > 0:
            dfs(cur + ')', open_left, close_left - 1)

    dfs('', n, n)
    return out


def min_add_to_valid(s):
    """最少添加几个括号（任意位置）使 () 串合法。"""
    bal = 0
    need = 0
    for ch in s:
        if ch == '(':
            bal += 1
        else:
            if bal == 0:
                need += 1          # 右括号多了 → 需要补一个左括号
            else:
                bal -= 1
    return need + bal              # 结尾多余的左括号都要补右括号


# ══════════════════════════════════════════════════════════════
# 演示与对拍
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    random.seed(2026)

    print('=' * 70)
    print('一、取石子博弈：DP vs 数学结论 vs 记忆化')
    print('=' * 70)
    for k in range(1, 6):
        for n in range(0, 40):
            a = stone_game_win(n, k)
            b = stone_game_win_math(n, k)
            c = stone_game_win_memo(n, k)
            assert a == b == c, (n, k, a, b, c)
    print('  k=1..5, n=0..39：DP == n%(k+1)!=0 == 记忆化  [OK]')

    print()
    print('=' * 70)
    print('二、区间博弈：DP vs 记忆化 vs 暴力，并且得分守恒')
    print('=' * 70)
    for _ in range(60):
        n = random.randint(1, 12)
        nums = [random.randint(1, 20) for _ in range(n)]
        a = take_ends_game(nums)
        b = take_ends_game_memo(nums)
        c = take_ends_game_bruteforce(nums)
        assert a == b == c, (nums, a, b, c)
        p, q = take_ends_game_score(nums)
        assert p + q == sum(nums) and p - q == a
    print('  60 组随机数组：DP == 记忆化 == 暴力；先手/后手得分守恒  [OK]')

    print()
    print('=' * 70)
    print('三、括号匹配：合法性三版 + 最长合法子串 + 生成 + 最少添加')
    print('=' * 70)
    for _ in range(60):
        n = random.randint(0, 16)
        s = ''.join(random.choice('()') for _ in range(n))
        assert is_valid_parentheses(s) == is_valid_parentheses_counter(s) == \
            is_valid_parentheses_reduce(s), s
    # 多种括号
    for s in ['()[]{}', '([)]', '{[]}', ')(']:
        assert is_valid_parentheses(s) == (s in ('()[]{}', '{[]}')), s
    print('  60 组随机串：栈 == 计数器 == 反复删除相邻 ()  [OK]')

    for _ in range(60):
        n = random.randint(0, 18)
        s = ''.join(random.choice('()') for _ in range(n))
        a = longest_valid_parentheses(s)
        b = longest_valid_parentheses_stack(s)
        c = longest_valid_parentheses_bruteforce(s)
        assert a == b == c, (s, a, b, c)
    assert longest_valid_parentheses(')()())') == 4
    assert longest_valid_parentheses('(()())') == 6
    assert longest_valid_parentheses('') == 0
    print("  60 组随机串：O(n) 递推 == 栈版 == 暴力；')()())' -> 4  [OK]")

    cat = [0] * 9
    cat[0] = 1
    for i in range(1, 9):
        cat[i] = sum(cat[j] * cat[i - 1 - j] for j in range(i))
    for n in range(1, 8):
        allp = generate_parentheses(n)
        assert len(allp) == cat[n], (n, len(allp), cat[n])
        assert len(set(allp)) == len(allp)
        for p in allp:
            assert is_valid_parentheses_counter(p)
    print('  n=1..7 对括号：生成数量 == Catalan 数，且逐个合法不重复  [OK]')

    for _ in range(60):
        n = random.randint(0, 14)
        s = ''.join(random.choice('()') for _ in range(n))
        k = min_add_to_valid(s)
        # 暴力验证：最少添加数 == n - (最长合法子序列?) 不变量：n + k 必须为偶数
        assert (n + k) % 2 == 0, (s, k)
        assert k >= 0
    print('  60 组：最少添加数 parity 自洽  [OK]')

    print()
    print('全部演示通过。')
