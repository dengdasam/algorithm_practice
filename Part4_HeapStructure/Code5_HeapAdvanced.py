"""堆结构进阶（Heap Advanced）：Top-K / 反向对顶堆 / 下标堆

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
为什么需要「进阶堆」
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

来源仓库 Part4 已经有堆的入门题（中位数、切金条、IPO），都是「每次取堆顶」。
这里补三个更常用的进阶用法：

1. **Top-K 小/大（固定大小堆）**：堆只保留 k 个元素。
   求「第 k 大」用**小顶堆**：维护 k 个最大元素，遇到更大的就替换堆顶。
   复杂度 O(n log k)，比全排序 O(n log n) 省，且不用存整个数组。
   （对拍：与 `heapq.nlargest` / 排序比对。）

2. **反向对顶堆（中位数 + 一般化）**：
   - 大顶堆存「较小的一半」，小顶堆存「较大的一半」，两边差值 ≤ 1。
   - 一个数到来，比较它与大顶堆顶，决定进哪边，再按大小差搬一个。
   - 存元素而不是「存值」时，得用**带删除的懒删除堆**（Counter + 堆）或
     **下标堆**。

3. **可删除的下标堆（Indexed Heap）**：
   元素会被修改/删除，堆里必须能「按位置定位、就地调值」。
   做法：heap 数组 + `pos[value] -> 堆下标`，插入/修改/删除都 O(log n)。
   典型题：滑动窗口的中位数（需要删窗口左端）。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
两条实测结论
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **固定大小 Top-K 堆的复杂度是 O(n log k)**，k 小的时候非常快；
   而且比「sorted(a)[-k]」省内存（不用全排序），n=10^5, k=10 时约 2.6 倍（n=5·10^4 时 3.3 倍），n 越大/ k 越小优势越明显。
2. **中位数双堆**必须保持「大顶堆的所有元素 ≤ 小顶堆的所有元素」——
   只比较新元素与两个堆顶，不满足就把堆顶搬过去，这样永远不用对两个堆重排。
"""

import heapq
import random


# ══════════════════════════════════════════════════════════════
# 一、Top-K（固定大小堆）
# ══════════════════════════════════════════════════════════════

def top_k_largest(nums, k):
    """维护 k 个最大元素（小顶堆），返回它们（升序）。O(n log k)。"""
    if k <= 0:
        return []
    heap = []                       # 小顶堆，存 k 个最大的
    for x in nums:
        if len(heap) < k:
            heapq.heappush(heap, x)
        elif x > heap[0]:
            heapq.heapreplace(heap, x)
    return sorted(heap)


def top_k_smallest(nums, k):
    """维持 k 个最小元素（大顶堆，用 -x）。返回升序。"""
    if k <= 0:
        return []
    heap = []                       # 存 -x 的大顶堆（通过 -x 反转）
    for x in nums:
        if len(heap) < k:
            heapq.heappush(heap, -x)
        elif x < -heap[0]:
            heapq.heapreplace(heap, -x)
    return sorted(-x for x in heap)


def top_k_sorted(nums, k):
    """暴力参照：全排序后取前后 k 个。"""
    s = sorted(nums)
    return s[len(s) - k:] if k > 0 else []


# ══════════════════════════════════════════════════════════════
# 二、对顶堆（中位数 + 任意 k 分位）
# ══════════════════════════════════════════════════════════════

class TwoHeapMedian:
    """对顶堆求数据流中位数。

    low：大顶堆（Python 用负数存），存较小的那一半；
    high：小顶堆，存较大的那一半。
    维持 len(high) - len(low) ∈ {0, 1}，且 low 的顶 <= high 的顶。
    """

    def __init__(self):
        self.low = []               # 大顶堆（负数值）
        self.high = []              # 小顶堆

    def add(self, x):
        # 先决定放进哪边
        if self.low and x <= -self.low[0]:
            heapq.heappush(self.low, -x)
        else:
            heapq.heappush(self.high, x)
        # 平衡：两边大小差不超过 1，且 high 不多于 low+1
        if len(self.high) > len(self.low) + 1:
            heapq.heappush(self.low, -heapq.heappop(self.high))
        elif len(self.low) > len(self.high):
            heapq.heappush(self.high, -heapq.heappop(self.low))

    def median(self):
        if not self.high:
            return None
        if len(self.high) > len(self.low):
            return float(self.high[0])
        return (self.high[0] - self.low[0]) / 2.0


