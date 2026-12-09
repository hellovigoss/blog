# Skill 的风头为什么被 MCP 抢走：复用太容易，壁垒只能退到服务端

> 发布于 2026-12-09

这段时间看 Skill 和 MCP，我一开始也以为，争论点只是谁负责流程、谁负责连接。后来把几个能力封装的场景对了一遍，真正扎人的地方其实是：一份能力做成 Skill 包，别人拿到目录就能拆读、复制，再换到兼容宿主里跑。如果里面压着专有规则和行业经验，被搬走的就不只是一份说明文档。

我现在更愿意把这件事理解成控制权放在哪一层。技术分层当然还成立：Skill 承载流程，MCP 负责连接。但落到生态里，复制成本、更新回流和谁还握着规则，往往比接口怎么调用更关键。

## 先把两种东西摊开看

| 维度 | Skill | MCP Server |
|-|-|-|
| 本质 | 可复用的流程知识、操作规范、模板、脚本和资源 | AI Client 连接外部工具、数据源和工作流的协议化服务端 |
| 交付物 | 元数据、SKILL 说明、参考资料、脚本、模板、资产文件 | Tools、Resources、Prompts；调用在 Server 侧执行 |
| 运行边界 | 随宿主 Agent 读取文件、加载上下文、执行附带脚本 | Client 发起调用，Server 持有实现、数据、凭证和执行环境 |
| 复用方式 | 安装到目录、复制包、接入插件或仓库，跨兼容宿主复用 | 连接到远程或本地 Server，按协议调用暴露出来的能力 |
| 控制权位置 | 流程、规则、模板、脚本大多以可读文件存在 | 核心实现、查询逻辑、数据访问和服务配置留在 Server 后面 |
| 适合承载 | 通用流程、团队规范、输出模板、操作手册、编排经验 | 外部系统接入、专有数据查询、内部 API、受控业务动作 |

官方分工很明确：MCP 提供连接，Skill 提供使用连接所需的程序性知识。没有 MCP，模型碰不到外部系统；没有 Skill，模型即使连上了，也可能不知道先查什么、结果怎么整理、哪些边界不能碰。

## Skill 好用，也确实太好抄

### 说明、脚本和模板都摆在文件里

Skill 目录通常包含触发条件、步骤、检查标准、注意事项、脚本、参考资料、模板或示例。渐进式披露只解决上下文占用：平时加载轻量元数据，命中后再读完整说明。它不会阻止拿到包的人把目录拆开看。

我比较在意的是判断口径、流程顺序、排版规范、避坑清单和示例模板，这些东西都处在容易被查看的一层。流程能复用当然是好事，但如果口径本身就是差异化来源，复制出去之后，原始维护者很难再保证大家按同一套规则走。

### 分发轻，复制后的回流也轻

Skill 不需要先搭远程进程。放入目录、打包插件或提交仓库，其他 Agent 环境就能加载。开放社区里，这种低摩擦让最佳实践传播得快，新人也不必每次重新听一遍流程。

问题出在复制之后。fork 版本可以继续演进，后续规则更新、口径修正和脚本迭代不一定回流原始版本。副本越分散，原始维护者对规则一致性的控制力越弱。这不是 Skill 的设计缺陷，更像文件包形态自带的代价。

### 可移植性会把流程经验一起带走

公开规范把 Skill 描述为可移植、按需加载的领域能力包。跨产品复用时，流程说明、脚本和资产跟着包一起迁移。开放协作因此更容易采用；依赖专有规则、组合方法和行业经验形成竞争力的团队，复用门槛降低的同时，保护门槛也在降低。

这里我会把两类东西分开。文档模板、评审清单、公开操作手册适合被复制传播；真正需要谨慎的，是构成差异化的内部口径、数据处理逻辑、评分规则、组合策略和敏感业务约束。

## MCP 把门关在服务端

### 实现不必进入模型上下文

MCP 的结构是 Client 连接 Server，Server 暴露工具、资源和提示。执行发生在 Server 侧；Client 收到接口定义和返回结果，而不是服务端源码、数据库查询或内部业务规则。

Skill 把经验交给宿主读取；MCP 把能力留在服务端调用。凭证、依赖、环境和实现逻辑不必整体进入模型上下文，外部使用者只能看到被允许暴露的工具表面。

### 权限和版本更新集中在服务侧

做成 Server 后，权限、认证、限流、审计、版本升级和执行环境可以集中维护。工具下线、参数收紧或策略变更，可以在服务端统一处理，不需要每个使用者重新下载或替换包。

