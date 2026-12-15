# 数据结构与算法 之 python实现

[![CI](https://github.com/dengdasam/algorithm_practice/actions/workflows/ci.yml/badge.svg)](https://github.com/dengdasam/algorithm_practice/actions/workflows/ci.yml)

## 来源与所有权

本仓库是一份**独立维护**的 Python 算法练习代码集。

其中最初的算法示例与配套文档来自：

* **来源仓库**：[lianyingteng/algorithm_practice](https://github.com/lianyingteng/algorithm_practice)
* **来源作者**：[@lianyingteng](https://github.com/lianyingteng)
* 来源仓库最后更新于 2018-03-29

### 权利归属

**这部分内容的著作权完整归原作者所有。**

来源仓库**没有附带任何开源许可证，也没有在 README 中声明授权条款**。按照《伯尔尼公约》
与 GitHub 服务条款的默认规则，未声明许可证即表示**保留所有权利（All Rights Reserved）**，
并不自动授予复制、修改、再分发或商用的许可。因此：

* 本仓库**不对来源代码主张任何著作权**，也不对其重新授权；
* 本仓库的存在目的仅为个人学习、阅读与实践整理；
* 任何人要将这部分内容用于学习以外的用途（尤其是商用或再分发），
  须自行向原作者取得授权；
* 若原作者认为本仓库的存在有不妥之处，请通过 Issue 联系，将立即删除相关内容。

本仓库新增的部分（缺陷修复、示例补充、测试、CI 配置等）同样**不改变**来源内容的授权状态。

详见 [`NOTICE`](NOTICE)。

---

## 维护说明

来源代码写作于 Python 2 时代，共 83 个示例文件、约 5300 行。
本仓库在其基础上做了以下维护，**不改变原有代码的组织方式与教学意图**：

1. **修正运行期错误**：代码里有一批只有在真正调用时才会暴露的问题，统一修掉了，
   例如 `sys.maxSize` → `sys.maxsize`、`cur.data` → `cur.value`、
   未定义的 Java 风格异常、参数名与函数体不一致（`st1` / `str1`）、
   死循环条件（`while cur != head`）、`or` / `and` 写反等。
2. **补齐可运行示例**：每个文件都加了 `__main__` 演示，能直接 `python 文件名.py` 看到输出。
3. **补全半成品**：`Part3_Tree/Code9_SkipList.py` 原本是个骨架（`find` / `findNext` 未定义、
   `append()` 缺参数），已补成可运行的完整跳表。
4. **增加测试**：`tests/` 下用 pytest 做随机对拍，覆盖排序、并查集、KMP、跳表、
   最小生成树、MaxTree、LCA、回文链表，并有一个「全仓库脚本都能跑通」的冒烟测试。
5. **增加 CI**：GitHub Actions 在 Python 3.10 / 3.11 / 3.13 上跑全量测试。

### 本地运行

```bash
# 直接跑某个示例
python Part0_Sort/Code1_QuickSort.py

# 跑测试（需要 pytest）
pip install -r requirements-dev.txt
python -m pytest tests/ -v
```

依赖只有一个：`pytest`。所有示例代码本身只用标准库。

### 已知的风格问题

以下属于来源代码原有的风格，**本仓库未做改动**，以免产生大量无意义的 diff：

* 缩进混用 Tab（原文件全部是 Tab）；
* 排序算法沿用 C/Java 风格：原地修改、返回 `None`、需要显式传 `length` 参数，
  且签名不统一（`bubble/insertion/selection` 要 `(arr, length)`，`merge/quick` 只要 `(arr)`）；
* 类名/方法名大小写不完全符合 PEP 8（如 `unionFindSets`）。

这些在测试里都用兼容方式处理了，读代码时留意即可。

---

## 本仓库新增的内容

> **归属声明**：以下 20 个文件**不属于来源仓库**，由本仓库作者（dengdasam）独立编写。
> 它们同样不改变来源内容的授权状态；如需转载这部分，请注明出处。

来源代码的覆盖面偏窄（图算法缺多源与负权，DP 集中在「背包家族」，
没有区间查询结构，数论、位运算、状态压缩部分完全空白）。补充了五个方向共 20 个文件，
每个都含可运行演示与对拍验证。

### 一、图论补齐（4 个）

| 文件 | 说明 |
|---|---|
| [`Part5_Graph/Code5_Floyd.py`](Part5_Graph/Code5_Floyd.py) | Floyd-Warshall，多源最短路，支持负权边，O(V³) |
| [`Part5_Graph/Code5_BellmanFord.py`](Part5_Graph/Code5_BellmanFord.py) | Bellman-Ford，单源且支持负权边，可检测负权环 |
| [`Part5_Graph/Code5_Tarjan.py`](Part5_Graph/Code5_Tarjan.py) | Tarjan 强连通分量，含缩点，O(V+E) |
| [`Part5_Graph/Code5_AStar.py`](Part5_Graph/Code5_AStar.py) | A\* 启发式搜索，含「扩展节点数」与 Dijkstra 的实测对比 |

补充理由：原有的 7 个图算法全是单源、无负权；Floyd 与 Bellman-Ford 是硬缺口。

### 二、DP 补齐（5 个）

| 文件 | 说明 |
|---|---|
| [`Part6_Recursion_DP/Code9_LIS.py`](Part6_Recursion_DP/Code9_LIS.py) | 最长递增子序列，暴力 / O(n²) / O(n log n) 三种解对照 |
| [`Part6_Recursion_DP/Code9_LCS.py`](Part6_Recursion_DP/Code9_LCS.py) | 最长公共子序列，含滚动数组与「子串 vs 子序列」的区别 |
| [`Part6_Recursion_DP/Code9_EditDistance.py`](Part6_Recursion_DP/Code9_EditDistance.py) | 编辑距离，含操作序列还原 |
| [`Part6_Recursion_DP/Code9_StockTrade.py`](Part6_Recursion_DP/Code9_StockTrade.py) | 股票买卖四题（一次 / 无限次 / 最多两次 / 含冷冻期），状态机 DP |
| [`Part6_Recursion_DP/Code13_BitmaskDP.py`](Part6_Recursion_DP/Code13_BitmaskDP.py) | **状态压缩 DP**：TSP 旅行商、N 皇后（位运算）、棋盘骨牌覆盖、k 等和子集 |

补充理由：原有的 DP 几乎都是「背包类」，缺少序列对齐（LCS/编辑距离）
和状态机（股票）这两大类。状态压缩是第三大类——当状态本身是个**集合**
（去过哪些城市、哪些格子被占）时，必须把集合编码成整数才能当数组下标。

`Code13_BitmaskDP.py` 覆盖四个难度递进的场景：

| 题目 | 状态定义 | 复杂度 |
|---|---|---|
| TSP 旅行商 | `dp[mask][u]` = 已访问 mask、停在 u 的最小代价 | O(2^n · n²) |
| N 皇后 | `cols / diag1 / diag2` 三个整数代替三个布尔数组 | 分支数大幅减少 |
| 棋盘骨牌覆盖 | `dp[mask]` = 本列哪几行被上一列占住 | O(cols · 合法状态对) |
| k 个等和子集 | `dp[mask]` = 已用元素集合是否可达 | O(2^n · n) |

两个实测结论：

1. **状压 DP 不是万能锤子**。「子集和最小差」这道题既有状压解（O(2^n)）
   也有一维背包解（O(n·总和)），实测 n=20 时状压 210ms、背包 1.4ms，
   **背包快 150 倍**。只有状态「必须记住是哪几个元素」时（如 TSP 的访问顺序、
   等和子集的具体分组），才值得付出 2^n 的代价。
2. **N 皇后的位运算版**没有改变算法复杂度（仍是回溯），只是把「三个布尔数组的
   冲突查询」压成「一次位与」。n=12 时 297ms，比朴素数组版常数更小。

### 三、数据结构补齐（4 个）

| 文件 | 说明 |
|---|---|
| [`Part3_Tree/Code10_FenwickTree.py`](Part3_Tree/Code10_FenwickTree.py) | 树状数组，单点修改 + 前缀和，均 O(log n) |
| [`Part3_Tree/Code10_SegmentTree.py`](Part3_Tree/Code10_SegmentTree.py) | 线段树，带懒标记的区间加与区间查询 |
| [`Part1_Array/Code6_LRUCache.py`](Part1_Array/Code6_LRUCache.py) | LRU 缓存，手写双向链表 + 哈希表，另附 OrderedDict 版 |
| [`Part1_Array/Code6_MonotonicStack.py`](Part1_Array/Code6_MonotonicStack.py) | 单调栈，下一个更大/更小、柱状图最大矩形、每日温度 |

补充理由：区间查询结构（树状数组/线段树）原本完全空白。

### 四、数论补齐（4 个，新建 `Part8_Math/`）

| 文件 | 说明 |
|---|---|
| [`Part8_Math/Code11_GCD.py`](Part8_Math/Code11_GCD.py) | 辗转相除、扩展欧几里得（贝祖等式）、模逆元（扩展欧几里得 / 费马小定理两种） |
| [`Part8_Math/Code11_PrimeSieve.py`](Part8_Math/Code11_PrimeSieve.py) | 试除法、埃氏筛、奇数优化筛、线性筛（含最小质因数表）、区间筛、质因数分解 |
| [`Part8_Math/Code11_ModPow.py`](Part8_Math/Code11_ModPow.py) | 快速幂、快速幂取模、矩阵快速幂（斐波那契 O(log n)）、欧拉函数与欧拉降幂 |
| [`Part8_Math/Code11_Combination.py`](Part8_Math/Code11_Combination.py) | 组合数：帕斯卡递推、杨辉三角表、阶乘+逆元、卢卡斯定理 |

补充理由：数论部分原本**完全空白**。根目录虽有一个 `getPower.py` 实现了快速幂，
但不带取模、无 `__main__` 保护，无法用于竞赛/工程场景，
因此本仓库补了一份完整的快速幂取模实现（`Code11_ModPow.py`）。

### 五、位运算补齐（3 个）

| 文件 | 说明 |
|---|---|
| [`Part8_Math/Code12_BitBasics.py`](Part8_Math/Code12_BitBasics.py) | `lowbit`（取最低位的 1）、判断 2 的幂（四种方法）、统计 1 的个数（四种方法：朴素 / Kernighan / 逐字节查表 / `bit_count`） |
| [`Part8_Math/Code12_SubsetEnum.py`](Part8_Math/Code12_SubsetEnum.py) | 子集枚举：二进制枚举（4 种写法对照）、Gosper's Hack 按 popcount 枚举、`sub = (sub-1) & mask` 枚举子集的子集、配套集合操作 |
| [`Part8_Math/Code12_XorTricks.py`](Part8_Math/Code12_XorTricks.py) | 只出现一次的数字 5 题：其余两次 / 其余三次（按位计数 + 状态机）/ 两个落单（lowbit 分组）/ 缺失数字 / 不用 `+` 做加法 |

补充理由：原仓库里位运算只有 `getPower.py`（快速幂），而它本质是幂运算技巧，
不是位运算本身。`lowbit`、2 的幂判定、popcount 是后续「子集枚举」「状态压缩 DP」
以及树状数组的公共基础，缺了这层，那些算法只能照抄不能推导。
`Code12_SubsetEnum.py` 与 `Code12_XorTricks.py` 是在这三个基础工具之上，
补的「位运算的两大实战场景」：用整数表示集合、用异或做抵消。

`Code12_BitBasics.py` 里附带三条**实测反直觉结论**（不照抄教科书）：

1. **Kernighan 法在 Python 里稠密时反而比朴素法慢**。它的复杂度是 O(1 的个数)，
   但每轮要做 `x-1` 和 `&` 两次大整数运算，而朴素法只做 `x & 1` 和 `>>= 1`。
   实测 `2^20000 - 1`：Kernighan 28ms vs 朴素 6ms。只有在 1 稀疏时它才快
   （`2^20000`：0.002ms vs 8ms）。C 语言里位运算都编译成单条指令，才符合教科书的描述。
2. **逐字节查表在 Python 里并不输给朴素法**（稠密时快约 4.6 倍，因为循环次数少 8 倍），
   它只是赢不了 C 层的 `bit_count`。
3. **`x.bit_count()` 无论稀疏稠密都是微秒级**，实际工程应当直接用它。

`Code12_SubsetEnum.py` 覆盖三层能力：

* **枚举全部子集**：`for mask in range(1 << n)`。内含一个重要优化——
  提取元素时不要用 `mask >> i & 1` 逐位判断（每个子集固定扫 n 位），
  而用「一次取一个 1」（`b = m & -m`），循环次数降到 popcount 次。
* **Gosper's Hack**：按 popcount 枚举固定大小的子集，只遍历 C(n,k) 个值
  而不是 2^n 个。但实测有个反直觉点：**Python 里加速比取决于 k**。
  n=20 时 k=3 快 144 倍，k=10（遍历量只差 5.7 倍）却只有 1.14 倍——
  因为 `bit_count()` 是 C 层实现，暴力筛就算多跑几十万次也不慢。
  Gosper 的真正价值是「不产生废数据」，而非单纯的快。
* **枚举子集的子集**：`sub = (sub - 1) & mask`。这是很多状压 DP 的复杂度来源，
  总量 Σ 2^popcount = 3^n——n=14 实测 478 万步、约 0.5 秒，
  所以这类算法只适合 n ≤ 15。

`Code12_XorTricks.py` 是「只出现一次的数字」五个经典变体：

| 题目 | 做法 | 复杂度 |
|---|---|---|
| 其余都出现两次 | 全部异或，成对抵消 | O(n) / O(1) |
| 其余都出现三次 | 按位统计 1 的个数对 3 取余；另附位状态机法 | O(32n) / O(1) |
| 两个数落单 | 全体异或 → 取 lowbit 分组 → 两组各自异或 | O(n) / O(1) |
| `0..n` 缺一个 | 完整区间与实际数组一起异或 | O(n) / O(1) |
| 不用 `+` 做加法 | `a^b` 是进位和，`(a&b)<<1` 是进位 | O(32) / O(1) |

两个易错点已写进注释与演示：

1. **不能用「异或和是否为 0」判断有没有落单的数**。`[0,1,1]` 有一个落单（就是 0），
   `[1,1,2,2]` 没有落单，两者异或和都是 0，无法区分。异或和本身就是答案。
2. **Python 负数会让「不用加号的加法」死循环**。负数是无限长补码，进位会无限左移。
   所以该函数只接受非负整数，并且**必须在循环前用 `a + b > mask` 预判溢出**——
   否则 `(2^32-1) + 1` 会被 `& 0xFFFFFFFF` 静默截断成 0。

### 新增内容的测试

以上 20 个文件都有对应测试，集中在
[`tests/test_added_algorithms.py`](tests/test_added_algorithms.py)，
与测试来源代码的用例分开，便于区分归属。

测试策略同样是「独立对拍」，不是自说自话：

* Floyd ↔ 逐个源点跑 Dijkstra；Bellman-Ford ↔ Floyd
* Tarjan ↔ 暴力求可达集；缩点后必须仍是 DAG
* A\* ↔ 同一网格上的 Dijkstra，代价必须相同
* LIS / LCS / 编辑距离 / 股票 ↔ 各自写成递归暴力版对拍
* 树状数组、线段树 ↔ 朴素数组模拟（含随机区间加）
* LRU ↔ OrderedDict 实现，内部淘汰顺序也必须一致
* 单调栈 ↔ 双重循环暴力
* GCD / LCM ↔ 暴力试除，且与 `math.gcd` 交叉验证
* 扩展欧几里得 ↔ 验证 `a*x + b*y == gcd(a, b)` 恒成立
* 模逆元 ↔ `[0, m)` 暴力枚举；费马版结果须与扩展欧几里得版一致
* 四种素数筛 ↔ `O(n√n)` 试除法；区间筛 ↔ 全区间筛
* 质因数分解 ↔ `O(√n)` 朴素分解
* 快速幂取模 ↔ 内置 `pow(a, b, m)`；矩阵快速幂 ↔ 朴素矩阵连乘
* 组合数 ↔ `math.comb`；卢卡斯定理 ↔ `math.comb(n,k) % p`
* `lowbit` ↔ 暴力逐位查找；枚举出的位集合必须能完整还原原数
* 判断 2 的幂 ↔ 四种方法（`x&(x-1)` / `lowbit` / popcount / 暴力乘 2）互相一致
* popcount ↔ 四种实现互相一致 + `bin(x).count('1')` + `x.bit_count()`
* 负数输入必须一律抛 `ValueError`（Python 整数无固定位宽，负数位模式无限长）
* 全部子集 ↔ 四种实现（二进制 / 逐位检查 / 生成器 / 递归）内容一致，各大小计数 = `C(n,k)`
* Gosper ↔ 暴力筛 `bit_count` + 递归组合枚举；单步须 popcount 守恒且严格递增
* 子集的子集 ↔ 暴力筛 `(s & mask) == s`；总数须等于 `3^n`
* 集合操作 ↔ Python `set` 语义（并 / 交 / 补 / 翻转）
* 只出现一次（两次版）↔ `Counter` 统计
* 只出现一次（三次版）↔ 按位计数 / 位状态机 / `Counter` 三者一致
* 两个落单 ↔ `lowbit` 分组 / `Counter`；非法输入（全成对、三个落单）须报错
* 缺失数字 ↔ `求和相减法`
* 不用 `+` 做加法 ↔ 内置 `+`；负数与 32 位溢出须报错
* TSP ↔ 全排列暴力；还原出的路径必须恰好含每个城市一次，且长度等于答案
* N 皇后 ↔ 朴素布尔数组回溯版，解集必须完全相同；每个解都过合法性校验
* 棋盘覆盖 ↔ 逐格回溯暴力（1×1 到 4×6 全部尺寸）；转置后方案数不变
* k 等和子集 ↔ 桶回溯；另构造「必定有解」的用例，确保不是退化成全 False
* 子集和最小差 ↔ 一维背包（同时暴露状压在这题上并不划算）

---

## 基础篇
### 1. 基本排序算法
* [冒泡排序](https://github.com/dengdasam/algorithm_practice/blob/master/Part0_Sort/Code1_BubbleSort.py "Code1_BubbleSort.py")
* [选择排序](https://github.com/dengdasam/algorithm_practice/blob/master/Part0_Sort/Code1_SelectionSort.py "Code1_SelectionSort.py")
* [插入排序](https://github.com/dengdasam/algorithm_practice/blob/master/Part0_Sort/Code1_InsertionSort.py "Code1_InsertionSort.py")
* [随机快排](https://github.com/dengdasam/algorithm_practice/blob/master/Part0_Sort/Code1_QuickSort.py "Code1_QuickSort.py")
* [归并排序](https://github.com/dengdasam/algorithm_practice/blob/master/Part0_Sort/Code1_MergeSort.py "Code1_MergeSort.py")
* [堆排序](https://github.com/dengdasam/algorithm_practice/blob/master/Part0_Sort/Code1_HeapSort.py "Code1_HeapSort.py")
* [桶排序](https://github.com/dengdasam/algorithm_practice/blob/master/Part0_Sort/Code1_BucketSort.py "Code1_BucketSort.py")

#### 应用
* [最大间隔问题](https://github.com/dengdasam/algorithm_practice/blob/master/Part0_Sort/Code11_MaxGap.py)  求无序数组排序之后 相邻两数的最大差值？`【桶排序思想的应用】 `
* [小和问题](https://github.com/dengdasam/algorithm_practice/blob/master/Part0_Sort/Code11_MinSum.py)  给定一个数组，计算所有小和`【归并排序思想的应用】` 
* [**荷兰国旗问题**](https://github.com/dengdasam/algorithm_practice/blob/master/Part0_Sort/Code11_NetherlandsFlag.py)  小于的放在左边、等于的放在中间、大于的放在右边`【快排划分的应用】`
* [**查找无序数组前k个最小的数**](https://github.com/dengdasam/algorithm_practice/blob/master/Part0_Sort/Code11_heapSort.py)  该程序基于堆排序思想，建立大小为k的大根堆。`注： 该问题的最优解是下节中的BFPRT算法` 

### 2. KMP、Manacher、BFPRT
* [**KMP算法**](https://github.com/dengdasam/algorithm_practice/blob/master/Part0_Sort/Code2_KMP.py) `解决字符串匹配问题`
* [**Manacher算法**](https://github.com/dengdasam/algorithm_practice/blob/master/Part0_Sort/Code2_Manacher.py) `解决最长回文子串问题`
* [**BFPRT算法**](https://github.com/dengdasam/algorithm_practice/blob/master/Part0_Sort/Code2_BFPRT.py) `查找无序数组中第k小的数`
#### 应用
* [最短扩增序列（包含两个输入序列）](https://github.com/dengdasam/algorithm_practice/blob/master/Part0_Sort/Code21_KMP_ShortestHaveTwice.py)  `【基于KMP的next数组构建】`

### 3. 数据结构

**数组结构** <br>

* [使用数组实现栈结构](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code3_Array_To_Stack.py)
* [使用数组实现队列结构](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code3_Array_To_Queue.py)
* [实现可以输出栈中最小值的栈结构](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code3_GetMinStack.py)
* [两个栈实现队列结构](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code3_Stack_To_Queue.py)
* [**两个队列实现栈结构**](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code3_Queue_To_Stack.py)
* [**猫狗队列**](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code3_CatDogQueue.py) 
* [**设计RandomPool结构**](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code3_RandomPool.py)
* [转圈打印矩阵](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code3_spiralOrderPrintMatrix.py) 
* [螺旋填数](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/helixWriteNumber.py) 
* [Z字形打印矩阵](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code3_ZigZagPrintMatrix.py)
* [行列排好序的矩阵中找数](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code3_FindNumInSortedMatrix.py)
* [岛屿问题](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code4_IsLands.py)
* [**找到无序数组局部最小位置**](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code4_findLessValueIndex.py)  `二分也可用于数组无序的情况`
* [找到有序数组中第一个大于或等于k的数](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code4_BinarySearch.py) `二分`
* [子数组的最大累加和](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code8_MaxSumOfSubArray.py)
* [子矩阵的最大累加和](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code8_MaxSumOfSubMatrix.py)
* [最大的leftMax与rightMax之差的绝对值](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code8_MaxABS.py)
* [无序数组中3数相乘的最大值](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/maxMulValue.py)

**链表结构**<br> 

* [打印两个有序链表的公共部分](https://github.com/dengdasam/algorithm_practice/blob/master/Part2_LinkedList/Code3_PrintCommonPart.py)  `注： Node类中， value和next依附于实例`
* [链表是回文结构？](https://github.com/dengdasam/algorithm_practice/blob/master/Part2_LinkedList/Code3_LinkedListIsPalindrome.py)
* [**链表的Partition过程**](https://github.com/dengdasam/algorithm_practice/blob/master/Part2_LinkedList/Code3_SmallerEqualBigger.py) 
* [复制含有随机指针节点的链表](https://github.com/dengdasam/algorithm_practice/blob/master/Part2_LinkedList/Code3_CopyListWithRandom.py)
* [**寻找两个单链表第一个相交的结点**](https://github.com/dengdasam/algorithm_practice/blob/master/Part2_LinkedList/Code3_FindFirstIntersectNode.py)
* [反转单(双)向链表](https://github.com/dengdasam/algorithm_practice/blob/master/Part2_LinkedList/Code3_ReverseList.py)



**树结构** <br>

* [折纸问题](https://github.com/dengdasam/algorithm_practice/blob/master/Part3_Tree/Code4_PaperFolding.py)
* [**二叉树的先序、中序、后序遍历**](https://github.com/dengdasam/algorithm_practice/blob/master/Part3_Tree/Code4_PreInPosRecur.py) `重点是非递归实现`
* [较为直观打印二叉树](https://github.com/dengdasam/algorithm_practice/blob/master/Part3_Tree/Code4_PrintTree.py)
* [在二叉树中找到一个节点的后继节点](https://github.com/dengdasam/algorithm_practice/blob/master/Part3_Tree/Code4_GetNextNode.py)
* [**前缀树**](https://github.com/dengdasam/algorithm_practice/blob/master/Part3_Tree/Code5_TrieTree.py) `处理字符串常用的数据结构`
* [**Morris遍历**](https://github.com/dengdasam/algorithm_practice/blob/master/Part3_Tree/Code8_Morris.py) `遍历二叉树的神级方法`
* [跳表结构](https://github.com/dengdasam/algorithm_practice/blob/master/Part3_Tree/Code9_SkipList.py)
* [找到二叉树中的最大搜索二叉子树](https://github.com/dengdasam/algorithm_practice/blob/master/Part3_Tree/Code9_FindMaxBST.py) `后序遍历的改写`
* [**找到二叉树中符合搜索二叉树条件的最大拓扑结构**](https://github.com/dengdasam/algorithm_practice/blob/master/Part3_Tree/Code9_BSTMaxTopoSize.py) `后序遍历的改写`
* [判断一颗二叉树是否是平衡二叉树](https://github.com/dengdasam/algorithm_practice/blob/master/Part3_Tree/Code9_IsBalance.py)  `后序遍历的改写`
* [在二叉树中找到两个节点的最近公共祖先](https://github.com/dengdasam/algorithm_practice/blob/master/Part3_Tree/lowestAncestor.py)



**堆结构** <br>

* [**随时找到数据流的中位数**](https://github.com/dengdasam/algorithm_practice/blob/master/Part4_HeapStructure/Code4_MedianHolder.py) `P462`
* [切金条问题：**最小分割代价**](https://github.com/dengdasam/algorithm_practice/blob/master/Part4_HeapStructure/Code4_LessMoney.py)
* [**如何使得项目获得收益最大化**](https://github.com/dengdasam/algorithm_practice/blob/master/Part4_HeapStructure/Code4_IPO.py) `涉及python的类的继承`



**图结构** <br>

* [图的定义](https://github.com/dengdasam/algorithm_practice/blob/master/Part5_Graph/Code5_DefineGraph.py)
* [图的宽度优先遍历](https://github.com/dengdasam/algorithm_practice/blob/master/Part5_Graph/Code5_BFS.py)
* [图的深度优先遍历](https://github.com/dengdasam/algorithm_practice/blob/master/Part5_Graph/Code5_DFS.py)
* [拓扑排序算法](https://github.com/dengdasam/algorithm_practice/blob/master/Part5_Graph/Code5_TopologySort.py)
* [最小生成树 - Kruskal算法](https://github.com/dengdasam/algorithm_practice/blob/master/Part5_Graph/Code5_Kruskal.py) `加边法`
* [最小生成树 - Prim算法](https://github.com/dengdasam/algorithm_practice/blob/master/Part5_Graph/Code5_Prim.py) `加点法`
* [求单源最短路径 - Dijkstra算法](https://github.com/dengdasam/algorithm_practice/blob/master/Part5_Graph/Code5_Dijkstra.py)


**其他重要知识** <br>

* [**并查集结构**](https://github.com/dengdasam/algorithm_practice/blob/master/Code4_UnionFindSet.py)
* [**窗口最大值和最小值的更新结构**](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code8_SlidingWindowMaxArray.py)
	 * [最大值减去最小值小于或等于num的子数组数量](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code8_SubArrayNumber.py)

* [构建数组的MaxTree](https://github.com/dengdasam/algorithm_practice/blob/master/Part3_Tree/Code8_MaxTreeOfArray.py)
* [**最大子矩阵的的大小**](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code8_MaxRecSize.py)
* [**蓄水池算法**](https://github.com/dengdasam/algorithm_practice/blob/master/Part1_Array/Code8_GetKNumsRand.py)
* [位运算-快速N次方](https://github.com/dengdasam/algorithm_practice/blob/master/getPower.py)


**字符串问题** <br>

* [判断两个字符串是否互为变形词](https://github.com/dengdasam/algorithm_practice/blob/master/Part7_StringQuestion/Code8_IsDeformation.py)
* [判断两个字符串是否互为旋转词](https://github.com/dengdasam/algorithm_practice/blob/master/Part7_StringQuestion/Code8_IsRatation.py)
* [**反转字符串**](https://github.com/dengdasam/algorithm_practice/blob/master/Part7_StringQuestion/Code8_rotateWord.py)
* [**最长无重复子串的长度**](https://github.com/dengdasam/algorithm_practice/blob/master/Part7_StringQuestion/maxUnique.py)

**数论** `【本仓库新增】` <br>

* [**GCD 与扩展欧几里得**](Part8_Math/Code11_GCD.py) 辗转相除、贝祖等式 `a*x+b*y=gcd(a,b)`、模逆元
* [**素数筛**](Part8_Math/Code11_PrimeSieve.py) 试除法 / 埃氏筛 / 线性筛（含 spf 表）/ 区间筛 / 质因数分解
* [**快速幂取模**](Part8_Math/Code11_ModPow.py) 二进制拆分、矩阵快速幂加速斐波那契、欧拉降幂
* [**组合数**](Part8_Math/Code11_Combination.py) 帕斯卡递推 / 阶乘+逆元 / 卢卡斯定理

**位运算** `【本仓库新增】` <br>

* [**位运算基础**](Part8_Math/Code12_BitBasics.py) `lowbit` 取最低位的 1、判断 2 的幂、统计 1 的个数（朴素 / Kernighan / 查表 / `bit_count`）
* [**子集枚举**](Part8_Math/Code12_SubsetEnum.py) 二进制枚举、Gosper's Hack 按 popcount 枚举、`sub = (sub-1) & mask` 枚举子集的子集（O(3^n)）
* [**只出现一次的数字**](Part8_Math/Code12_XorTricks.py) 异或抵消：其余两次 / 其余三次 / 两个落单 / 缺失数字 / 不用 `+` 做加法

### 4. 算法基础

**递归** <br>

`函数的递归过程是函数自己调用自己的过程。 基本思想：把一个规模大的问题，转化成若干个规模小的子问题，并且大问题和其子问题的解决策略是一致的（同一种方法）。 递归函数必须有明确的结束条件！`

* [求阶乘](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_r_Factorial.py)
* [汉诺塔问题](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_r_Hanio.py)
* [**打印一个字符串所有子序列**](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_r_PrintAllSubSequence.py)
* [**全排列**](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_r_PrintAllPermutation.py)
* [斐波那契系列问题](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_Fibonacci.py)
* [最小路径和](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_MinPathSum.py)

* **换钱问题**
	 * [**换钱的最少货币数1**](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_MinCoinNum.py)
	 * [**换钱的最少货币数2**](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_MinCoinNum_2.py)
	 * [**换钱的方法数**](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_CoinMethodNum.py)

* [**完全背包问题**](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_Knapsack.py)
* [**用递归函数逆序栈**](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_r_reverseStack.py)

**动态规划** <br>

`动态规划是一种分阶段求解决策问题的数学思想。 三个重要的概念： 最优子结构、 边界、 状态转移公式。 动态规划利用自底向上的递推方式，实现时间和空间上的额最优化。`

* [斐波那契系列问题](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_Fibonacci.py)
* [**最小路径和**](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_MinPathSum.py)

* **换钱问题**
	 * [**换钱的最少货币数1**](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_MinCoinNum.py)
	 * [**换钱的最少货币数2**](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_MinCoinNum_2.py)
	 * [**换钱的方法数**](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_CoinMethodNum.py)

* [**完全背包问题**](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code7_Knapsack.py)
* [**邮局选址问题**](https://github.com/dengdasam/algorithm_practice/blob/master/Part6_Recursion_DP/Code8_MinDistance.py)
* [**状态压缩 DP**](Part6_Recursion_DP/Code13_BitmaskDP.py) `【本仓库新增】` TSP 旅行商 / N 皇后位运算 / 棋盘骨牌覆盖 / k 等和子集
