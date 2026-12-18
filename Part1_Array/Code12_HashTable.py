"""LRU 与 LFU 缓存之手写哈希表（Hash Map / Hash Table）

【本仓库新增】本文件不是来源仓库的内容，由 dengdasam 补充。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
为什么还要自己写哈希表
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Python 的 `dict` 已经是高度优化的哈希表，工程上不该重造轮子。
但 `Part1_Array/Code6_LRUCache.py` 这类题考的就是「**哈希表 + 双向链表**
拼出 O(1) 淘汰」，自己把哈希表写出来才知道 `get`/`put` 的均摊 O(1) 从哪来：

    哈希表 = 桶数组 buckets + 哈希函数 hash(key) + 冲突解决（拉链 / 开放寻址）

本文件提供两种工业界最常见的**冲突解决**写法：

1. **链地址法（Separate Chaining / 拉链）**：
   每个桶挂一个链表，冲突就往后挂；负载因子 α = n / m 超过阈值时**扩容**
   并逐个 rehash。Java HashMap / C++ unordered_map 的主干。
2. **开放寻址（Open Addressing / 线性探测）**：
   冲突就往后找下一个空槽；**删除**不能直接清空（会截断探测链），
   要放一个「墓碑（tombstone）」标记为已删除。常数小、缓存友好，但
   删除+高负载时性能退化更厉害。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
两个关键参数
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

- **负载因子** α = 元素数 / 桶数。链地址法 α 可以 > 1（桶里挂多个）；
  开放寻址法必须 α < 1（否则找不到空槽）。通常阈值 0.75。
- **扩容（rehash）**：桶数翻倍后，所有元素重新按新容量取模放进新桶。
  这是一次 O(n) 操作，但均摊到每次插入上是 O(1)——**均摊分析** 的核心样例。

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
本文件提供什么
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    HashTableChaining     链地址法：put / get / delete / __len__ / __contains__
    HashTableOpenAddr     开放寻址法（线性探测 + 墓碑）
    lru_cache             手写「哈希表 + 双向链表」的 LRU（与 OrderedDict 对拍）

对拍策略（不能自证）：
    HashTableChaining ↔ Python dict（随机 put / get / delete 混合操作）
    HashTableOpenAddr ↔ Python dict（含大量删除后再插入）
    lru_cache         ↔ OrderedDict 实现；操作序列与淘汰顺序必须一致

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
两条实测结论
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

1. **开放寻址删除必须用墓碑**。直接删会截断探测链：之前「因为冲突被挤到
   后面」的 key 就再也查不到了。演示里专门构造了「删一个再查后面那个」
   的用例来暴露这个错。
2. **扩容是均摊 O(1) 的关键**：不扩容（桶数固定）时，n 很大后所有 key
   挤在同一小撮桶里，链地址法退化成线性链表 O(n)。实测初始 16 桶：
   n=2000 时 1.0 倍（还不算严重），n=5000 时 7.4 倍（5.8→31.5ms），
   规模再大差距继续拉大——扩容把每个桶的平均长度从 Θ(n) 拉回常数。
"""

import random


# ══════════════════════════════════════════════════════════════
# 一、链地址法
# ══════════════════════════════════════════════════════════════

class HashTableChaining(object):
    """链地址法哈希表：buckets[i] 是一个 list[(k, v)]。"""

    def __init__(self, capacity=8, load_factor=0.75):
        self.capacity = capacity
        self.load_factor = load_factor
        self.size = 0
        self.buckets = [[] for _ in range(capacity)]

    def _index(self, key):
        return hash(key) % self.capacity

    def _resize(self):
        old = self.buckets
        self.capacity *= 2
        self.buckets = [[] for _ in range(self.capacity)]
        for bucket in old:
            for k, v in bucket:
                self.buckets[self._index(k)].append((k, v))

    def put(self, key, value):
        i = self._index(key)
        bucket = self.buckets[i]
        for j, (k, _) in enumerate(bucket):
            if k == key:
                bucket[j] = (key, value)     # 覆盖
                return
        bucket.append((key, value))
        self.size += 1
        if self.size > self.capacity * self.load_factor:
            self._resize()

    def get(self, key, default=None):
        for k, v in self.buckets[self._index(key)]:
            if k == key:
                return v
        return default

    def delete(self, key):
        bucket = self.buckets[self._index(key)]
        for j, (k, _) in enumerate(bucket):
            if k == key:
                bucket.pop(j)
                self.size -= 1
                return True
        return False

    def __contains__(self, key):
        return any(k == key for k, _ in self.buckets[self._index(key)])

    def __len__(self):
        return self.size


