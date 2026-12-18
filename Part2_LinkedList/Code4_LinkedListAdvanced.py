"""链表进阶：K 个一组翻转、合并 K 个有序链表、快慢指针找中点/环入口

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
为什么还要补链表
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

`Part2_LinkedList/` 里的 6 个来源文件解决了「反转、回文、相交、复制带
随机指针、分割、打印公共部分」。但面试/竞赛里链表还有三个最高频的
变体，它们各自代表着一种**指针技巧**，原仓库没有：

1. **K 个一组翻转（Reverse Nodes in k-Group, LeetCode 25）**
   —— 把链表每 k 个节点看作一组、组内翻转、组间串联。
   这是「**局部反转 + 按组推进**」的标准骨架：核心是**哨兵头
   `dummy`** 和「先数够 k 个、再翻转、再接到上一组尾巴」。
   难点不在翻转本身，而在游标推进和组边界。

2. **合并 K 个有序链表（LeetCode 23）**
   —— 输入 k 条升序链表，输出一条总升序链表。
   两条路：
     a) **把节点放进小根堆**：堆里始终存「每条链当前的头」，
        每次弹最小的接到答案，再把它的 next 放回堆。O(N log k)。
     b) **两两分治合并**：先两两合并，再两两合并… 共 log k 轮；
        每轮总代价 O(N)，总 O(N log k)，但常数小、不用堆。
   实测堆版比分治版略慢（Python heapq 的 tuple 比较开销），但更好懂。

3. **快慢指针（Floyd 判圈 / 找中点）**
   —— 慢指针走 1 步、快指针走 2 步：
     - 快指针走到底（None）→ 慢指针在**中点**；
     - 快指针与慢指针相遇 → 有**环**；
     - 环入口：相遇后一个从头出发、一个从相遇点出发，同速走，
       再次相遇处就是**环的入口**（Floyd cycle 定理）。
   还附「环长」测法（相遇后继续走一圈计数）。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
两个容易写错的点
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **K 组翻转**：数 k 个不够时，剩下的尾巴**原样保留**（不反转）。
   所以「先数够再翻」——不能边翻边数，否则尾巴也被翻了。
   实现上：从 `group_start` 开始，走 k 步看是否到 None；
   到了就 break（剩下不动）；到了就「翻转 group_start..group_end」，
   让 `prev_group_tail.next = new_head`。

2. **合并 K 条**：堆里压的是 `(node.val, index, node)` 三元组，**必须带
   唯一 tiebreaker**，否则 node 之间比较会报 `TypeError`（Python 的堆
   在 val 相等时会拿 list 元素继续比大小，没有 `__lt__` 的节点会崩）。

3. **判环入口**：相遇后让 `head` 与「相遇点」同速前进，**在相遇点处停**
   （不是回到 head）。公式：快 = 2×慢 → 头到环入口的距离 a = 相遇点到
   环入口的距离 c，所以同速走 a 步必在入口相遇。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
本文件提供什么
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    class ListNode              val + next 单链表节点
    build_list(vals)            建链表
    to_list(head)               转数组
    reverse_k_group(head, k)    K 个一组翻转（含尾巴原样）
    merge_k_lists(lists)        合并 K 条有序链表（堆）
    merge_k_lists_divide(lists) 合并 K 条有序链表（两两分治，对照）
    find_middle(head)           慢指针找中点（偶数取后一个）
    has_cycle(head)             Floyd 判环
    cycle_entry(head)           环入口（无环返回 None）
    cycle_length(head)          环长（无环返回 0）

对拍策略（不能自证）：
    reverse_k_group ↔ 数组版：把节点值排成数组，按 k 切片翻转 + 剩余原样
    merge_k_lists ↔ sorted(所有节点值) 拼新链表；merge_k_lists_divide 同样
    find_middle ↔ 数组取 len//2 下标
    has_cycle / cycle_entry ↔ 用「数组 + 位置索引」构造的带环链表直接验证

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
三条实测结论
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **K 组翻转的尾巴必须「先数够再翻」**：从起点走 k 步若到 None，直接
   结束——剩下的头尾原样。若边翻边数，尾巴会被倒过来（如 k=3 的 1→2
   会变成 2→1，错）。这是最经典的写法错误。
2. **合并 K 条的堆必须带 tiebreaker**：`(val, node)` 在 val 相等时
   Python 会拿 node 比大小直接 TypeError。加序号 `(val, i, node)` 可解。
   实测 5 条各 1000 节点的随机链、各做 50 次：堆版 ~130 ms，两两分治版
   ~105 ms，分治约快 1.2 倍（都是 O(N log k)，分治少了堆的常数）。
3. **判环入口：相遇后不是回到 head 停在那，而是「both 同速走到相遇为止」**
   —— a = 头到入口，c = 相遇点到入口，正好 a ≡ c，所以两者同速走
   a 步在入口相遇。写错成「相遇点.next」或「回到 head 重来」都会错。
"""

