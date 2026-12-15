"""数据结构随机对拍：并查集 / KMP / 跳表"""
import os
import random
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# 并查集在根目录
sys.path.insert(0, ROOT)
# KMP 在 Part0_Sort
sys.path.insert(0, os.path.join(ROOT, "Part0_Sort"))
# 跳表在 Part3_Tree
sys.path.insert(0, os.path.join(ROOT, "Part3_Tree"))

from Code4_UnionFindSet import unionFindSets          # noqa: E402
from Code2_KMP import getIndexOf, getNextArray        # noqa: E402


# ------------------------- 并查集 -------------------------

def test_并查集_随机合并与查询():
    """随机合并/查询，与朴素「集合列表」实现对照"""
    for _ in range(30):
        n = random.randint(1, 40)
        ufs = unionFindSets()
        ufs.makeSets(list(range(n)))

        # 朴素参照：groups[i] 表示元素 i 所在集合的编号
        groups = list(range(n))

        for _ in range(80):
            a, b = random.randrange(n), random.randrange(n)
            if random.random() < 0.5:
                ufs.union(a, b)
                ga, gb = groups[a], groups[b]
                if ga != gb:
                    for i in range(n):
                        if groups[i] == gb:
                            groups[i] = ga

            x, y = random.randrange(n), random.randrange(n)
            assert ufs.isSameSet(x, y) == (groups[x] == groups[y])


def test_并查集_集合大小正确():
    """合并后集合大小应与实际元素数一致"""
    n = 50
    ufs = unionFindSets()
    ufs.makeSets(list(range(n)))

    for _ in range(60):
        a, b = random.randrange(n), random.randrange(n)
        ufs.union(a, b)

    # 用 isSameSet 统计每个代表集合的真实大小，再与 setSize 对比
    for i in range(n):
        same = [j for j in range(n) if ufs.isSameSet(i, j)]
        assert ufs.setSize(i) == len(same), f"元素 {i} 的集合大小不对"


def test_并查集_空值安全():
    ufs = unionFindSets()
    ufs.makeSets([1, 2])
    assert ufs.union(None, 1) is None
    assert ufs.isSameSet(None, 1) is False


# ------------------------- KMP -------------------------

def _naive_index_of(st1, match):
    """朴素子串查找，作为 KMP 的标准答案"""
    return st1.find(match)


def test_next数组性质():
    """next 数组必须满足 0<=next[i]<=i，且 next[0]==-1"""
    for _ in range(100):
        n = random.randint(1, 12)
        s = "".join(random.choice("abc") for _ in range(n))
        nxt = getNextArray(s)
        assert nxt[0] == -1
        for i in range(len(nxt)):
            assert -1 <= nxt[i] <= i, f"next 数组越界：{s} -> {nxt}"


def test_KMP与内置find一致():
    """300 组随机字符串，KMP 结果必须与 Python str.find 完全一致"""
    for _ in range(300):
        n1 = random.randint(0, 25)
        n2 = random.randint(1, 6)
        st1 = "".join(random.choice("abc") for _ in range(n1))
        match = "".join(random.choice("abc") for _ in range(n2))

        assert getIndexOf(st1, match) == _naive_index_of(st1, match), \
            f"st1={st1!r} match={match!r}"


def test_KMP经典用例():
    cases = [
        ("abcabcababaccc", "ab", 0),      # 首次出现在开头
        ("abcabcababaccc", "abcab", 0),   # 前缀本身命中
        ("aaaaa", "aa", 0),
        ("abc", "d", -1),
        ("mississippi", "issip", 4),
        ("", "a", -1),
    ]
    for st1, match, expect in cases:
        assert getIndexOf(st1, match) == expect


# ------------------------- 跳表 -------------------------

def test_跳表与set对拍():
    from Code9_SkipList import SkipList

    for _ in range(20):
        sl = SkipList()
        ref = set()

        for _ in range(150):
            v = random.randint(0, 60)
            op = random.random()

            if op < 0.55:
                sl.add(v)
                ref.add(v)
            elif op < 0.8:
                assert sl.delete(v) == (v in ref)
                ref.discard(v)
            else:
                assert sl.contains(v) == (v in ref)

            assert sl.items() == sorted(ref)
            assert sl.size == len(ref)


def test_跳表删除到空():
    from Code9_SkipList import SkipList

    sl = SkipList()
    for v in range(10):
        sl.add(v)
    assert sl.size == 10

    for v in range(10):
        assert sl.delete(v) is True
    assert sl.size == 0
    assert sl.items() == []
    assert sl.delete(0) is False


# ------------------------- 前缀树 -------------------------

def test_前缀树_search_空串与None():
    """回归：search 早期版本写作 len(str1) == None，该条件恒为假，
    导致空串不提前返回 False 而是走完空循环返回 node.end > 0。"""
    from Code5_TrieTree import Trie

    trie = Trie()
    trie.insert("abc")

    assert trie.search("abc") is True
    assert trie.search("ab") is False
    assert trie.search("") is False
    assert trie.search(None) is False


def test_前缀树_与set对拍():
    """随机插入/查询/删除，与 Python set 的成员判定对照"""
    from Code5_TrieTree import Trie

    rng = random.Random(2026)
    alphabet = "abc"

    for _ in range(20):
        trie = Trie()
        ref = set()
        inserts = []          # via 统计的是「插入次数」，不是去重后的词数

        for _ in range(40):
            word = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 4)))
            trie.insert(word)
            ref.add(word)
            inserts.append(word)

        for _ in range(60):
            word = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 4)))
            assert trie.search(word) == (word in ref)

        # prefixNumber 返回 node.via，即「插入过多少次以该前缀开头的词」
        for _ in range(20):
            prefix = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 2)))
            assert trie.prefixNumber(prefix) == len(
                [w for w in inserts if w.startswith(prefix)]
            )
