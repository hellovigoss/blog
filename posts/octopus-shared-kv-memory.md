# 不让框架拆上下文：Octopus 用共享 KV 记忆让模型自己分叉、回退、查阅

<callout emoji="📄">
**论文**：Octopus: One Brain, Many Branches — Learning Multi-Agent Collaboration through Shared KV Memory（arXiv:2611.06956v3，2026-12-01 修订）
**链接**：摘要页 [https://arxiv.org/abs/2611.06956v3](https://arxiv.org/abs/2611.06956v3) ｜ HTML 全文 [https://arxiv.org/html/2611.06956v3](https://arxiv.org/html/2611.06956v3) ｜ 代码仓库 [https://github.com/shatianming5/octopus](https://github.com/shatianming5/octopus)
本文基于上述 v3 版本解读。
</callout>

Octopus 要解决的问题很直接：长任务里，交接什么、忘掉什么、查阅谁，现在都由外部框架规则决定，模型自己不参与取舍。论文让同一个模型在共享 KV 记忆上跑一棵分支树，用 fork、rewind、read 三个操作自己做记忆决策，再由 DAG-GRPO 只从最终答案奖励训练这套协作行为。

## 论文解决的核心问题

<grid>
<column width-ratio="0.333333">
<callout emoji="💡">
**现状**  
多 Agent 框架用规则压缩上下文，用层级规定每个 Agent 只能看到上交的文本结果；模型不参与上下文取舍。
</callout>
</column>
<column width-ratio="0.333333">
<callout emoji="💡">
**分歧点**  
上下文与记忆的编排权，留在外部框架规则里，还是交给模型在共享记忆上自管。
</callout>
</column>
<column width-ratio="0.333333">
<callout emoji="🎯">
**论文主张**  
三个记忆决策都由模型在运行时选择；分支之间共享 KV 而非文本；查阅行为随策略一起训练。
</callout>
</column>
</grid>

## 亮点一：文本交接为什么会失真

### 问题

hybrid（循环层 + 注意力层）模型有两层记忆：循环层持有固定大小状态，持续塑造后续输出；注意力层持有 KV cache，只在查询命中时读取。常规做法把对方步骤贴成文本放进读者 prompt，文本同时穿过两层——循环层被外来内容覆盖，读者任务被带偏。

### 实测（Qwen3.5-4B，366 次真实交接读取）

| 交接方式 | 信息保留 | 偏离读者任务 | 额外 KV 内存 |
|-|-|-|-|
| 不读取 | 0.0% | 0.5% | 0 |
| 粘贴为文本 | 100% | 57.9% | +100% |
| KV 拼入所有层 | 98.1% | 55.2% | +100% |
| KV 复制并旋转位置 | 91.7% | 7.1% | +100% |
| 只挂注意力层、位置不变 | 86.1% | 2.5% | 0 |
| 只挂注意力层、读者位置后移（Octopus） | 92.2% | 2.7% | 0 |

### 解法

read 把对方分支页面只挂载进读者注意力层，循环层跳过这些页面、继续携带读者自己的任务状态；检索到的信息仍可通过残差流到达后续循环层。一次读取中位长度 18.3K token，44% 的被读分支靠窗口根本装不下所读内容，而 read 不占读者窗口、不写新页面。

![read 的分层挂载：对方页面只进注意力层，循环层保留读者任务](../assets/img/memory.png)

## 亮点二：三个操作构成共享页面池上的分支树

任务从一个根线程起步，任何线程都可以 fork 出并行子分支，子分支继续分叉，团队形态运行中决定、不预先写死；子分支带答案和证据结束后，父分支等待全部上报再恢复。运行时把每轮已完成对话存为 GPU 上引用计数的不可变 KV 页面游标（扩展 RadixAttention），三个操作都不写新页面。

![Octopus 分支树运行时：fork 分叉、rewind 回退、read 跨分支查阅，最后由父分支汇总上报](../assets/img/tree.png)

| 决策 | 操作 / 工具调用 | 记忆行为 | 成本 |
|-|-|-|-|
| 交接 | fork(tasks) | 子分支引用共享父分支 KV 页面，只复制循环状态 | 与父分支长度无关 |
| 遗忘 | rewind(to_step, note) | 丢弃后续页面，恢复历史循环状态，保留简短失败笔记 | 无额外成本，释放上下文空间 |
| 查阅 | read_thread(thread, from_step, to_step) | 对方页面挂载进读者注意力层，循环层跳过 | 不占读者窗口 |
| 结束 | done(answer, evidence) | 上报答案与证据，父分支汇总 | — |

<grid>
<column width-ratio="0.333333">
<callout emoji="🌱">
**fork · 交接**  
子分支从父分支状态起步，继承分叉时已知的一切；每个分支有独立 token 预算，继承内容不计入子分支预算。
</callout>
</column>
<column width-ratio="0.333333">
<callout emoji="💡">
**rewind · 遗忘**  
线程自己回到更早一步，丢弃之后页面、恢复历史循环状态，只留失败笔记。仅删 token 不够——循环状态已吸收失败内容，所以同时恢复历史状态。
</callout>
</column>
<column width-ratio="0.333333">
<callout emoji="👀">
**read · 查阅**  
对方跑得更远时，键值落在读者查询的未来位置；Octopus 移动读者自身位置，read 之后下一个 token 从已挂载内容之后的第一个位置开始。
</callout>
</column>
</grid>

## 亮点三：DAG-GRPO 把整棵树当作训练样本

### 为什么标准 GRPO 不适用

标准 GRPO 假设一个 episode 是单条序列，三个操作分别破坏这个假设：

- **fork**：产生共享前缀，按根到叶拆序列会让前缀被每个叶子重复计算、重复计数。
- **rewind**：删掉上下文中一段，但这段里的动作确实发生过，仍应获得信用分配。
- **read**：在分支之间加入一条边，单条序列里不存在这条跨分支连接。

### 训练做法

- 每题采样 G 棵树，二元结果奖励 R = 2y − 1，Leave-One-Out 求树级优势；树上每个生成 token 共享同一优势。
- fork 处把 episode 切成 token run，共享前缀只计算一次，打包进单次前向与反向传播。
- read 挂载段对读者动作零掩码，但保留在计算通路中，梯度可以穿过读取边流动。
- 论文称这套做法每步可多训练 8.1 倍生成 token；奖励信号不为三个操作分别设项，模型从最终答案对错中自己学会何时调用。

![DAG-GRPO 流程：采样分支树、二元奖励、树级优势、共享前缀与读取边的梯度处理](../assets/img/dag.png)

## 亮点四：基准上各操作贡献多少

### 设置

训练集 OpenResearcher；测试集 BrowseComp-Plus，830 道深度调研题，固定语料、BM25 检索。策略模型 Qwen3.5-4B + LoRA（rank 64），DAG-GRPO 单遍训练，唯一奖励是最终答案是否正确；每线程最多新增 32K token，任务最多 10 个分支。

### 4B 消融

完整策略准确率 48.3%，达到 OpenAI o3 水平，超过同训练方式、窗口四倍长的单 Agent。

![4B 策略消融柱状图：完整策略 48.3%，去 fork 掉到 30.2%，去 rewind 42.3%，去 read 46.3%](../assets/img/ablation.png)

<grid>
<column width-ratio="0.333333">
<callout emoji="🌱">
**fork · 贡献最大**  
去掉后 30.2%（−18.09）；分支上限从 10 压到 2，降到 37.7%。
</callout>
</column>
<column width-ratio="0.333333">
<callout emoji="💡">
**rewind · 九成 episode 使用**  
九成测试 episode 中被使用，去掉掉 5.93 分。
</callout>
</column>
<column width-ratio="0.333333">
<callout emoji="👀">
**read · 基准贡献最小**  
去掉掉 2.05 分，区间覆盖零点。
</callout>
</column>
</grid>

### 27B 零训练结果

大模型可仅凭一段操作描述 prompt 接入同一运行时。Qwen3.6-27B（48 循环层 + 16 注意力层，关闭 thinking）零训练拿到 64.9%：

| 方案 | 准确率 | 相对 Octopus |
|-|-|-|
| Octopus | 64.9% | — |
| 单线程 32K 窗口 | 36.8% | −28.19 |
| 单线程长窗口 | 56.1% | −8.80 |
| 七次 32K 独立运行选优 | 52.7% | −12.29 |

### 成本边界

- 低分支上限区间，重复运行占优；8、10 分支上限时差距落在误差内。
- 重复运行方案各点多消耗 10%–45% 算力。
- 分支树比单线程做更多 test-time 计算，论文奖励函数不含成本项——这笔账需要自己补算。

## 论文的边界与选型判断

### 自陈局限

<callout emoji="💡">
- 评测只覆盖深度调研一类任务和一族 hybrid 模型；attention-only read 的设计前提是模型带有循环层。
- BrowseComp-Plus 上去掉 read，精度变化在噪声范围内；查阅价值预计在分支强依赖彼此工作的场景（如多人编辑同一代码库）更明显，属后续验证方向。
- 分支树增加 test-time 计算，奖励未建模成本。
</callout>

### 架构适配

- 纯 attention 模型无循环层可保留读者任务，挂载走中层稀疏子集：Qwen3-4B-Base 36 层中挂 9 层，与全上下文回放 argmax 一致率 96.9%。
- Mamba-2 hybrid（Granite-4.0-H）transitive mount token 一致率 98.5%。

### 什么时候值得用

| 场景信号 | 对应操作 | 选型提示 |
|-|-|-|
| 任务天然拆成多条线索、多数分支会失败、需要并行探索 | fork | 落地前先评估并行线程加文本交接的基线成本 |
| 失败尝试频繁挤占上下文、且需要精确回到历史状态 | rewind | 规则式摘要压缩无法恢复循环状态 |
| 分支需要互相参考中间过程而不是只收最终结果 | read | 当前调研基准上查阅贡献有限，代码库协作类任务需自测 |
| 模型规模选择 | 训练策略 vs prompt 接入 | 小模型需要训练策略才会使用操作；大模型可 prompt 驱动零训练接入；是否引入 KV 页面池运行时，对照现有 harness 复杂度和推理预算，不能只看基准精度 |

## 收尾与开放问题

<callout emoji="💡">
核心分歧不是精度单一维度，而是记忆路线：外部可验证、框架编排，还是模型在共享记忆上自管分支。文本共享在 hybrid 模型上会污染循环层状态，KV 分层挂载是论文给出的具体解法，但收益以基准实测为准；操作可用性取决于模型规模、任务结构和计算预算，基准数字不能直接当作生产预期。
</callout>

后续值得继续跟的问题：

- 分支强依赖的软件工程任务中，read 的收益能否在基准上稳定测出。
- 奖励加入成本约束后，分支数量与探索深度如何平衡。
- 外部证据存储与内部 KV 分支树如何分层组合：留痕证据放外部，并行探索走分支记忆。

## 参考

1. Octopus: One Brain, Many Branches — Learning Multi-Agent Collaboration through Shared KV Memory，arXiv:2611.06956v3，https://arxiv.org/abs/2611.06956v3 ；HTML 全文 [https://arxiv.org/html/2611.06956v3](https://arxiv.org/html/2611.06956v3)
2. 代码与运行时仓库，https://github.com/shatianming5/octopus
3. 基准：BrowseComp-Plus（830 题，BM25 检索）；训练集 OpenResearcher（论文 Section 4.1）。