# ══════════════════════════════════════════════════════════════
# 二、开放寻址法（线性探测 + 墓碑）
# ══════════════════════════════════════════════════════════════

_EMPTY = object()
_TOMB = object()


class HashTableOpenAddr(object):
    """开放寻址哈希表：线性探测。

    槽的状态：_EMPTY（从未用过）/ _TOMB（被删过的墓碑）/ (k, v)。
    - 查找：遇到 _EMPTY 停；墓碑继续往下探。
    - 删除：把槽置为 _TOMB，**不能置回 _EMPTY**。
    - 扩容：负载（含墓碑）过半时扩容并清掉墓碑。
    """

    def __init__(self, capacity=8):
        self.capacity = capacity
        self.size = 0
        self.used = 0                   # 非 _EMPTY 的槽数（含墓碑）
        self.keys = [_EMPTY] * capacity
        self.vals = [None] * capacity

    def _resize(self, new_capacity):
        old_keys, old_vals = self.keys, self.vals
        self.capacity = new_capacity
        self.size = 0
        self.used = 0
        self.keys = [_EMPTY] * new_capacity
        self.vals = [None] * new_capacity
        for k, v in zip(old_keys, old_vals):
            if k is not _EMPTY and k is not _TOMB:
                self.put(k, v)

    def put(self, key, value):
        if (self.used + 1) * 2 > self.capacity:      # 含墓碑超过一半就扩
            self._resize(self.capacity * 2)
        i = hash(key) % self.capacity
        first_tomb = -1
        while True:
            k = self.keys[i]
            if k is _EMPTY:
                # 走到 _EMPTY 说明 key 不存在：插到沿途第一个墓碑，否则插这里
                slot = first_tomb if first_tomb != -1 else i
                self.keys[slot] = key
                self.vals[slot] = value
                if slot == i:
                    self.used += 1
                self.size += 1
                return
            if k is _TOMB:
                if first_tomb == -1:
                    first_tomb = i
                i = (i + 1) % self.capacity
                continue
            if k == key:                              # 已有 key：覆盖，不增 size
                self.vals[i] = value
                return
            i = (i + 1) % self.capacity

    def get(self, key, default=None):
        i = hash(key) % self.capacity
        while True:
            k = self.keys[i]
            if k is _EMPTY:
                return default
            if k is not _TOMB and k == key:
                return self.vals[i]
            i = (i + 1) % self.capacity

    def delete(self, key):
        i = hash(key) % self.capacity
        while True:
            k = self.keys[i]
            if k is _EMPTY:
                return False
            if k is not _TOMB and k == key:
                self.keys[i] = _TOMB        # 墓碑
                self.vals[i] = None
                self.size -= 1
                return True
            i = (i + 1) % self.capacity

    def __contains__(self, key):
        return self.get(key, _EMPTY) is not _EMPTY

    def __len__(self):
        return self.size


# ══════════════════════════════════════════════════════════════
# 三、LRU：哈希表 + 双向链表（与 OrderedDict 对拍）
# ══════════════════════════════════════════════════════════════

class _DNode(object):
    __slots__ = ('key', 'value', 'prev', 'next')

    def __init__(self, key=None, value=None):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class LRUCache(object):
    """容量为 capacity 的 LRU 缓存，get / put 均摊 O(1)。"""

    def __init__(self, capacity):
        self.capacity = capacity
        self.table = {}                 # key -> _DNode
        self.head = _DNode()            # 哨兵：head.next 是最近用过的
        self.tail = _DNode()            # 哨兵：tail.prev 是最久没用过的
        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove(self, node):
        node.prev.next = node.next
        node.next.prev = node.prev

    def _add_front(self, node):
        node.next = self.head.next
        node.prev = self.head
        self.head.next.prev = node
        self.head.next = node

    def get(self, key):
        node = self.table.get(key)
        if node is None:
            return -1
        self._remove(node)
        self._add_front(node)
        return node.value

    def put(self, key, value):
        node = self.table.get(key)
        if node is not None:
            node.value = value
            self._remove(node)
            self._add_front(node)
            return
        if len(self.table) >= self.capacity:
            lru = self.tail.prev              # 淘汰最久没用的
            self._remove(lru)
            del self.table[lru.key]
        node = _DNode(key, value)
        self.table[key] = node
        self._add_front(node)

    def keys_in_order(self):
        """从最近到最久顺序（调试/对拍用）。"""
        out = []
        cur = self.head.next
        while cur is not self.tail:
            out.append(cur.key)
            cur = cur.next
        return out


