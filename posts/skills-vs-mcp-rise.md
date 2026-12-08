# Skill 的风头为什么被 MCP 抢走：复用太容易，壁垒只能退到服务端

> 发布于 2026-12-09

<callout emoji="📌">
先把结论说在前面：这不是官方意义上的“Skill 被淘汰”。Skill 是可读、可复制的能力包；MCP 是 Client 与 Server 之间的连接协议。真正变化在生态激励：当能力本身有壁垒、不想被整体搬走时，核心逻辑更适合留在服务端，只通过 MCP 暴露有限接口。所谓 Skill 没落，讨论的是交付形态和控制权重心转移，不是流程知识失去价值。
</callout>

上一版我主要按技术分层讲：Skill 管流程，MCP 管连接。这个区分没错，但解释不了一个更现实的问题：为什么做能力封装的人越来越愿意把东西做成 MCP Server，而不是一个可下载、可复制的 Skill 包？

答案不在模型会不会调用工具，而在复用门槛和控制权落在哪一层。

## 先回到两种形态本身

| 维度 | Skill | MCP Server |
|-|-|-|
| 本质 | 可复用的流程知识、操作规范、模板、脚本和资源 | AI Client 连接外部工具、数据源和工作流的协议化服务端 |
| 交付物 | 元数据、SKILL 说明、参考资料、脚本、模板、资产文件 | Tools、Resources、Prompts；调用在 Server 侧执行 |
| 运行边界 | 随宿主 Agent 读取文件、加载上下文、执行附带脚本 | Client 发起调用，Server 持有实现、数据、凭证和执行环境 |
| 复用方式 | 安装到目录、复制包、接入插件或仓库，跨兼容宿主复用 | 连接到远程或本地 Server，按协议调用暴露出来的能力 |
| 控制权位置 | 流程、规则、模板、脚本大多以可读文件存在 | 核心实现、查询逻辑、数据访问和服务配置留在 Server 后面 |
| 适合承载 | 通用流程、团队规范、输出模板、操作手册、编排经验 | 外部系统接入、专有数据查询、内部 API、受控业务动作 |

官方分工一直很明确：MCP 提供连接，Skill 提供使用连接所需的程序性知识。没有 MCP，模型碰不到外部系统；没有 Skill，模型即使连上了，也可能不知道先查什么、结果怎么整理、哪些边界不能碰。

## Skill 为什么天然容易被复用

### 1. 文件形态本身就是可读的

Skill 通常是一个目录：入口说明写触发条件、步骤、检查标准和注意事项，再附带脚本、参考资料、模板或示例。渐进式披露解决的是上下文占用问题——平时只加载轻量元数据，命中后再读完整说明；它并不阻止拿到包的人拆开阅读。

也就是说，Skill 里的判断口径、流程顺序、排版规范、避坑清单和示例模板，天然处在“容易被看见”的一层。

### 2. 分发门槛低，复制成本也低

一个 Skill 不需要先搭建常驻服务，也不用维护远程进程。放进目录、打包成插件、提交到仓库，就可以被其他 Agent 环境加载。社区分享时，这种低摩擦是优点：最佳实践能快速传播，新人不用每次重新口述流程。

但同一件事换一个视角，就是能力所有者的顾虑：包被复制之后，fork 版本可以继续演进；后续规则更新、口径修正和脚本迭代不一定能回流到原始版本。复制出去的副本越分散，原始维护者对规则一致性的控制力就越弱。

### 3. 可移植性强，也意味着经验容易被搬走

公开规范把 Skill 描述为可移植、按需加载的领域能力包；跨产品复用时，流程说明、脚本和资产跟着包一起走。对于开放协作，这降低了采用门槛；对于靠专有规则、组合方法和行业经验形成竞争力的团队，低复用门槛同时等于低保护门槛。

这里要分开看：通用流程被广泛复制并不是坏事，文档模板、评审清单、公开操作手册本来就适合这样传播。真正需要谨慎的，是那些构成差异化的内部口径、数据处理逻辑、评分规则、组合策略和敏感业务约束。

## 有壁垒的能力，为什么想退到服务端

### 1. 核心实现不需要进入模型上下文

MCP 的基本结构是 Client 连接 Server，Server 暴露工具、资源和提示。执行发生在 Server 侧，Client 拿到的是接口定义和返回结果，而不是服务端源码、数据库查询或内部业务规则。

这和 Skill 的文件包形成了明显差别：Skill 把经验交给宿主读取；MCP 把能力留在服务端调用。凭证、依赖、环境和实现逻辑不必整体进入模型上下文，外部使用者只能看到被允许暴露的工具表面。

### 2. 控制权可以集中在服务侧

做成 Server 之后，权限、认证、限流、审计、版本升级和执行环境都可以集中维护。能力更新不需要每个用户重新下载或替换包；某个工具下线、参数收紧、策略变更，都可以在服务端统一处理。

这正是产品化生态关心的点：客户可以使用能力，但不能轻易复制实现；服务提供者继续保留规则迭代、权限边界和数据访问的控制点。开放社区追求“尽量容易复用”，商业和内部产品生态还会追问“复用之后，谁还掌握规则和更新权”。

### 3. 协议标准化让受控复用仍然方便

MCP 并不是只把能力藏起来。它同时提供标准发现、认证和语义接口，一个远程 Server 可以被兼容 Client 连接。能力方不需要为每个 Agent 宿主单独定制一套接入方式，也不需要把内部文件包分发给所有使用者。

换句话说，MCP 把“容易接入”和“不必交出内部实现”放到了同一层：连接是开放的协议，执行和实现是受控的服务端。

