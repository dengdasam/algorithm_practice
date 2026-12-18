# 数据结构与算法（Python 实现）

[![CI](https://github.com/dengdasam/algorithm_practice/actions/workflows/ci.yml/badge.svg)](https://github.com/dengdasam/algorithm_practice/actions/workflows/ci.yml)

## 目录

| 章节 | 内容 |
|---|---|
| [来源与所有权](#来源与所有权) | 来源仓库、作者、权利归属 |
| [维护说明](#维护说明) | 本仓库做了哪些修复与补充、如何本地运行 |
| [新增内容](#本仓库新增的内容) | 38 个新增文件逐一说明、测试策略 |
| [基础篇](#基础篇) | 排序、字符串、数据结构、算法基础 |

---

## 来源与所有权

本仓库是一份**独立维护**的 Python 算法练习代码集。

其中最初的算法示例与配套文档来自：

- **来源仓库**：[lianyingteng/algorithm_practice](https://github.com/lianyingteng/algorithm_practice)
- **来源作者**：[@lianyingteng](https://github.com/lianyingteng)
- **最后更新**：2018-03-29

### 权利归属

**这部分内容的著作权完整归原作者所有。**

来源仓库**没有附带任何开源许可证，也没有在 README 中声明授权条款**。按照《伯尔尼公约》与 GitHub 服务条款的默认规则，未声明许可证即表示**保留所有权利（All Rights Reserved）**，并不自动授予复制、修改、再分发或商用的许可。因此：

- 本仓库**不对来源代码主张任何著作权**，也不对其重新授权；
- 本仓库的存在目的仅为个人学习、阅读与实践整理；
- 任何人要将这部分内容用于学习以外的用途（尤其是商用或再分发），须自行向原作者取得授权；
- 若原作者认为本仓库的存在有不妥之处，请通过 Issue 联系，将立即删除相关内容。

本仓库新增的部分（缺陷修复、示例补充、测试、CI 配置等）同样**不改变**来源内容的授权状态。详见 [`NOTICE`](NOTICE)。

---

## 维护说明

来源代码写作于 Python 2 时代，共 83 个示例文件、约 5300 行。本仓库在其基础上做了以下维护，**不改变原有代码的组织方式与教学意图**：

1. **修正运行期错误**：代码里有一批只有在真正调用时才会暴露的问题，统一修掉了，例如 `sys.maxSize` → `sys.maxsize`、`cur.data` → `cur.value`、未定义的 Java 风格异常、参数名与函数体不一致（`st1` / `str1`）、死循环条件（`while cur != head`）、`or` / `and` 写反等。
2. **补齐可运行示例**：每个文件都加了 `__main__` 演示，能直接 `python 文件名.py` 看到输出。
3. **补全半成品**：`Part3_Tree/Code9_SkipList.py` 原本是个骨架（`find` / `findNext` 未定义、`append()` 缺参数），已补成可运行的完整跳表。
4. **增加测试**：`tests/` 下用 pytest 做随机对拍，覆盖排序、并查集、KMP、跳表、最小生成树、MaxTree、LCA、回文链表，并有一个「全仓库脚本都能跑通」的冒烟测试。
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

- 缩进混用 Tab（原文件全部是 Tab）；
- 排序算法沿用 C/Java 风格：原地修改、返回 `None`、需要显式传 `length` 参数，且签名不统一（`bubble/insertion/selection` 要 `(arr, length)`，`merge/quick` 只要 `(arr)`）；
- 类名/方法名大小写不完全符合 PEP 8（如 `unionFindSets`）。

这些在测试里都用兼容方式处理了，读代码时留意即可。

---

## 本仓库新增的内容

> **归属声明**：以下 38 个文件**不属于来源仓库**，由本仓库作者（dengdasam）独立编写。它们同样不改变来源内容的授权状态；如需转载这部分，请注明出处。

来源代码的覆盖面偏窄（图算法缺多源与负权，DP 集中在「背包家族」，没有区间查询结构，数论、位运算、状态压缩、区间 DP 部分完全空白）。补充了七个方向共 38 个文件，每个都含可运行演示与对拍验证。

### 一、图论补齐（7 个）

| 文件 | 说明 |
|---|---|
| [`Part5_Graph/Code5_Floyd.py`](Part5_Graph/Code5_Floyd.py) | Floyd-Warshall，多源最短路，支持负权边，O(V³) |
| [`Part5_Graph/Code5_BellmanFord.py`](Part5_Graph/Code5_BellmanFord.py) | Bellman-Ford，单源且支持负权边，可检测负权环 |
| [`Part5_Graph/Code5_Tarjan.py`](Part5_Graph/Code5_Tarjan.py) | Tarjan 强连通分量，含缩点，O(V+E) |
| [`Part5_Graph/Code5_AStar.py`](Part5_Graph/Code5_AStar.py) | A\* 启发式搜索，含「扩展节点数」与 Dijkstra 的实测对比 |
| [`Part5_Graph/Code5_Bipartite.py`](Part5_Graph/Code5_Bipartite.py) | **二分图判定**（染色 / 扩展域并查集 / 暴力三版对拍）＋**匈牙利算法**最大匹配 ＋ König 最小顶点覆盖 |
| [`Part5_Graph/Code6_UnionFind.py`](Part5_Graph/Code6_UnionFind.py) | **并查集完整版**：按秩合并 + 路径压缩、递归版对照、带权（差值 / 异色）并查集、离线删除逆序加点 |
| [`Part5_Graph/Code7_RollbackDSU.py`](Part5_Graph/Code7_RollbackDSU.py) | **可撤销并查集与离线动态连通性**：按 size 合并不压缩 + snapshot/rollback；时间线段树分治（边在 [l,r] 有效）与暴力 BFS 对拍 |

**补充理由**：原有的 7 个图算法全是单源、无负权；Floyd 与 Bellman-Ford 是硬缺口。二分图与并查集是「图结构 + 图论」的两个必补空白：判定二分图只有染色法一种思路讲不透，配上并查集版和暴力版才能交叉验证；来源仓库只在根目录有一个 dict 版 `Code4_UnionFindSet.py`，算上路径减半、按秩合并、带权、离线删除才是竞赛里真正在用的完整版。

`Code5_Bipartite.py` 与 `Code6_UnionFind.py` 两篇互相咬合：

- **二分图 ⇔ 无奇环**：染色法 O(V+E)，任选未染色点染 0，沿边染相反色；遇到「已染色且同色」的邻点即奇环。并查集版是**扩展域**写法：把每个点 `u` 复制成 `(u, u+n)`，每条边 `(u,v)` 做 `union(u, v')`、`union(u', v)`，一旦 `find(u) == find(u+n)` 就是矛盾。
- **匈牙利算法** O(V·E)：对每个左点 DFS 找增广路（右点没被占，或占用右点的左点能让位），找到就把路径上匹配边与非匹配边互换。König 定理：**最大匹配数 = 最小顶点覆盖数**，由匹配从「未匹配左点」沿交替路构造最小覆盖并逐条边验证。
- **带权并查集**：`diff[x]` 维护 `value(x) - value(parent[x])`，`union_diff(x, y, d)` 加入约束 `value(y) - value(x) = d`；`union_opposite` 维护异或关系（x 与 y 异色）。查询必须在 `find` 压缩后做，直接读 `weight[x]` 是到旧父的值。
- **离线删除**：并查集不能撤销「删点」，所以离线倒着做——先把 deletes 里所有点假删，在剩余点上建并查集；再倒序处理 `i = k-1 .. 0`：先回答「删掉 deletes[0..i] 之后」的 `queries[i]`，再把 `deletes[i]` 连同它与已存在邻点的边 union 回来。

四条实测结论：

1. **染色 / 扩展域并查集 / 暴力 2^n 枚举三方一致**（5 个典型用例 + 60 组随机小图）。n=1000 的随机二分图染色只需 0.8ms 级——判定是线性的。
2. **匈牙利算法实测远快于最坏 O(V·E)**：n=200/500/1000、每点约 5 条边的随机二分图，耗时 1.1 / 6.3 / 27.5ms，匹配数 198 / 497 / 993；40 组 n_left ≤ 6 随机图与 `max_matching_bruteforce` 以及 König 最小顶点覆盖全部一致。
3. **路径压缩 + 按秩合并的差距随规模拉开**：n=10^4 / 5·10^4 / 10^5 随机边，压缩版 5.5 / 36.0 / 80.1ms，朴素（无压缩无按秩）110.7 / 2675.8 / 12199.5ms，**152 倍**（n=10^5）。
4. **并查集版判二分图的一个坑**：`union(a, b)` 在「已在同集合」时返回 False 并不代表失败/矛盾——4 环就是靠这层误判被否掉的。判矛盾必须每条边后统一查 `find(u) == find(u+n)`，而不是看 union 的返回值。

`Code7_RollbackDSU.py` 接着补「可撤销」：既然 `Code6` 的并查集不可逆（路径压缩改结构、合并丢历史），需要回溯的算法（DFS 回溯、线段树分治、离线动态连通性）就只能换一种——**按 size 合并、不压缩、改动记栈**，`snapshot/rollback` 精确回到任意时刻。三条结论：

- 带撤销版在 n=10^5、2 万次随机 union 下比带路径压缩版慢约 1.3～2 倍（同一量级），用这点代价换来 O(1) 回滚。
- **`union` 失败（已连通）绝不能 push 历史**，否则 snapshot 的栈长对不上、回滚会弹掉正确修改。
- **迭代 DFS 里叶子节点也要压 exit**：演示 3（V=7、T=20、12 条区间边、20 个查询）最初只有 19/20 一致，原因是叶子自己也会 union 边、不压 exit 就泄漏给兄弟叶子；改成任何节点进入后都先压 exit，20/20 一致。

### 二、DP 补齐（10 个）

| 文件 | 说明 |
|---|---|
| [`Part6_Recursion_DP/Code9_LIS.py`](Part6_Recursion_DP/Code9_LIS.py) | 最长递增子序列，暴力 / O(n²) / O(n log n) 三种解对照 |
| [`Part6_Recursion_DP/Code9_LCS.py`](Part6_Recursion_DP/Code9_LCS.py) | 最长公共子序列，含滚动数组与「子串 vs 子序列」的区别 |
| [`Part6_Recursion_DP/Code9_EditDistance.py`](Part6_Recursion_DP/Code9_EditDistance.py) | 编辑距离，含操作序列还原 |
| [`Part6_Recursion_DP/Code9_StockTrade.py`](Part6_Recursion_DP/Code9_StockTrade.py) | 股票买卖四题（一次 / 无限次 / 最多两次 / 含冷冻期），状态机 DP |
| [`Part6_Recursion_DP/Code13_BitmaskDP.py`](Part6_Recursion_DP/Code13_BitmaskDP.py) | **状态压缩 DP**：TSP 旅行商、N 皇后（位运算）、棋盘骨牌覆盖、k 等和子集 |
| [`Part6_Recursion_DP/Code14_MatrixChain.py`](Part6_Recursion_DP/Code14_MatrixChain.py) | **区间 DP 第一篇**：矩阵链乘，含加括号方案还原与贪心反例 |
| [`Part6_Recursion_DP/Code15_StoneMerge.py`](Part6_Recursion_DP/Code15_StoneMerge.py) | **区间 DP 第二篇**：石子合并，环形版与四边形不等式优化（O(n²)），与矩阵链乘并排对照 |
| [`Part6_Recursion_DP/Code16_DigitDP.py`](Part6_Recursion_DP/Code16_DigitDP.py) | **数位 DP**：按位构造并带上界 tight，相邻不同 / 数位和 / 含某数字（直接版 + 容斥版） |
| [`Part6_Recursion_DP/Code17_TreeDP.py`](Part6_Recursion_DP/Code17_TreeDP.py) | **树形 DP**：最大权独立集（含方案还原）、最小点覆盖、树形背包（连通选 k 点）、树的直径（树形 DP + 两次 BFS + 暴力三方对拍） |
| [`Part6_Recursion_DP/Code18_GameDP.py`](Part6_Recursion_DP/Code18_GameDP.py) | **博弈 DP + 括号匹配**：取石子必胜态 DP ↔ 数学结论、区间取数 minimax 差值 DP、括号合法性/最长合法子串/生成（Catalan）/最少添加 |

**补充理由**：原有的 DP 几乎都是「背包类」，缺少序列对齐（LCS/编辑距离）和状态机（股票）这两大类。状态压缩是第三大类——当状态本身是个**集合**（去过哪些城市、哪些格子被占）时，必须把集合编码成整数才能当数组下标。区间 DP 是第四大类——状态是 `dp[i][j]` 表示的**一段区间**，按区间长度从小到大递推，矩阵链乘是它最经典的入口。

`Code13_BitmaskDP.py` 覆盖四个难度递进的场景：

| 题目 | 状态定义 | 复杂度 |
|---|---|---|
| TSP 旅行商 | `dp[mask][u]` = 已访问 mask、停在 u 的最小代价 | O(2^n · n²) |
| N 皇后 | `cols / diag1 / diag2` 三个整数代替三个布尔数组 | 分支数大幅减少 |
| 棋盘骨牌覆盖 | `dp[mask]` = 本列哪几行被上一列占住 | O(cols · 合法状态对) |
| k 个等和子集 | `dp[mask]` = 已用元素集合是否可达 | O(2^n · n) |

两个实测结论：

1. **状压 DP 不是万能锤子**。「子集和最小差」这道题既有状压解（O(2^n)）也有一维背包解（O(n·总和)），实测 n=20 时状压 210ms、背包 1.4ms，**背包快 150 倍**。只有状态「必须记住是哪几个元素」时（如 TSP 的访问顺序、等和子集的具体分组），才值得付出 2^n 的代价。
2. **N 皇后的位运算版**没有改变算法复杂度（仍是回溯），只是把「三个布尔数组的冲突查询」压成「一次位与」。n=12 时 297ms，比朴素数组版常数更小。

`Code14_MatrixChain.py` 是区间 DP 的第一篇。状态 `dp[i][j]` 表示算 `Ai..Aj` 这一段的最少标量乘法次数，按**区间长度**从 2 递推到 n，每个区间枚举分割点 `k ∈ [i, j-1]`，复杂度 O(n³)。最容易错的地方是维度数组 `p` 的长度是 `n+1` 而不是 n——第 i 个矩阵的形状是 `p[i] × p[i+1]`。

对拍用了三种互不依赖的实现：自底向上 DP、自顶向下记忆化搜索、以及「枚举全部加括号方案 + 栈式求值器逐个算代价」的纯暴力（后者是 Catalan(n-1) 级，只对 n ≤ 10 跑）。另外用 `split` 表还原出最优括号方案后，再交给独立的栈式求值器复核代价，确保还原没错。

三条实测结论：

1. **加括号方式选错能差 3.8 倍**。CLRS 教材的 6 矩阵用例 `p = [30,35,15,5,10,20,25]`，最优 `((A1(A2A3))((A4A5)A6))` 代价 15125，最坏的加括号方式要 58000。结合律只保证结果相同，不保证代价相同。
2. **贪心不保证最优**。随机反例 `p = [11,27,5,6,36,8]`：DP 最优 3893，每步挑「当前最便宜合并」的贪心得到 6210，差 59.5%——局部最便宜的合并会改变后续段的维度形状。
3. **记忆化搜索在这里比自底向上慢约 2 倍**（n=60/80/100 实测倍率 2.13 / 1.89 / 2.07）。常见的「记忆化只算需要的状态」在这里不成立：题目要求整个 `[0, n-1]`，所有 O(n²) 个区间都会被访问，记忆化省不了状态，反而多付递归调用与字典操作。

`Code15_StoneMerge.py` 是区间 DP 的第二篇——**石子合并**，和矩阵链乘同一副骨架，放一起看正合适：

| 对比项 | 矩阵链乘（Code14） | 石子合并（Code15） |
|---|---|---|
| 状态 `dp[i][j]` | 算 `Ai..Aj` 的最少乘法次数 | 合并 `i..j` 堆石子的最少代价 |
| 合并代价项 | `p[i]*p[k+1]*p[j+1]` | `sum(i..j)`，**与 k 无关** |
| 代价是否依赖 k | 依赖（不同切法结果矩阵形状不同） | 不依赖（最后一步总和固定） |
| k 枚举范围 | `i..j-1` | `i..j-1`（相同） |
| 经典优化 | 无（一般情形） | 四边形不等式 → O(n²)（Knuth） |
| 典型变形 | 无 | 环形石子合并（破环成链，O(n³)） |

最容易写错的是两处：合并代价是 `sum(i..j)`（左右堆石子总数），不是 `prefix[j] - prefix[k]`；边界 `dp[i][i] = 0`（单堆不用合并）。另外 `all_merge_orders` 枚举的是**执行顺序**（`(n-1)!` 条），不是括号方案数（Catalan）——互不相交的两次合并交换先后算两种顺序。

四条实测结论：

1. **「代价」和「次数」是两回事**。`[3,4,5]` 两种合并顺序的代价是 19 与 21，合并次数却恒为 `n-1`。很多人把「最小代价」误记成「最少合并次数」，写出随便合的贪心。
2. **贪心不保证最优**。最小反例 `[2,2,1,2]`：DP 最优 14，贪心 15（第一步合并 `2+1=3` 破坏了「2 和 2 先合」的更优结构）。
3. **Knuth 优化实测有效**：与 O(n³) 版随机对拍一致，n=30 约 1.8 倍、n=150 约 7.6 倍、n=500 约 27 倍（n=500：普通 DP 约 3.9 秒 vs Knuth 约 145 毫秒）。
4. **环形转链后 n 翻倍，复杂度仍是 O(n³)**——长度上限是 n 不是 2n，只是起点多了 n 个，常数级变大。

`Code16_DigitDP.py` 是另一条线：**数位 DP**，状态按「整数的十进制位」展开。原型是统计 `[1, N]` 中满足某数位条件的个数，N 可以到 10^18，不能枚举：

- 状态 `dp[pos][tight][约束]`：`pos` 处理到第几位，`tight` 是「前缀是否与 N 完全相同（被上界卡住）」的布尔量——**这就是数位 DP 与普通 DP 唯一的区别**；
- 三道题代表三类约束：**相邻关系**（相邻两位不同，状态带上一位）、**累计量**（各位数字和 = target）、**是否出现过**（含数字 d，另附容斥版对照）；
- 对拍：DP ↔ 记忆化 ↔ 暴力 1..N，容斥版 ↔ 直接版。

一条实测结论（与区间 DP 相反）：**数位 DP 的状态数很小，两种写法耗时在同一量级**（位数 18 时 0.25 ms vs 0.31 ms，差在常数倍），选哪个看可读性——记忆化版几乎能照抄递推式；而区间 DP（Code14）要求算出整张 O(n²) 表，记忆化反而慢约 2 倍。

一个数位 DP 最常踩的坑：**前导零必须单独处理**。把「首位取 0」当成数字 0 记进 `prev`，会让 `10` 这种「第二位正好是 0、上一位也被当作 0」的数被误判为相邻相同。正确做法是加 `started` 标志，前导零阶段不更新 `prev`。

`Code17_TreeDP.py` 补的是第四条 DP 线——**树形 DP**：状态挂在树的节点上，按后序把儿子的结果汇总给父亲。四个模型：

| 模型 | 状态 | 转移 | 复杂度 |
|---|---|---|---|
| 最大权独立集（没有上司的舞会） | `dp[u][0/1]`：u 不选 / 选 | `dp[u][0]=Σmax(dp[v][0],dp[v][1])`；`dp[u][1]=w[u]+Σdp[v][0]` | O(n) |
| 最小点覆盖 | `dp[u][0/1]` | `dp[u][0]=Σdp[v][1]`；`dp[u][1]=1+Σmin(dp[v][0],dp[v][1])` | O(n) |
| 树形背包（选 k 个点且连通、含根） | `dp[u][j]`：u 子树选 j 个 | 合并儿子做卷积 `dp[u][j+i] = max(dp[u][j]+dp[v][i])` | O(n·k²) |
| 树的直径 | `deep[u]` = u 往下的最长链 | 每个 u 取两条最长儿子的链相加，全局最大；另配两次 BFS 法 | O(n) |

三条实测结论：

1. **递归写法在链上会爆栈**——n=10^5 的链超过 Python 默认递归深度 1000，所以这里的「后序」是**显式栈的迭代版**（先序拿一个 order，倒着走就是后序）。n=10^5 链的直径 99.9 ms 跑完，不爆栈。
2. **树形背包复杂度 O(n·k²) 不是 O(n·k)**：合并每个儿子相当于一次卷积，k 接近 n 时接近 O(n³)；但 k 通常远小于 n，n=400 时 k=10/30/60 分别 1.7 / 3.7 / 9.4 ms。
3. **直径的三个写法互相印证**：树形 DP ↔ 两次 BFS（任意点→最远点 a→最远点 b）↔ 全点对暴力，在 40 组随机带权树上三者一致，且直径端点间的路径长度恒等于直径值。

树形 DP 与「区间 DP / 状压 / 数位」并排，DP 的四个维度（序列区间、集合状态、数位、树上）就齐了。

### 三、数据结构补齐（12 个）

| 文件 | 说明 |
|---|---|
| [`Part3_Tree/Code10_FenwickTree.py`](Part3_Tree/Code10_FenwickTree.py) | 树状数组，单点修改 + 前缀和，均 O(log n) |
| [`Part3_Tree/Code10_SegmentTree.py`](Part3_Tree/Code10_SegmentTree.py) | 线段树，带懒标记的区间加与区间查询 |
| [`Part3_Tree/Code11_TreeDiameter.py`](Part3_Tree/Code11_TreeDiameter.py) | **树的直径与中心**：树形 DP / 两次 BFS / 暴力三方对拍，直径路径还原、中心与半径 |
| [`Part3_Tree/Code12_LCA.py`](Part3_Tree/Code12_LCA.py) | **树上 LCA**：倍增法（up[k][u] 二分跳）、欧拉序 + 稀疏表 RMQ、暴力三方对拍；链树边界 |
| [`Part1_Array/Code6_LRUCache.py`](Part1_Array/Code6_LRUCache.py) | LRU 缓存，手写双向链表 + 哈希表，另附 OrderedDict 版 |
| [`Part1_Array/Code6_MonotonicStack.py`](Part1_Array/Code6_MonotonicStack.py) | 单调栈，下一个更大/更小、柱状图最大矩形、每日温度 |
| [`Part1_Array/Code10_PrefixDiff.py`](Part1_Array/Code10_PrefixDiff.py) | **前缀和 & 差分**（互逆）：一维/二维区间求和、区间加、子矩阵加，含互逆验证 |
| [`Part1_Array/Code11_TwoPointers.py`](Part1_Array/Code11_TwoPointers.py) | **双指针**：两数之和（返回所有对且处理重复值）/ 三数之和 / 有序平方排序 / 快慢指针原地移除 / 回文 / 原地合并有序数组 |
| [`Part1_Array/Code12_HashTable.py`](Part1_Array/Code12_HashTable.py) | **手写哈希表**：链地址法（含扩容 rehash）、开放寻址（线性探测 + 墓碑）、哈希表+双向链表 LRU 与 OrderedDict 对拍 |
| [`Part0_Sort/Code12_BinaryAnswer.py`](Part0_Sort/Code12_BinaryAnswer.py) | **二分答案**（拆分数组最小化最大段和 / 最大化最小距离）+ **快速选择**（三路划分，平均 O(n)） |
| [`Part7_StringQuestion/Code9_Palindrome.py`](Part7_StringQuestion/Code9_Palindrome.py) | **回文专题**：Manacher（d1/d2）与中心扩展/暴力三方对拍、最长回文子序列、回文分割最少切刀数 |
| [`Part4_HeapStructure/Code5_HeapAdvanced.py`](Part4_HeapStructure/Code5_HeapAdvanced.py) | **堆进阶**：Top-K 固定大小堆（O(n log k)）、对顶堆中位数、可删除的下标小顶堆 |

**补充理由**：区间查询结构（树状数组/线段树）原本完全空白。

### 四、数论补齐（5 个，新建 `Part8_Math/`）

| 文件 | 说明 |
|---|---|
| [`Part8_Math/Code11_GCD.py`](Part8_Math/Code11_GCD.py) | 辗转相除、扩展欧几里得（贝祖等式）、模逆元（扩展欧几里得 / 费马小定理两种） |
| [`Part8_Math/Code11_PrimeSieve.py`](Part8_Math/Code11_PrimeSieve.py) | 试除法、埃氏筛、奇数优化筛、线性筛（含最小质因数表）、区间筛、质因数分解 |
| [`Part8_Math/Code11_ModPow.py`](Part8_Math/Code11_ModPow.py) | 快速幂、快速幂取模、矩阵快速幂（斐波那契 O(log n)）、欧拉函数与欧拉降幂 |
| [`Part8_Math/Code11_Combination.py`](Part8_Math/Code11_Combination.py) | 组合数：帕斯卡递推、杨辉三角表、阶乘+逆元、卢卡斯定理 |
| [`Part8_Math/Code13_NumberTheoryAdvanced.py`](Part8_Math/Code13_NumberTheoryAdvanced.py) | **数论进阶**：Miller-Rabin 素性判定（12 固定底数，确定性到 3.3×10^24）／扩展中国剩余定理（不互素 + 无解判定）／线性同余方程 ax ≡ b |

**补充理由**：数论部分原本**完全空白**。根目录虽有一个 `getPower.py` 实现了快速幂，但不带取模、无 `__main__` 保护，无法用于竞赛/工程场景，因此本仓库补了一份完整的快速幂取模实现（`Code11_ModPow.py`）。

`Code13_NumberTheoryAdvanced.py` 再往上补「模方程三件套」（都是前一层的直接下游）：

- **Miller-Rabin**：把 n−1 写成 2^s·d，看 a^d 的「二次探针」序列里是否出现 −1/1。12 个固定底数 {2,…,37} 对 n < 3.3×10^24 是确定性判定（对 2^32 只需 {2,7,61}）。实测 0..9999 与试除暴力逐个一致；10^16~10^17 的 1000 个随机数固定 12 底数约 7 ms、随机 20 底数约 10 ms，两者 1000/1000 一致。
- **扩展中国剩余定理**：模数不互素时每合并两条先查 `(a2−a1) % gcd(m1,m2) == 0`，无解返回 None；有解时 x = a1 + m1·k 并更新模数为 lcm。实测 500 组随机（含不互素）与暴力枚举完全一致；`x≡0 (4), x≡1 (6)` 无解，`x≡1 (4), x≡3 (6)` → (9, 12)。互素时 `crt` 与经典构造式 `crt_coprime` 同值。
- **ax ≡ b (mod m)**：g = gcd(a, m) 不整除 b 即无解，否则约到 a'x ≡ b' (mod m/g) 求逆元；300 组随机与暴力枚举一致（如 4x ≡ 1 (6) → None，4x ≡ 2 (6) → x ≡ 2 (mod 3)）。

### 五、位运算补齐（3 个）

| 文件 | 说明 |
|---|---|
| [`Part8_Math/Code12_BitBasics.py`](Part8_Math/Code12_BitBasics.py) | `lowbit`（取最低位的 1）、判断 2 的幂（四种方法）、统计 1 的个数（四种方法：朴素 / Kernighan / 逐字节查表 / `bit_count`） |
| [`Part8_Math/Code12_SubsetEnum.py`](Part8_Math/Code12_SubsetEnum.py) | 子集枚举：二进制枚举（4 种写法对照）、Gosper's Hack 按 popcount 枚举、`sub = (sub-1) & mask` 枚举子集的子集、配套集合操作 |
| [`Part8_Math/Code12_XorTricks.py`](Part8_Math/Code12_XorTricks.py) | 只出现一次的数字 5 题：其余两次 / 其余三次（按位计数 + 状态机）/ 两个落单（lowbit 分组）/ 缺失数字 / 不用 `+` 做加法 |

**补充理由**：原仓库里位运算只有 `getPower.py`（快速幂），而它本质是幂运算技巧，不是位运算本身。`lowbit`、2 的幂判定、popcount 是后续「子集枚举」「状态压缩 DP」以及树状数组的公共基础，缺了这层，那些算法只能照抄不能推导。`Code12_SubsetEnum.py` 与 `Code12_XorTricks.py` 是在这三个基础工具之上，补的「位运算的两大实战场景」：用整数表示集合、用异或做抵消。

`Code12_BitBasics.py` 里附带三条**实测反直觉结论**（不照抄教科书）：

1. **Kernighan 法在 Python 里稠密时反而比朴素法慢**。它的复杂度是 O(1 的个数)，
   但每轮要做 `x-1` 和 `&` 两次大整数运算，而朴素法只做 `x & 1` 和 `>>= 1`。
   实测 `2^20000 - 1`：Kernighan 28ms vs 朴素 6ms。只有在 1 稀疏时它才快
   （`2^20000`：0.002ms vs 8ms）。C 语言里位运算都编译成单条指令，才符合教科书的描述。
2. **逐字节查表在 Python 里并不输给朴素法**（稠密时快约 4.6 倍，因为循环次数少 8 倍），
   它只是赢不了 C 层的 `bit_count`。
3. **`x.bit_count()` 无论稀疏稠密都是微秒级**，实际工程应当直接用它。

`Code12_SubsetEnum.py` 覆盖三层能力：

- **枚举全部子集**：`for mask in range(1 << n)`。内含一个重要优化——
  提取元素时不要用 `mask >> i & 1` 逐位判断（每个子集固定扫 n 位），
  而用「一次取一个 1」（`b = m & -m`），循环次数降到 popcount 次。
- **Gosper's Hack**：按 popcount 枚举固定大小的子集，只遍历 C(n,k) 个值
  而不是 2^n 个。但实测有个反直觉点：**Python 里加速比取决于 k**。
  n=20 时 k=3 快 144 倍，k=10（遍历量只差 5.7 倍）却只有 1.14 倍——
  因为 `bit_count()` 是 C 层实现，暴力筛就算多跑几十万次也不慢。
  Gosper 的真正价值是「不产生废数据」，而非单纯的快。
- **枚举子集的子集**：`sub = (sub - 1) & mask`。这是很多状压 DP 的复杂度来源，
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

### 六、链表进阶（1 个）

| 文件 | 说明 |
|---|---|
| [`Part2_LinkedList/Code4_LinkedListAdvanced.py`](Part2_LinkedList/Code4_LinkedListAdvanced.py) | **链表三技巧**：K 个一组翻转（先数够再翻、尾巴原样）、合并 K 条有序链表（小根堆 vs 两两分治）、快慢指针（中点 / Floyd 判环 / 环入口 / 环长） |

**补充理由**：来源仓库的 6 个链表文件覆盖了反转、回文、相交、随机指针复制、分割，但缺「局部反转 + 按组推进」「多路归并」「快慢指针」这三类最常考也最代表指针技巧的变体。三个都各有一个容易写错的点（尾巴别被翻、堆要带 tiebreaker、环入口要相遇点同速走），实测结论写在文件头。

### 新增内容的测试

以上 38 个文件都有对应测试，集中在
[`tests/test_added_algorithms.py`](tests/test_added_algorithms.py)，
与测试来源代码的用例分开，便于区分归属。

测试策略同样是「独立对拍」，不是自说自话：

- Floyd ↔ 逐个源点跑 Dijkstra；Bellman-Ford ↔ Floyd
- Tarjan ↔ 暴力求可达集；缩点后必须仍是 DAG
- A\* ↔ 同一网格上的 Dijkstra，代价必须相同
- 二分图判定 ↔ 染色法 / 扩展域并查集 / 2^n 暴力三方一致；奇环判据（奇环=False、偶环=True）
- 匈牙利匹配 ↔ 暴力枚举（n_left ≤ 7）；König 最小顶点覆盖须覆盖所有边且大小 == 最大匹配
- 并查集数组版 / 递归版 ↔ BFS 暴力连通块（含 `count` 与 `components()`）；重复 union 返回 False 不重复减 count
- 带权并查集 ↔ 随机生成 value 数组后逐对 `relation` 核对真实差值；矛盾约束返回 False；跨集合 `relation` 抛 `ValueError`
- 带权异色关系 ↔ 独立染色判定对拍；离线删除 ↔ 每删一点重建图暴力（逐步重建 BFS 数连通块）
- 可撤销并查集 ↔ 朴素并查集（随机 union / 查询 / 快照回滚混合序列，逐个断言 `connected` 与 `count`）；离线动态连通性（时间线段树分治）↔ 每时刻重建图 BFS 暴力，另有用例专门防「叶子节点 union 泄漏到兄弟叶子」
- LIS / LCS / 编辑距离 / 股票 ↔ 各自写成递归暴力版对拍
- 树状数组、线段树 ↔ 朴素数组模拟（含随机区间加）
- 链表进阶：K 个一组翻转 ↔ 数组切片翻转（尾巴原样）；合并 K 条（堆 / 分治）↔ 全量排序；快慢指针中点 / 环入口 / 环长 ↔ 数组下标直接验证
- LCA：倍增法与欧拉序 RMQ 均 ↔ 暴力（两条根路径比对）；两者之间也互相对拍；链树 n=2000 验证根的父亲与表上限
- LRU ↔ OrderedDict 实现，内部淘汰顺序也必须一致
- 单调栈 ↔ 双重循环暴力
- 前缀和 ↔ 暴力逐项求和（一维所有区间、二维所有子矩形）；差分 ↔ 逐次区间加暴力，且 diff ↔ prefix 互逆
- 双指针：两数之和（含重复值如 `[1,2,2]` 不遗漏）、三数之和去重 ↔ 三重暴力；平方排序 ↔ `sorted(x*x)`；原地合并 ↔ `sorted(a+b)`
- 二分答案 ↔ 枚举所有切点（或所有组合）暴力；快速选择 ↔ `sorted(arr)[k-1]`，含大量重复值（三路划分）
- 回文：Manacher 半径逐个验证「真回文且不可再扩」+ 与中心扩展/暴力对拍；最长回文子序列 ↔ 记忆化 ↔ 2^n 暴力；回文分割 ↔ 回溯暴力
- 博弈 DP：取石子 ↔ `n%(k+1)!=0` ↔ 记忆化；区间取数 minimax ↔ 记忆化 ↔ 暴力，且先手/后手得分和守恒
- 堆进阶：Top-K 堆 ↔ 全排序；对顶堆中位数 ↔ 逐次排序；下标堆随机删一半后逐个 pop ↔ 排序（重复 id 须报错）
- 树的直径 ↔ 树形 DP / 两次 BFS / 全点对暴力三方一致，端点路径长 == 直径；中心 == 暴力偏心距（路径则偶 1 个 / 奇 2 个）；半径 == ceil(直径/2)
- 手写哈希表（链地址法 / 开放寻址含墓碑）↔ `dict` 随机混合操作；手写 LRU ↔ `OrderedDict`（含淘汰顺序逐次比对）
- 括号：合法性栈/计数器/反复删除三版一致；最长合法子串 O(n) 递推 ↔ 栈版 ↔ 枚举暴力；生成 n 对括号数量 == Catalan 且逐个合法
- GCD / LCM ↔ 暴力试除，且与 `math.gcd` 交叉验证
- 扩展欧几里得 ↔ 验证 `a*x + b*y == gcd(a, b)` 恒成立
- 模逆元 ↔ `[0, m)` 暴力枚举；费马版结果须与扩展欧几里得版一致
- 四种素数筛 ↔ `O(n√n)` 试除法；区间筛 ↔ 全区间筛
- 质因数分解 ↔ `O(√n)` 朴素分解
- 快速幂取模 ↔ 内置 `pow(a, b, m)`；矩阵快速幂 ↔ 朴素矩阵连乘
- 组合数 ↔ `math.comb`；卢卡斯定理 ↔ `math.comb(n,k) % p`
- `lowbit` ↔ 暴力逐位查找；枚举出的位集合必须能完整还原原数
- 判断 2 的幂 ↔ 四种方法（`x&(x-1)` / `lowbit` / popcount / 暴力乘 2）互相一致
- popcount ↔ 四种实现互相一致 + `bin(x).count('1')` + `x.bit_count()`
- 负数输入必须一律抛 `ValueError`（Python 整数无固定位宽，负数位模式无限长）
- 全部子集 ↔ 四种实现（二进制 / 逐位检查 / 生成器 / 递归）内容一致，各大小计数 = `C(n,k)`
- Gosper ↔ 暴力筛 `bit_count` + 递归组合枚举；单步须 popcount 守恒且严格递增
- 子集的子集 ↔ 暴力筛 `(s & mask) == s`；总数须等于 `3^n`
- 集合操作 ↔ Python `set` 语义（并 / 交 / 补 / 翻转）
- 只出现一次（两次版）↔ `Counter` 统计
- 只出现一次（三次版）↔ 按位计数 / 位状态机 / `Counter` 三者一致
- 两个落单 ↔ `lowbit` 分组 / `Counter`；非法输入（全成对、三个落单）须报错
- 缺失数字 ↔ `求和相减法`
- 不用 `+` 做加法 ↔ 内置 `+`；负数与 32 位溢出须报错
- TSP ↔ 全排列暴力；还原出的路径必须恰好含每个城市一次，且长度等于答案
- N 皇后 ↔ 朴素布尔数组回溯版，解集必须完全相同；每个解都过合法性校验
- 棋盘覆盖 ↔ 逐格回溯暴力（1×1 到 4×6 全部尺寸）；转置后方案数不变
- k 等和子集 ↔ 桶回溯；另构造「必定有解」的用例，确保不是退化成全 False
- 子集和最小差 ↔ 一维背包（同时暴露状压在这题上并不划算）
- 树形 DP 最大权独立集 ↔ 2^n 枚举（n ≤ 14）；还原出的选点方案须合法且权和 == 答案
- 树的最小点覆盖 ↔ 2^n 枚举；树形背包（连通选 k 点）↔ 枚举所有 k 点子集判连通
- 树的直径 ↔ 树形 DP / 两次 BFS / 全点对暴力三方一致；直径端点路径长度须 == 直径

---

## 基础篇

### 1. 基本排序算法

- [冒泡排序](Part0_Sort/Code1_BubbleSort.py)
- [选择排序](Part0_Sort/Code1_SelectionSort.py)
- [插入排序](Part0_Sort/Code1_InsertionSort.py)
- [随机快排](Part0_Sort/Code1_QuickSort.py)
- [归并排序](Part0_Sort/Code1_MergeSort.py)
- [堆排序](Part0_Sort/Code1_HeapSort.py)
- [桶排序](Part0_Sort/Code1_BucketSort.py)

#### 应用

- [最大间隔问题](Part0_Sort/Code11_MaxGap.py) 求无序数组排序之后 相邻两数的最大差值？`【桶排序思想的应用】`
- [小和问题](Part0_Sort/Code11_MinSum.py) 给定一个数组，计算所有小和`【归并排序思想的应用】`
- [荷兰国旗问题](Part0_Sort/Code11_NetherlandsFlag.py) 小于的放在左边、等于的放在中间、大于的放在右边`【快排划分的应用】`
- [查找无序数组前 k 个最小的数](Part0_Sort/Code11_heapSort.py) 该程序基于堆排序思想，建立大小为 k 的大根堆。`注：该问题的最优解是下节中的 BFPRT 算法`

### 2. KMP、Manacher、BFPRT

- [KMP 算法](Part0_Sort/Code2_KMP.py) `解决字符串匹配问题`
- [Manacher 算法](Part0_Sort/Code2_Manacher.py) `解决最长回文子串问题`
- [BFPRT 算法](Part0_Sort/Code2_BFPRT.py) `查找无序数组中第 k 小的数`

#### 应用

- [最短扩增序列（包含两个输入序列）](Part0_Sort/Code21_KMP_ShortestHaveTwice.py) `【基于 KMP 的 next 数组构建】`

### 3. 数据结构

#### 数组结构

- [使用数组实现栈结构](Part1_Array/Code3_Array_To_Stack.py)
- [使用数组实现队列结构](Part1_Array/Code3_Array_To_Queue.py)
- [实现可以输出栈中最小值的栈结构](Part1_Array/Code3_GetMinStack.py)
- [两个栈实现队列结构](Part1_Array/Code3_Stack_To_Queue.py)
- [两个队列实现栈结构](Part1_Array/Code3_Queue_To_Stack.py)
- [猫狗队列](Part1_Array/Code3_CatDogQueue.py)
- [设计 RandomPool 结构](Part1_Array/Code3_RandomPool.py)
- [转圈打印矩阵](Part1_Array/Code3_spiralOrderPrintMatrix.py)
- [螺旋填数](Part1_Array/helixWriteNumber.py)
- [Z 字形打印矩阵](Part1_Array/Code3_ZigZagPrintMatrix.py)
- [行列排好序的矩阵中找数](Part1_Array/Code3_FindNumInSortedMatrix.py)
- [岛屿问题](Part1_Array/Code4_IsLands.py)
- [找到无序数组局部最小位置](Part1_Array/Code4_findLessValueIndex.py) `二分也可用于数组无序的情况`
- [找到有序数组中第一个大于或等于 k 的数](Part1_Array/Code4_BinarySearch.py) `二分`
- [子数组的最大累加和](Part1_Array/Code8_MaxSumOfSubArray.py)
- [子矩阵的最大累加和](Part1_Array/Code8_MaxSumOfSubMatrix.py)
- [最大的 leftMax 与 rightMax 之差的绝对值](Part1_Array/Code8_MaxABS.py)
- [无序数组中 3 数相乘的最大值](Part1_Array/maxMulValue.py)
- [二分答案与快速选择](Part0_Sort/Code12_BinaryAnswer.py) `【本仓库新增】` 拆分数组最小最大段和 / 最大化最小距离 / 三路划分 quickselect
- [回文专题](Part7_StringQuestion/Code9_Palindrome.py) `【本仓库新增】` Manacher O(n) / 最长回文子序列 / 回文分割最少刀数
- [博弈 DP 与括号匹配](Part6_Recursion_DP/Code18_GameDP.py) `【本仓库新增】` 取石子必胜态 / 区间取数 minimax / 括号合法性·最长合法子串·Catalan 生成·最少添加
- [前缀和 & 差分](Part1_Array/Code10_PrefixDiff.py) `【本仓库新增】` 一维/二维区间求和、区间加、子矩阵加，含互逆验证
- [双指针](Part1_Array/Code11_TwoPointers.py) `【本仓库新增】` 两数之和（含重复值）/ 三数之和 / 平方排序 / 快慢指针原地移除 / 回文 / 原地合并

#### 链表结构

- [打印两个有序链表的公共部分](Part2_LinkedList/Code3_PrintCommonPart.py) `注：Node 类中 value 与 next依附于实例`
- [链表是回文结构？](Part2_LinkedList/Code3_LinkedListIsPalindrome.py)
- [链表的Partition 过程](Part2_LinkedList/Code3_SmallerEqualBigger.py)
- [复制含有随机指针节点的链表](Part2_LinkedList/Code3_CopyListWithRandom.py)
- [寻找两个单链表第一个相交的结点](Part2_LinkedList/Code3_FindFirstIntersectNode.py)
- [反转单(双)向链表](Part2_LinkedList/Code3_ReverseList.py)
- [链表进阶：K 个一组翻转 / 合并 K 条有序链表 / 快慢指针](Part2_LinkedList/Code4_LinkedListAdvanced.py) `【本仓库新增】`

#### 树结构

- [折纸问题](Part3_Tree/Code4_PaperFolding.py)
- [二叉树的先序、中序、后序遍历](Part3_Tree/Code4_PreInPosRecur.py) `重点是非递归实现`
- [较为直观打印二叉树](Part3_Tree/Code4_PrintTree.py)
- [在二叉树中找到一个节点的后继节点](Part3_Tree/Code4_GetNextNode.py)
- [前缀树](Part3_Tree/Code5_TrieTree.py) `处理字符串常用的数据结构`
- [Morris 遍历](Part3_Tree/Code8_Morris.py) `遍历二叉树的神级方法`
- [跳表结构](Part3_Tree/Code9_SkipList.py)
- [找到二叉树中的最大搜索二叉子树](Part3_Tree/Code9_FindMaxBST.py) `后序遍历的改写`
- [找到二叉树中符合搜索二叉树条件的最大拓扑结构](Part3_Tree/Code9_BSTMaxTopoSize.py) `后序遍历的改写`
- [判断一颗二叉树是否是平衡二叉树](Part3_Tree/Code9_IsBalance.py) `后序遍历的改写`
- [在二叉树中找到两个节点的最近公共祖先](Part3_Tree/lowestAncestor.py)

#### 堆结构

- [随时找到数据流的中位数](Part4_HeapStructure/Code4_MedianHolder.py) `P462`
- [切金条问题：最小分割代价](Part4_HeapStructure/Code4_LessMoney.py)
- [如何使得项目获得收益最大化](Part4_HeapStructure/Code4_IPO.py) `涉及 Python 的类的继承`
- [堆进阶](Part4_HeapStructure/Code5_HeapAdvanced.py) `【本仓库新增】` Top-K 固定堆 / 对顶堆中位数 / 可删除下标堆
- [树的直径与中心](Part3_Tree/Code11_TreeDiameter.py) `【本仓库新增】` 树形 DP / 两次 BFS / 暴力对拍，直径路径、中心与半径
- [树上 LCA](Part3_Tree/Code12_LCA.py) `【本仓库新增】` 倍增法 / 欧拉序 + 稀疏表 RMQ / 暴力对拍
- [手写哈希表与 LRU](Part1_Array/Code12_HashTable.py) `【本仓库新增】` 链地址法 / 开放寻址（墓碑）/ 哈希表+双向链表 LRU

#### 图结构

- [图的定义](Part5_Graph/Code5_DefineGraph.py)
- [图的宽度优先遍历](Part5_Graph/Code5_BFS.py)
- [图的深度优先遍历](Part5_Graph/Code5_DFS.py)
- [拓扑排序算法](Part5_Graph/Code5_TopologySort.py)
- [最小生成树 - Kruskal 算法](Part5_Graph/Code5_Kruskal.py) `加边法`
- [最小生成树 - Prim 算法](Part5_Graph/Code5_Prim.py) `加点法`
- [求单源最短路径 - Dijkstra 算法](Part5_Graph/Code5_Dijkstra.py)
- [二分图判定与最大匹配](Part5_Graph/Code5_Bipartite.py) `【本仓库新增】` 染色 / 扩展域并查集 / 暴力对拍 + 匈牙利算法 + König 最小顶点覆盖
- [并查集完整版](Part5_Graph/Code6_UnionFind.py) `【本仓库新增】` 按秩合并 + 路径压缩 / 带权（差值、异色）/ 离线删除逆序加点
- [可撤销并查集与离线动态连通性](Part5_Graph/Code7_RollbackDSU.py) `【本仓库新增】` 按 size 合并不压缩 + snapshot/rollback；时间线段树分治

#### 其他重要知识

- [并查集结构](Code4_UnionFindSet.py)
- [窗口最大值和最小值的更新结构](Part1_Array/Code8_SlidingWindowMaxArray.py)
- [最大值减去最小值小于或等于 num 的子数组数量](Part1_Array/Code8_SubArrayNumber.py)
- [构建数组的 MaxTree](Part3_Tree/Code8_MaxTreeOfArray.py)
- [最大子矩阵的大小](Part1_Array/Code8_MaxRecSize.py)
- [蓄水池算法](Part1_Array/Code8_GetKNumsRand.py)
- [位运算 - 快速 N 次方](getPower.py)

#### 字符串问题

- [判断两个字符串是否互为变形词](Part7_StringQuestion/Code8_IsDeformation.py)
- [判断两个字符串是否互为旋转词](Part7_StringQuestion/Code8_IsRatation.py)
- [反转字符串](Part7_StringQuestion/Code8_rotateWord.py)
- [最长无重复子串的长度](Part7_StringQuestion/maxUnique.py)

#### 数论

- [GCD 与扩展欧几里得](Part8_Math/Code11_GCD.py) 辗转相除、贝祖等式 `a*x+b*y=gcd(a,b)`、模逆元
- [素数筛](Part8_Math/Code11_PrimeSieve.py) 试除法 / 埃氏筛 / 线性筛（含 spf 表）/ 区间筛 / 质因数分解
- [数论进阶](Part8_Math/Code13_NumberTheoryAdvanced.py) `【本仓库新增】` Miller-Rabin 素性判定 / 扩展中国剩余定理 / 线性同余方程
- [快速幂取模](Part8_Math/Code11_ModPow.py) 二进制拆分、矩阵快速幂加速斐波那契、欧拉降幂
- [组合数](Part8_Math/Code11_Combination.py) 帕斯卡递推 / 阶乘+逆元 / 卢卡斯定理

#### 位运算

- [位运算基础](Part8_Math/Code12_BitBasics.py) `lowbit` 取最低位的 1、判断 2 的幂、统计 1 的个数（朴素 / Kernighan / 查表 / `bit_count`）
- [子集枚举](Part8_Math/Code12_SubsetEnum.py) 二进制枚举、Gosper's Hack 按 popcount 枚举、`sub = (sub-1) & mask` 枚举子集的子集（O(3^n)）
- [只出现一次的数字](Part8_Math/Code12_XorTricks.py) 异或抵消：其余两次 / 其余三次 / 两个落单 / 缺失数字 / 不用 `+` 做加法

### 4. 算法基础

#### 递归

函数的递归过程是函数自己调用自己的过程。基本思想：把一个规模大的问题，转化成若干个规模小的子问题，并且大问题和其子问题的解决策略是一致的（同一种方法）。递归函数必须有明确的结束条件。

- [求阶乘](Part6_Recursion_DP/Code7_r_Factorial.py)
- [汉诺塔问题](Part6_Recursion_DP/Code7_r_Hanio.py)
- [打印一个字符串所有子序列](Part6_Recursion_DP/Code7_r_PrintAllSubSequence.py)
- [全排列](Part6_Recursion_DP/Code7_r_PrintAllPermutation.py)
- [斐波那契系列问题](Part6_Recursion_DP/Code7_Fibonacci.py)
- [最小路径和](Part6_Recursion_DP/Code7_MinPathSum.py)
- 换钱问题
    - [换钱的最少货币数 1](Part6_Recursion_DP/Code7_MinCoinNum.py)
    - [换钱的最少货币数 2](Part6_Recursion_DP/Code7_MinCoinNum_2.py)
    - [换钱的方法数](Part6_Recursion_DP/Code7_CoinMethodNum.py)
- [完全背包问题](Part6_Recursion_DP/Code7_Knapsack.py)
- [用递归函数逆序栈](Part6_Recursion_DP/Code7_r_reverseStack.py)

#### 动态规划

动态规划是一种分阶段求解决策问题的数学思想。三个重要的概念：最优子结构、边界、状态转移公式。动态规划利用自底向上的递推方式，实现时间和空间上的最优化。

- [斐波那契系列问题](Part6_Recursion_DP/Code7_Fibonacci.py)
- [最小路径和](Part6_Recursion_DP/Code7_MinPathSum.py)
- 换钱问题
    - [换钱的最少货币数 1](Part6_Recursion_DP/Code7_MinCoinNum.py)
    - [换钱的最少货币数 2](Part6_Recursion_DP/Code7_MinCoinNum_2.py)
    - [换钱的方法数](Part6_Recursion_DP/Code7_CoinMethodNum.py)
- [完全背包问题](Part6_Recursion_DP/Code7_Knapsack.py)
- [邮局选址问题](Part6_Recursion_DP/Code8_MinDistance.py)
- [状态压缩 DP](Part6_Recursion_DP/Code13_BitmaskDP.py) `【本仓库新增】` TSP 旅行商 / N 皇后位运算 / 棋盘骨牌覆盖 / k 等和子集
- [矩阵链乘（区间 DP）](Part6_Recursion_DP/Code14_MatrixChain.py) `【本仓库新增】` 区间 DP 入门 / 加括号方案还原 / 贪心反例
- [石子合并（区间 DP）](Part6_Recursion_DP/Code15_StoneMerge.py) `【本仓库新增】` 环形破环成链 / 四边形不等式 O(n²) / 与矩阵链乘并排对照
- [数位 DP](Part6_Recursion_DP/Code16_DigitDP.py) `【本仓库新增】` 按位构造 + 上界 tight / 前导零陷阱 / 直接版与容斥版对拍
- [树形 DP](Part6_Recursion_DP/Code17_TreeDP.py) `【本仓库新增】` 最大权独立集 / 树形背包 / 树的直径 / 迭代后序防爆栈