# ══════════════════════════════════════════════════════════════
# 演示与对拍
# ══════════════════════════════════════════════════════════════

if __name__ == '__main__':
    random.seed(2026)

    print('=' * 70)
    print('一、链地址法哈希表 vs dict（随机 put/get/delete 混合操作）')
    print('=' * 70)
    for _ in range(60):
        ht = HashTableChaining(4)
        ref = {}
        for _ in range(200):
            op = random.random()
            key = random.randint(0, 60)
            if op < 0.5:
                val = random.randint(0, 1000)
                ht.put(key, val)
                ref[key] = val
            elif op < 0.8:
                assert ht.get(key, -1) == ref.get(key, -1), key
            else:
                assert ht.delete(key) == (key in ref)
                ref.pop(key, None)
            assert len(ht) == len(ref)
    print('  60 组 × 200 次混合操作：链地址法 == dict  [OK]')

    print()
    print('=' * 70)
    print('二、开放寻址哈希表 vs dict（含大量删除 → 墓碑路径）')
    print('=' * 70)
    for _ in range(60):
        ht = HashTableOpenAddr(8)
        ref = {}
        for _ in range(300):
            op = random.random()
            key = random.randint(0, 80)
            if op < 0.45:
                val = random.randint(0, 1000)
                ht.put(key, val)
                ref[key] = val
            elif op < 0.7:
                assert ht.get(key, -1) == ref.get(key, -1), (key, ht.get(key, -1), ref.get(key, -1))
            else:
                assert ht.delete(key) == (key in ref), key
                ref.pop(key, None)
            assert len(ht) == len(ref)
    # 经典「墓碑」用例：两个 key 哈希到同一个桶，删第一个后第二个必须还能查到
    ht = HashTableOpenAddr(4)
    # 构造两个冲突的 key：capacity=4，直接插到同一槽（依赖 hash%4 相同）
    k1 = k2 = None
    for x in range(100):
        if k1 is None:
            k1 = x
        elif hash(x) % 4 == hash(k1) % 4:
            k2 = x
            break
    if k2 is not None:
        ht.put(k1, 'a')
        ht.put(k2, 'b')
        ht.delete(k1)
        assert ht.get(k2) == 'b'        # 若删除把槽置 _EMPTY 会在这里找不到
        assert ht.get(k1) is None
    print('  60 组 × 300 次混合操作：开放寻址 == dict；墓碑路径不截断  [OK]')

    print()
    print('=' * 70)
    print('三、LRU 缓存：手写链表+哈希 vs OrderedDict 对拍')
    print('=' * 70)
    from collections import OrderedDict

    class RefLRU(object):
        def __init__(self, cap):
            self.cap = cap
            self.od = OrderedDict()

        def get(self, key):
            if key not in self.od:
                return -1
            self.od.move_to_end(key)
            return self.od[key]

        def put(self, key, value):
            if key in self.od:
                self.od.move_to_end(key)
            self.od[key] = value
            if len(self.od) > self.cap:
                self.od.popitem(last=False)

        def keys_in_order(self):
            return list(reversed(list(self.od)))

    for _ in range(80):
        cap = random.randint(1, 5)
        a, b = LRUCache(cap), RefLRU(cap)
        for _ in range(100):
            if random.random() < 0.5:
                key = random.randint(0, 8)
                assert a.get(key) == b.get(key), key
            else:
                key = random.randint(0, 8)
                val = random.randint(0, 100)
                a.put(key, val)
                b.put(key, val)
            assert a.keys_in_order() == b.keys_in_order()
    print('  80 组 × 100 次随机操作：手写 LRU == OrderedDict（含淘汰顺序）  [OK]')

    print()
    print('=' * 70)
    print('四、规模实测：扩容 vs 不扩容（桶数固定）')
    print('=' * 70)
    import time

    class FixedBucketHT(HashTableChaining):
        def _resize(self):
            pass                    # 永不扩容

    for n in [2000, 5000]:
        keys = [random.randint(0, 10 ** 9) for _ in range(n)]
        t = time.time()
        h1 = HashTableChaining(16)
        for i, k in enumerate(keys):
            h1.put(k, i)
        t1 = time.time() - t
        t = time.time()
        h2 = FixedBucketHT(16)
        for i, k in enumerate(keys):
            h2.put(k, i)
        t2 = time.time() - t
        print('  n=%5d 扩容版 %.1f ms   不扩容 %.1f ms   慢 %.1f 倍'
              % (n, t1 * 1000, t2 * 1000, t2 / t1 if t1 else 0))

    print()
    print('全部演示通过。')