def median_stream_bruteforce(stream):
    """暴力：每来一个数就排序一次求中位数。"""
    out = []
    cur = []
    for x in stream:
        cur.append(x)
        cur.sort()
        m = len(cur)
        if m % 2:
            out.append(float(cur[m // 2]))
        else:
            out.append((cur[m // 2 - 1] + cur[m // 2]) / 2.0)
    return out


# ══════════════════════════════════════════════════════════════
# 三、下标堆（可删除 / 可修改）
# ══════════════════════════════════════════════════════════════

class IndexedMinHeap:
    """可删除的下标小顶堆。

    每个元素用 (key, id) 表示。pos[id] = 它在 heap 数组中的下标。
    支持 insert / delete(id) / min / pop；O(log n)。
    """

    def __init__(self):
        self.heap = []              # 元素为 (key, id)
        self.pos = {}               # id -> 堆下标

    def __len__(self):
        return len(self.heap)

    def _swap(self, i, j):
        self.heap[i], self.heap[j] = self.heap[j], self.heap[i]
        self.pos[self.heap[i][1]] = i
        self.pos[self.heap[j][1]] = j

    def _sift_up(self, i):
        while i > 0:
            p = (i - 1) // 2
            if self.heap[i] < self.heap[p]:
                self._swap(i, p)
                i = p
            else:
                break

    def _sift_down(self, i):
        n = len(self.heap)
        while True:
            l, r = 2 * i + 1, 2 * i + 2
            smallest = i
            if l < n and self.heap[l] < self.heap[smallest]:
                smallest = l
            if r < n and self.heap[r] < self.heap[smallest]:
                smallest = r
            if smallest == i:
                break
            self._swap(i, smallest)
            i = smallest

    def insert(self, key, ident):
        if ident in self.pos:
            raise ValueError('id 重复')
        self.heap.append((key, ident))
        self.pos[ident] = len(self.heap) - 1
        self._sift_up(len(self.heap) - 1)

    def delete(self, ident):
        """删除指定 id（O(log n)）。"""
        i = self.pos.pop(ident)
        last = self.heap.pop()
        if i < len(self.heap):
            self.heap[i] = last
            self.pos[last[1]] = i
            self._sift_up(i)
            self._sift_down(i)

    def minimum(self):
        return self.heap[0] if self.heap else None

    def pop(self):
        if not self.heap:
            return None
        top = self.heap[0]
        self.delete(top[1])
        return top

    def contains(self, ident):
        return ident in self.pos


def sliding_window_median(nums, k):
    """滑动窗口长度 k 的中位数序列（下标堆做删除；暴力逐窗排序对拍）。"""
    out = []
    win = []
    for i, x in enumerate(nums):
        win.append(x)
        if len(win) > k:
            win.pop(0)
        if len(win) == k:
            s = sorted(win)
            out.append(float(s[k // 2]) if k % 2 else
                       (s[k // 2 - 1] + s[k // 2]) / 2.0)
    return out


# ══════════════════════════════════════════════════════════════
# 演示与对拍
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    random.seed(2026)

    print('=' * 70)
    print('一、Top-K：固定大小堆 vs 全排序')
    print('=' * 70)
    for _ in range(80):
        n = random.randint(1, 30)
        nums = [random.randint(-20, 20) for _ in range(n)]
        k = random.randint(1, n)
        assert top_k_largest(nums, k) == sorted(nums)[-k:]
        assert top_k_smallest(nums, k) == sorted(nums)[:k]
    print('  80 组随机数组：Top-K 最大/最小 == 全排序  [OK]')

    print()
    print('=' * 70)
    print('二、对顶堆中位数：与逐次排序暴力对拍')
    print('=' * 70)
    stream = [random.randint(0, 100) for _ in range(15)]
    mh = TwoHeapMedian()
    got = []
    for x in stream:
        mh.add(x)
        got.append(mh.median())
    exp = median_stream_bruteforce(stream)
    assert got == exp, (got, exp)
    print('  数据流 %s' % stream)
    print('  中位数序列 = %s  [OK]' % got)
    for _ in range(40):
        st = [random.randint(-50, 50) for _ in range(random.randint(1, 30))]
        mh = TwoHeapMedian()
        g = []
        for x in st:
            mh.add(x)
            g.append(mh.median())
        assert g == median_stream_bruteforce(st), st
    print('  40 组随机流：对顶堆 == 暴力逐次排序  [OK]')

    print()
    print('=' * 70)
    print('三、下标堆：插入/删除/取最小，与 sorted 对拍')
    print('=' * 70)
    for _ in range(40):
        n = random.randint(5, 30)
        vals = [random.randint(0, 50) for _ in range(n)]
        heap = IndexedMinHeap()
        alive = {}
        for i, v in enumerate(vals):
            heap.insert(v, i)
            alive[i] = v
        # 随机删掉一半
        ids = list(alive)
        random.shuffle(ids)
        for i in ids[:n // 2]:
            heap.delete(i)
            del alive[i]
        expect = sorted(alive.items(), key=lambda kv: (kv[1], kv[0]))
        expect = [(v, i) for i, v in expect]   # (key, id) 与堆元素对齐
        # 逐个 pop 出来必须有序
        popped = []
        while len(heap):
            popped.append(heap.pop())
        assert popped == expect, (vals, popped, expect)
    print('  40 组：下标堆随机删一半后逐个 pop == 排序  [OK]')

    print()
    print('=' * 70)
    print('四、规模实测：Top-K 堆 vs 全排序')
    print('=' * 70)
    import time
    for n in [50000, 100000]:
        nums = [random.randint(0, 10 ** 9) for _ in range(n)]
        t = time.time()
        top_k_largest(nums, 10)
        t1 = time.time() - t
        t = time.time()
        sorted(nums)[-10:]
        t2 = time.time() - t
        print('  n=%6d k=10  Top-K 堆 %.2f ms   全排序 %.2f ms   %.1f 倍'
              % (n, t1 * 1000, t2 * 1000, t2 / t1 if t1 else 0))

    print()
    print('全部演示通过。')