## 生产 Agent 需求又把连接层推到台前

Agent 真正进入业务流程后，要读订单、查知识库、操作工单、调用内部 API、访问数据库和云服务。这些系统很多运行在云上、处在认证和私有网络后面；如果每个 Agent 与每个系统都做一套定制集成，就会陷入认证处理、工具描述和边界case各自重复维护的 M×N 问题。

MCP 的价值就是把这层连接标准化。官方生产实践里，远程 Server 被描述为面向 Web、移动端和云端 Agent 的分发形态；认证、交互能力和丰富语义由协议和服务端承接。这类部署方式天然偏向服务端封装，而不是本地文件分发。

## 生态里更常见的组合，不是二选一

官方和社区实践都在强调互补：最完整的 Agent 工作流通常同时有 Skill 和 MCP。Skill 负责告诉模型何时使用这些工具、按什么顺序编排、结果如何整理；MCP 负责把工具和数据接上。

现在已经能看到几种组合模式：

- **插件打包**：Skill、MCP Server、Hook、子 Agent 一起分发，使用者拿到完整工作流。
- **Server 配套薄 Skill**：能力方发布一个 MCP Server，再附一份使用手册式 Skill，说明调用时机和编排方法。
- **MCP 按需交付 Skill**：部分框架支持从 MCP Server 获取 Skill 资源或压缩包，流程知识跟随服务端版本管理。

这说明生态并没有把 Skill 当成对立面；变化的只是核心能力放哪一层。开放操作手册可以跟着包走，专有能力留在 Server 后面。

## 服务端封装不等于天然护城河

需要泼一点冷水：把能力做成 MCP Server，只是缩小了暴露面，不代表实现无法被推断。

- 工具名称、参数 schema、描述、Resources、Prompts 和返回示例，仍然可能反推出内部流程和业务边界。
- Server 隐藏了源码，但暴露出来的工具设计本身就是信息；接口过多、命名过细，会把内部规则间接交代出去。
- 凭证管理、敏感数据读取、破坏性动作审批和审计，必须在权限层和校验层单独设计，不能依赖模型自觉。
- MCP 也不负责业务判断、输出标准和流程核验；这些仍然需要 Skill、模板、规则引擎或独立校验层承接。

反过来看，私有 Skill 也不是没有保护手段。放进受控仓库、限制下载权限、做版本评审和访问审计，内部流程知识同样可以被管理。文件分发不等于必须公开，真正要判断的是：这份能力的价值，主要在可公开的经验，还是在持续运行的数据、规则和服务。

## 按生态意图选型

| 场景 | 适合形态 | 复用与控制权逻辑 |
|-|-|-|
| 公开流程、通用模板、行业最佳实践 | Skill | 鼓励复制和传播，优先降低采用门槛 |
| 团队内部受控规范、脚本、检查清单 | 私有 Skill，配合仓库权限和版本评审 | 内部复用，规则变更可追溯、可审计 |
| 基于专有数据、评分规则、组合逻辑或内部 API 的差异化能力 | MCP Server | 核心实现留服务端，只暴露有限工具和结果 |
| 对外产品化交付的 Agent 能力 | MCP Server + 配套薄 Skill / Playbook | 客户能顺畅使用，流程说明开放，能力实现受控 |
| 高风险动作、敏感数据核验、合规审批 | 独立权限、校验和审批层 | 不只靠 Skill 提示自觉，也不只依赖 MCP 接口定义 |

## 收尾

“Skill 没落”更准确的说法是：可被打包成文本和脚本的经验，不再被当成独立壁垒。真正难复制的东西，往往是专有数据、内部系统、业务规则和持续运行的服务。

MCP 兴起也不只是因为协议语法先进，而是它刚好契合 Agent 能力的产品化交付：标准连接、服务端控制、跨 Client 复用、可部署和可运维。可靠组合仍然是两层——开放操作手册走 Skill，受控能力走 MCP；前者告诉模型怎么用，后者把模型接到一个能持续维护、授权和审计的真实系统上。

## 参考

1. Skills explained: How Skills compares to prompts, Projects, MCP, and subagents，Claude by Anthropic，https://claude.com/blog/skills-explained?lang=en-GB
2. Building agents that reach production systems with MCP，Claude by Anthropic，https://claude.com/ja/resources/articles/building-agents-that-reach-production-systems-with-mcp?app=true
3. Model Context Protocol，Anthropic，https://www.anthropic.com/research/model-context-protocol
4. MCP Documentation，Anthropic Docs，https://docs.anthropic.com/en/docs/agents-and-tools/mcp
5. Extending Claude's capabilities with skills and MCP servers，Claude Blog，https://claude.com/blog/extending-claude-capabilities-with-skills-mcp-servers
6. Build AI agents with agent skills, MCP servers, and external tools，IBM Developer，https://developer.ibm.com/articles/agent-skills-mcp-servers/
7. With Agent Skills, Do We Still Need MCP?，Dr. Melanie Li，https://melanieli.com.au/with-agent-skills-do-we-still-need-mcp/
8. Claude Code Skills vs MCP Servers: When to Use Each，Skills Playground，https://skillsplayground.com/guides/claude-code-skills-vs-mcp/
9. Agent Skills，Microsoft Learn，https://learn.microsoft.com/en-in/agent-framework/agents/skills
10. The 2026-07-28 MCP Specification Release Candidate，Model Context Protocol Blog，https://blog.modelcontextprotocol.io/posts/2026-07-28-release-candidate/
11. Skill、MCP 与 AGENTS.md：划清 AI Agent 能力扩展的三层边界，腾讯云开发者社区，https://cloud.tencent.com.cn/developer/article/2802498