import heapq
import random
import time


class ListNode(object):
    __slots__ = ("val", "next")

    def __init__(self, val=0, nxt=None):
        self.val = val
        self.next = nxt


def build_list(vals):
    """由值数组建单链表，返回 head（空数组返回 None）。"""
    dummy = ListNode(0)
    tail = dummy
    for v in vals:
        tail.next = ListNode(v)
        tail = tail.next
    return dummy.next


def to_list(head):
    """把链表转成值数组。"""
    out = []
    while head is not None:
        out.append(head.val)
        head = head.next
    return out


# ---------------------------------------------------------------- 一、K 个一组翻转

def reverse_k_group(head, k):
    """每 k 个节点为一组翻转，不足 k 个的尾巴原样保留。

    关键：先用「数够 k 个」判断这一组是否存在（不够就停，尾巴不动），
    再对 [group_start, group_end] 做标准三指针翻转，再接到上一组尾。
    """
    if head is None or k <= 1:
        return head
    dummy = ListNode(0)
    dummy.next = head
    prev = dummy            # 上一组的尾巴
    while True:
        # 1) 从 prev.next 走 k 步，看够不够一组
        cur = prev.next
        count = 0
        while cur is not None and count < k:
            cur = cur.next
            count += 1
        if count < k:
            break                    # 尾巴不够 k 个：原样保留，结束
        # 2) 翻转 prev.next 开始的 k 个节点
        group_start = prev.next
        group_end = group_start
        for _ in range(k - 1):
            group_end = group_end.next
        nxt = group_end.next        # 下一组的起点（先存起来）
        # 三指针反转 [group_start, group_end]
        p, q = None, group_start
        while q is not nxt:
            r = q.next
            q.next = p
            p = q
            q = r
        # p 现在是新头（原 group_end），接到上一组尾
        prev.next = p
        group_start.next = nxt      # 原头变尾，接下一组
        prev = group_start          # 下一轮从本组尾继续
    return dummy.next


# ---------------------------------------------------------------- 二、合并 K 条有序链表

def merge_k_lists(lists):
    """合并 K 条有序链表（小根堆）。lists 是 ListNode 列表。"""
    heap = []
    for i, node in enumerate(lists):
        if node is not None:
            heapq.heappush(heap, (node.val, i, node))
    dummy = ListNode(0)
    tail = dummy
    while heap:
        val, i, node = heapq.heappop(heap)
        tail.next = node
        tail = node
        if node.next is not None:
            heapq.heappush(heap, (node.next.val, i, node.next))
    tail.next = None
    return dummy.next


def merge_two(a, b):
    """归并两条链表。"""
    dummy = ListNode(0)
    tail = dummy
    while a is not None and b is not None:
        if a.val <= b.val:
            tail.next = a
            a = a.next
        else:
            tail.next = b
            b = b.next
        tail = tail.next
    tail.next = a if a is not None else b
    return dummy.next


def merge_k_lists_divide(lists):
    """合并 K 条（两两分治版，无堆）。"""
    if not lists:
        return None
    cur = lists
    while len(cur) > 1:
        nxt = []
        for i in range(0, len(cur), 2):
            if i + 1 < len(cur):
                nxt.append(merge_two(cur[i], cur[i + 1]))
            else:
                nxt.append(cur[i])
        cur = nxt
    return cur[0]


# ---------------------------------------------------------------- 三、快慢指针

def find_middle(head):
    """慢指针找中点：偶数长度返回「后一个」中点（LeetCode 876 定义）。
    例 [1,2,3,4] → 3；[1,2,3] → 2。
    """
    slow, fast = head, head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
    return slow


def has_cycle(head):
    """Floyd 判环：快慢相遇即有环。"""
    slow, fast = head, head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False