产品化交付里，客户可以使用能力，但不能轻易复制实现；服务提供者继续保留规则迭代、权限边界和数据访问控制点。开放社区优先降低复用门槛，商业和内部产品还要回答另一个问题：能力被复用之后，规则和更新权归谁。

### 标准协议让受控接入仍然方便

MCP 不只负责隐藏实现。它提供标准发现、认证和语义接口，远程 Server 可以被兼容 Client 连接。能力方不需要为每个 Agent 宿主单独定制接入方式，也不必把内部文件包分发给所有使用者。

顺带说一句，协议标准化带来的接入便利，不只是工程上好看。它让“能力不公开源码”和“别人还能顺畅接上”可以同时成立。

## 生产系统连接需求推动协议化接入

Agent 进入业务流程后，需要读订单、查知识库、操作工单、调用内部 API、访问数据库和云服务。这些系统很多运行在云上，处在认证和私有网络后面。如果每个 Agent 与每个系统单独定制集成，认证处理、工具描述和边界 case 都会重复维护。

MCP 把这层连接标准化。官方生产实践将远程 Server 描述为面向 Web、移动端和云端 Agent 的分发形态；认证、交互能力和语义信息由协议和服务端承接。这种部署方式偏向服务端封装，而不是本地文件分发。

## 实际组合里，两边通常都在场

官方和社区实践都强调互补。完整 Agent 工作流通常同时包含 Skill 和 MCP：Skill 说明何时使用工具、按什么顺序编排、结果如何整理；MCP 负责接上工具和数据。

目前能看到几种组合模式：

- **插件打包**：Skill、MCP Server、Hook、子 Agent 一起分发，使用者拿到完整工作流。
- **Server 配套薄 Skill**：能力方发布一个 MCP Server，再附一份使用手册式 Skill，说明调用时机和编排方法。
- **MCP 按需交付 Skill**：部分框架支持从 MCP Server 获取 Skill 资源或压缩包，流程知识跟随服务端版本管理。

Skill 没有被放到对立面；区别只是核心能力放在哪一层。开放操作手册可以跟随 Skill 包，专有能力留在 Server 后面。

## 别把服务端当成保险箱

把能力做成 MCP Server，缩小了暴露面，但不代表实现无法被推断。

- 工具名称、参数 schema、描述、Resources、Prompts 和返回示例，仍然可能反推出内部流程和业务边界。
- Server 隐藏了源码，但暴露出来的工具设计本身就是信息；接口过多、命名过细，会把内部规则间接交代出去。
- 凭证管理、敏感数据读取、破坏性动作审批和审计，必须在权限层和校验层单独设计，不能依赖模型自觉。
- MCP 也不负责业务判断、输出标准和流程核验；这些仍然需要 Skill、模板、规则引擎或独立校验层承接。

私有 Skill 也有保护手段：受控仓库、下载权限限制、版本评审和访问审计都可以管理内部流程知识。文件分发不等于必须公开。选型时先判断能力价值来自可公开的经验，还是来自持续运行的数据、规则和服务。

## 我自己怎么选交付形态

| 场景 | 适合形态 | 复用与控制权逻辑 |
|-|-|-|
| 公开流程、通用模板、行业最佳实践 | Skill | 鼓励复制和传播，优先降低采用门槛 |
| 团队内部受控规范、脚本、检查清单 | 私有 Skill，配合仓库权限和版本评审 | 内部复用，规则变更可追溯、可审计 |
| 基于专有数据、评分规则、组合逻辑或内部 API 的差异化能力 | MCP Server | 核心实现留服务端，只暴露有限工具和结果 |
| 对外产品化交付的 Agent 能力 | MCP Server + 配套薄 Skill / Playbook | 客户能顺畅使用，流程说明开放，能力实现受控 |
| 高风险动作、敏感数据核验、合规审批 | 独立权限、校验和审批层 | 不只靠 Skill 提示自觉，也不只依赖 MCP 接口定义 |

碰到对外交付的 Agent 能力，我一般先问：这份能力里，真正难复制的是文档和流程，还是数据、规则和持续运行的服务。前者放进 Skill 没问题；后者更适合留在 Server 后面，只把工具接口和返回结果交出去。

## 壁垒通常留在服务端和持续运行的数据里

“Skill 没落”更准确的说法是：可打包成文本和脚本的经验，不再适合单独作为壁垒。难复制的部分通常是专有数据、内部系统、业务规则和持续运行的服务。

MCP 被采用，不只因为协议语法新，也因为它适配 Agent 能力的产品化交付：标准连接、服务端控制、跨 Client 复用、可部署和可运维。开放操作手册交给 Skill，受控能力交给 MCP；前者说明使用方法，后者把模型接到可维护、可授权、可审计的真实系统。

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