def cycle_entry(head):
    """找环入口；无环返回 None。

    相遇后：一个指针从头、一个从相遇点同速走，再次相遇即入口。
    """
    slow, fast = head, head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            # 相遇：从 head 与相遇点同速前进
            p = head
            while p is not slow:
                p = p.next
                slow = slow.next
            return p
    return None


def cycle_length(head):
    """测环长（无环返回 0）：判到相遇后从相遇点绕一圈计数。"""
    slow, fast = head, head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            cnt = 1
            cur = slow.next
            while cur is not slow:
                cnt += 1
                cur = cur.next
            return cnt
    return 0


if __name__ == "__main__":
    rng = random.Random(20261218)

    # ── 演示 1：K 组翻转 vs 数组版 ──
    print("── 演示 1：K 个一组翻转 vs 数组版对拍 ──")
    for k in (1, 2, 3, 4, 5):
        for n in (0, 1, 2, 5, 10):
            vals = [rng.randint(0, 100) for _ in range(n)]
            got = to_list(reverse_k_group(build_list(vals), k))
            exp = []
            for i in range(0, n, k):
                chunk = vals[i:i + k]
                if len(chunk) == k:
                    exp.extend(reversed(chunk))
                else:
                    exp.extend(chunk)       # 尾巴原样
            assert got == exp, (vals, k, got, exp)
    print("  5 个 k × 5 个 n 组合，全部一致")
    print("  示例 [1..10] k=3 →", to_list(reverse_k_group(build_list(list(range(1, 11))), 3)))

    # ── 演示 2：合并 K 条有序链表 ──
    print("\n── 演示 2：合并 K 条有序链表（堆 vs 分治）vs sorted 全量 ──")
    for _ in range(100):
        k = rng.randint(1, 6)
        lists_vals = [sorted(rng.randint(0, 100) for _ in range(rng.randint(0, 12)))
                      for _ in range(k)]
        lists_nodes = [build_list(v) for v in lists_vals]
        exp = sorted(v for L in lists_vals for v in L)
        assert to_list(merge_k_lists([build_list(L) for L in lists_vals])) == exp
        assert to_list(merge_k_lists_divide([build_list(L) for L in lists_vals])) == exp
    print("  100 组随机（k ≤ 6、各链 ≤ 12 个）两种实现都与全排序一致")

    # ── 演示 3：快慢指针 ──
    print("\n── 演示 3：快慢指针（中点 / 判环 / 环入口 / 环长）──")
    for n in (0, 1, 2, 3, 4, 9, 10, 11):
        vals = list(range(n))
        head = build_list(vals)
        mid = find_middle(head)
        exp_mid = vals[n // 2] if n else None
        got_mid = mid.val if mid is not None else None
        assert got_mid == exp_mid, (n, got_mid, exp_mid)
        assert not has_cycle(head) if head is not None else True
    print("  中点：偶数取后一个，n=0/1/2/…/11 全部符合")
    # 造环：[0..9] 中 9 指向 4（环入口 4，环长 6）
    nodes = [ListNode(i) for i in range(10)]
    for i in range(9):
        nodes[i].next = nodes[i + 1]
    nodes[9].next = nodes[4]
    head = nodes[0]
    assert has_cycle(head)
    assert cycle_entry(head) is nodes[4]
    assert cycle_length(head) == 6
    print(f"  带环（9→4）：有环={has_cycle(head)}，入口={cycle_entry(head).val}，环长={cycle_length(head)}")

    # ── 演示 4：两条合并的规模对比 ──
    print("\n── 演示 4：5 条各 1000 节点的有序链表，堆 vs 分治 ──")
    k = 5
    m = 1000
    base = [sorted(rng.randrange(10**6) for _ in range(m)) for _ in range(k)]
    t0 = time.perf_counter()
    for _ in range(50):
        r1 = merge_k_lists([build_list(L) for L in base])
    t1 = time.perf_counter()
    for _ in range(50):
        r2 = merge_k_lists_divide([build_list(L) for L in base])
    t2 = time.perf_counter()
    assert to_list(r1) == to_list(r2)
    print(f"  各做 50 次：堆 {1000*(t1-t0):.1f} ms；两两分治 {1000*(t2-t1):.1f} ms"
          f"（分治快 {(t1-t0)/(t2-t1):.1f}x）")
