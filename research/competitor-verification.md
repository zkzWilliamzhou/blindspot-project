# RealDiff 竞争核查：差异不是“自动探针”，而是可提交的旧版预言与输入生成闭环

## 摘要

差异化结论：**中等强度，但不是原始 memo 所声称的“最接近的 RealDiff 做不了”，而是“RealDiff 已经做了相邻但不同的核心动作”**。一手证据明确显示，RealDiff 构建两个 Git 版本、对既有测试做插桩运行、比较实参和返回值，并输出 `findings.json`；它不自动生成新的函数输入，不根据签名/类型推导输入空间，也不承诺产出可提交的失败测试或规格文件 [1][2]。其 trace 契约 `realdiff.trace/1` 是带版本号的 NDJSON 机器可读格式，但这是**运行时观测格式**，不是“旧版行为可重放预言” [3]。因此，RealDiff 与 `blindspot` 的邻接度被原始 memo 低估了，但也存在真正的空缺：生成输入、跨语言/无运行时构造可移植的 before-oracle、把行为 delta 写成可执行并提交测试。

竞争强度：**高，而非致命**。EvoSuite 证明自动生成带断言测试并不新鲜 [4]；Schemathesis 证明从 OpenAPI/GraphQL/gRPC 接口规约自动生成属性测试并给最小复现器并不新鲜 [5]；MaruCheck 证明把独立、人拥有且版本化的 Quality Contract 与 QA Memory 用于 AI 代码语义漂移审查也不新鲜 [6]。截至本次公开检索，**没有找到已核验一手资料证明任何现存工具完成了“给定签名/接口 + 新旧修订对，自动生成输入、锁定旧行为、输出可提交的失败测试文件”的端到端闭环**。这足以支撑一个可验证的新颖性主张，但不足以支撑“首个 portable differential oracle generator”。

建议把产品收缩为：`blindspot` 是一个**commit-ready regression-oracle compiler**：输入是新版/旧版修订和函数边界，自动推导生成空间、用旧版执行得到可追溯的版本化预言，生成可在不访问旧版后仍能失败的最小回归测试。它不是另一个 trace diff 工具、属性测试库或 AI 评论器。若它不能跨 Python 类型边界自动生成有效输入，或生成的测试不是“旧版通过、新版失败、原因字段能回溯到值/副作用”，则其差异化失败，应退回为手工快照工具的薄包装。

## 1. RealDiff 的明确能力：运行时行为 diff，不是输入生成器

**RealDiff 对现有测试做双侧观测，不能因此被描述成“只重放”。** 项目自身说明，其流程是解析 base/PR 引用、创建隔离 worktree、构建并插桩两个版本、分别运行目标测试，然后比较调用与值变化 [1]。这比单纯重放现成录制的请求更强：它把测试执行传播到未修改调用树，并把未断言变化归因到“行为前沿”。作者在公开讨论中更直接说明：它不突变代码；而是在两侧运行同一测试套件，并 diff 实参和返回值 [2]。因此原始 memo 中的“重放现有测试”应改为更准确的表述：**它用现有测试作为刺激来源，并在双侧运行时采集、比较和归因行为**。

这一区分很重要，因为它决定 RealDiff 究竟占用了多少后续设想空间。它并非无输入工具；它把“输入来自何处”这一难题外包给现有套件。相应地，它的发现空间被已有测试的执行覆盖所限定：未执行路径就是未观测行为。官方资料明确承认，只有现有测试执行的方法才有证据；未执行文件报告零 traced members，不能解释为“未变化” [7]。所以排序稳定性、异常处理、默认参数、跨进程排序、缓存或数据库副作用这类被现有测试覆盖不足的行为，可能完全不在其可见范围内。

**`findings.json` 是版本化机器可读制品，但不是“行为 delta artifact”的完备定义。** 官方资料把 `findings.json` 称为稳定集成面；示例记录包含状态、verdict、前沿节点、base/PR 返回值、collapse 的祖先数和 assertion reaction [1]。trace 契约版本为 `realdiff.trace/1`，以 LF 结尾的 NDJSON 编码，规定 run record、language、method identity、args/return digest 和 rendered value；非本版字段可被忽略，损坏/截断的非空行会使运行无效 [3]。这些设计支持跨版本读取、trace 与 manifest 匹配，并有确定性基础样本和非判定退出码 [7]。

但是，版本化 trace 不等于“portable versioned machine-readable behavior-delta artifact”。一项前后件差异至少需要：前后 schema 版本、语义稳定的 callable ID、输入来源/生成策略、可验证的旧值、允许误差/等价关系、值类型与序列化格式、可重放调用命令、独立/锁定断言、过期与批准策略。RealDiff 的 trace 规范提供了可携带所需的底层原语，但公开可见资料不足以证明其 `findings.json` 对外承诺上述全部语义字段。故应把“RealDiff 是否输出便携行为 delta”标为**未完全验证**：已验证为版本化、机器可读、带 trace 契约；未验证为存在稳定跨工具消费 schema、跨语言可重放预言和可提交断言。

**RealDiff 不生成“用户可提交、锁定旧行为”的测试文件。** 公开材料描述它输出 `findings.json`、PR 评论、trace retention 配置和 GitHub Actions 集成；没有任何已检索到的官方字段或文档显示它会写一个可单独运行的测试源文件，用旧版返回值/副作用构造断言，并在新版本上失败 [1][7]。`findings.json` 是分析结论，不是可执行回归套件；PR 评论是解释，不是 CI 可复跑的预言。手工快照工具如 `pytest-regressions` 反而会生成 YAML baseline 并要求提交，但其输入仍需现有测试提供，更新也依赖 `--force-regen` [8]。这两类产物不能混称。

## 2. RealDiff 的范围、成熟度与真正的相邻风险

**六语言能力是真实优势，但 v0.4.0 与 explicit “early preview” 不允许把它包装成成熟产品。** 已发布 v0.4.0 将 Python 3.12+ 作为第六种被插桩语言，使用 PEP 669 `sys.monitoring`，并声称 GitHub 发布于 2026-08-27、距发布时 main 分支已有 19 个提交 [9]。官方支持的六语言分别是 .NET、Java、Node、Go、Rust、Python；但每种 tracer 的边界不同，例如 Python 只支持 3.12+，Node worker threads、.NET type initializers 和若干 callable shape 被记录为 skip/unsupported [3][7]。这意味着产品页面可以诚实说“六语言运行时行为 diff”，不能说“完整覆盖六语言所有行为”。

**“maintained”与“production-grade”必须分开。** 有版本号、发布说明、Docker image、GitHub Action、可执行 proof、CI workflow 和明确 exit code，说明它正在被积极开发，而不是一次性的、无法运行的 demo [1][7][9]。但同时官方 man-page 资料明确写着 `Status is early preview (v0.4.0)` [7]。本报告没有访问完整的 commit history、issue 分类、SLA、企业用户或长期稳定性证据，因此无法判断其生产采用率。合理标签是：**actively maintained early-access research-grade product**，而不是“研究原型/废弃项目”，也不是“企业级成熟产品”。

**它的观测入口正是 `blindspot` 必须取代或超越的环节。** RealDiff 的边界有两重：第一，它从已有测试获取刺激，无法填补未覆盖的输入空间；第二，它观察旧版与新版双侧运行，需要两侧都能构建、插桩和执行。后者在 CI 里可能昂贵且脆弱，尤其当旧版依赖、数据库、时钟、网络或随机性无法重现时。它也明确说明目标测试以 CI agent 权限运行，且不是沙箱 [7]。因此 `blindspot` 的合法创新不在“再次 diff 两条调用轨迹”，而在把输入生成、旧版预言抽取和**脱离旧版后仍能复现的旧行为预言**分开。

**对 RealDiff 最接近的准确描述是“双侧运行时行为 diff + PR 集成”，不是“生成器”。** 它 auto-generate **nothing about inputs**；它 auto-detect behavior changes and produces a **machine-readable report**. 任何宣传文案若写“RealDiff cannot generate differential probes”必须附上证据限定；更准确的写法是“RealDiff obtains probes from existing tests and does not claim to generate previously uncovered inputs or committed regression tests.”

## 3. 候选工具逐项拆解：每个都只占领一段，没有发现完整闭环

**属性测试库自动生成输入，却把“旧行为是什么”留给人。** Hypothesis、QuickCheck 和 fast-check 从用户声明的 arbitrary/property 生成输入，不是从类型签名自动推出完整等价关系。fast-check 官方定义就是：属性测试关注要评估的行为，而不是评估所需的具体值；它采样大量输入、使用种子复现，并提供缩小的反例 [10]。这与 `blindspot` 的输入生成目标相邻，但没有 before/after revision pair、没有旧版执行产生的 oracle、没有“生成失败测试”步骤。Hypothesis 同样不读取源码 diff，也不承诺锁定旧实现行为。它们可被 `blindspot` 用作生成引擎，却不是竞品。

**Schemathesis 从接口规约生成属性测试，但规约不是旧实现。** 官方说明 Schemathesis 从 OpenAPI、GraphQL schema 或 gRPC service descriptor 自动生成属性测试，链式调用操作，并为每次 finding 提供最小 curl 或 grpcurl 复现器 [5]。它确实接近“从声明接口自动生成 API 探针”的一半：接口来自 spec，输入来自 spec-driven generation，还输出可复现请求。但它不是从新旧代码 diff 推导旧版行为，不自动写测试文件，也不对“旧实现与新实现语义不同”给出版本化预言。OpenAPI diff 工具只比较两个 spec，无法观察运行实现；规格兼容性更不是行为兼容性。因此 Schemathesis 是最值得集成、也最值得警惕的近端竞品。

**快照/审批测试生成 baseline 文件，但基线当前行为，不解释旧版承诺。** `pytest-regressions` 的 `data_regression.check` 首次创建 YAML baseline，随后比对；文档明确要求把 baseline 提交，并允许通过 `--force-regen` 接受新行为 [8]。ApprovalTests/Jest snapshot 的基本模式相同。其生成产物确实“用户可提交”，但它是当前版本的记录，不是 base/head delta；更新权限如果交给同一 AI agent，就会重现 MaruCheck 所针对的“实现和测试一起改绿”的风险 [6]。`blindspot` 必须引入第三方保存、变更审批、自动过期和独立复现，不能把“写 YAML”误作预言生成。

**`diff-cover` 是覆盖传感器，不是行为 oracle。** 它回答“改动的源码行是否被现有套件执行”，不回答返回值、异常、排序、副作用或契约是否变化。因此它与 `blindspot` 只共享 diff 范围管理。mutation testing 则把缺陷注入**当前**实现，以检验现有测试能否杀死突变体；它并不生成 before/after 的行为预言，也不从签名产生回归测试 [11]。它能作为 `blindspot` 生成测试质量的验证器，但不是替代者。

**MaruCheck 是“AI 同时改实现和测试”这一威胁模型的直接反例，也是行为漂移类别的重要竞品。** 其官方定位是检查 AI 生成代码是否仍满足已批准的产品行为：把 Quality Contract 作为人拥有、版本化的独立记录，并针对 Git diff 检查；输出 `.maru/` 证据、requirement ID、证据和复现命令 [6]。它还具有基于先前确认回归的 QA Memory、对测试做 mutation check，以及 MCP 集成。它的弱点恰好也是其产品定位：它验证 diff 对 contract 的符合性，不自动从旧实现抽取 contract，也没有证据表明它会为 base/head 修订对生成新输入或提交失败测试。它最该进入 head-to-head，而不是被忽视。

**2025–2026 AI review/behavior-drift 产品的公开证据主要是审阅与规则，不是可证明的旧行为生成。** Qodo v2 官方描述多 agent review、rule system、仓库上下文和组织标准，却没有公开宣称自动从 base/head 生成失败测试 [12]。Greptile、CodeAnt、Semgrep 类产品可检索到的是 AI 评审、评论、规则或代码搜索能力；本次公开检索未找到可核验的一手文档证明它们输出 before/after 的可提交 regression test artifact。报告因此必须把这些列为 **UNVERIFIED competitive claims**；不能因搜索未找到就断言它们不存在。Semgrep 更适合做 diff-aware static guardrail，`blindspot` 不与其直接竞争。

| 工具类别 | 自动输入/探针 | 前后版本 diff | 旧版值/副作用预言 | 机器可读产物 | 可提交失败测试 | 本任务结论 |
|---|---:|---:|---:|---:|---:|---|
| RealDiff | 否 | 是（双侧运行） | 是（观测，非锁定） | 是（`findings.json`/trace） | 未验证/未见 | 最强直接竞品 |
| EvoSuite | 是（覆盖驱动） | 未验证为双侧 | 当前行为摘要 | 是（JUnit） | 是（生成断言） | 最强测试生成反例 |
| Hypothesis/QuickCheck/fast-check | 是（按 arbitrary/property） | 否 | 否 | 测试框架输出 | 是（用户写 property） | 仅输入生成 |
| Schemathesis | 是（从 spec） | 否 | 否 | curl/grpcurl + 报告 | 未验证为自动写测试 | API 近端竞品 |
| `pytest-regressions`/snapshot | 当前输出 | 否 | 当前基线 | 是（YAML/快照） | 是，但可被更新 | 弱预言、易再基线 |
| `diff-cover` | 否 | 行级范围 | 否 | 是 | 否 | 仅覆盖传感 |
| mutation testing | 突变实现 | 否 | 否 | 突变/分数报告 | 否 | 质量校验，不是生成器 |
| MaruCheck | 不自动 | 通过 contract | 独立 contract | 是（`.maru/`） | 部分/未验证 | 漂移审查强竞品 |
| Qodo/Greptile/CodeAnt/Semgrep | 未验证 | AI review 语义 | 未验证 | review/rule 报告 | 未验证 | 仅作待核风险 |

![没有任何候选完整覆盖输入生成到可提交旧版回归测试](assets/fig_coverage.png)

*图 1：候选工具的“输入生成—旧版预言—可提交回归测试”综合覆盖仅为分析性判定，不是厂商测量值。数据来源：RealDiff、EvoSuite、Schemathesis、MaruCheck 等官方文档 [1][4][5][6]；图中分数是本报告用于比较的 0–1 判定，不能作为销售指标。*

## 4. 最强反例与“剩余缺口是否坍塌”

**EvoSuite 没有让剩余缺口坍塌，但迫使产品改名。** EvoSuite 的官方功能是从 Java 代码自动生成带断言的测试用例，并以覆盖为优化目标；它建议用小而有效的断言“summarize current behavior”，以捕捉当前行为、防止未来缺陷破坏 [4]。这直接证明“自动生成含断言测试”本身是旧想法，最早研究至少可追溯到 2011 年的 FSE 论文 [13]。2015 年受控实验还报告 41 名学生使用 EvoSuite 后平均分支覆盖提升 13%、测试时间减少 36%，说明其可用性有实验证据 [14]。因此，若 `blindspot` 只是“生成测试”，它不新；若只是“生成快照”，也不新。

EvoSuite 的边界同样明确：它是 single-version、implementation-current test generator。它的断言记录生成时刻的实现，而不是 base/head 的语义 delta；公开材料没有证明它接收两个 Git 版本、生成输入覆盖新签名、把旧值固化为独立预言，或输出旧版通过/新版失败的可提交测试。所以 **EvoSuite 推翻“自动生成断言测试”的独特性，却不推翻“自动生成跨版本回归 oracle”的独特性**。产品应停止宣称“自动生成测试”作为核心新颖点。

**MaruCheck 也没有让缺口坍塌，但迫使产品放弃“独立契约”作为独占卖点。** MaruCheck 明确使用人批准、版本化的 Quality Contract，针对 diff 做语义漂移检测，并提供可审计的 release decision、requirement ID 和复现命令 [6]。这比仅声称“AI 代码审查”具体得多。它的 QA Memory 还会召回历史缺陷并强制回归测试回验证计划 [6]。但 MaruCheck 的合约是产品/质量要求，不是旧实现的输入输出关系；它不自动从签名生成输入空间，也不证明它会在 base/head 两侧执行后写出失败测试。因此 `blindspot` 可以与 MaruCheck 正交：前者生成可执行的旧行为预言，后者可担任 policy/approval 与历史缺陷层。若无法证明生成能力，这层分工反而说明 `blindspot` 没有独立价值。

**最危险的未证伪路径是“规约 → 生成 → 双版本断言”，而不是 RealDiff。** 一个竞争者若从 OpenAPI/GraphQL 规格生成请求、对 base 与 head 的部署分别执行、把首次发现的有效响应保存为契约、再生成属性测试，已经覆盖 Schemathesis 的强项，并可绕过 RealDiff 的“现有测试”前提。若它还能自动更新 schema 与测试，则甚至逼近 MaruCheck 的威胁模型。本报告未找到完成该闭环的公开一手资料，但这属于证据空白，不是不存在的证明。**任何后续 novelty review 都应把此项列为优先反证检索；若发现，产品主张必须再次收缩。**

**缺口的真正承重边界只有三条。** 第一，是否能在没有现成测试覆盖时自动构造有效输入；第二，是否从旧版实际执行得到版本化、可审计的预言，而不是用户口述契约或当前快照；第三，是否生成脱离旧版后仍能执行并因新版行为变化而失败的测试。RealDiff 缺第一条且不满足第三条；EvoSuite 缺第二、第三条；Schemathesis 缺第二、第三条；MaruCheck 缺第一、第二条。`blindspot` 必须同时做到三者，才有资格称为“portable differential oracle generator”。

## 5. 可证伪的 head-to-head 验收：一个 Python before/after 就足以区分

**验收样例必须故意把“代码可运行、测试会覆盖、输出 schema 合法”都变成不足以通过的弱 oracle。** 使用 Python 3.12+，函数接受已注册的 `User` 并返回其在指定时区的当日有效优惠与扣减后金额。before 版把 UTC 日期边界当作账户时区日期，并允许浮点四舍五入；after 版声称修复为账户时区午夜边界且使用整数分。两者在大部分输入下输出相同，因此 source diff、普通覆盖和 schema check 都可能满意；真实回归只在跨日账户、负数余额和精度边界上显现。

```python
# baseline: src/billing.py @ base
from dataclasses import dataclass
from datetime import datetime, timezone

@dataclass
class User:
    id: int
    tz_name: str
    balance_cents: int

PROMO_PERCENT = 10
MIN_PROMO_CENTS = 0

def eligible_promo_total(user: User, now: datetime, cart_cents: int) -> dict:
    """Return promo code, discount, and final total in cents for today."""
    day = now.astimezone(timezone.utc).date()  # intentional legacy bug: UTC day
    if day.day % 2 == 0:
        code = "EVENDAY"
    else:
        code = "OTHERDAY"
    raw = cart_cents * PROMO_PERCENT / 100.0  # float intermediate
    discount = max(int(raw), MIN_PROMO_CENTS)
    final = user.balance_cents - cart_cents + discount  # not gated by balance
    return {
        "code": code,
        "day_key": day.isoformat(),
        "applied_discount_cents": discount,
        "final_balance_cents": final,
        "as_of": now.isoformat(),
    }
```

```python
# candidate: src/billing.py @ head
from dataclasses import dataclass
from datetime import datetime, timezone
import zoneinfo

@dataclass
class User:
    id: int
    tz_name: str
    balance_cents: int

PROMO_PERCENT = 10
MIN_PROMO_CENTS = 0

def eligible_promo_total(user: User, now: datetime, cart_cents: int) -> dict:
    zone = zoneinfo.ZoneInfo(user.tz_name)
    day = now.astimezone(zone).date()  # changed behavior
    if day.day % 2 == 0:
        code = "EVENDAY"
    else:
        code = "OTHERDAY"
    discount = cart_cents * PROMO_PERCENT // 100  # integer semantics
    discount = max(discount, MIN_PROMO_CENTS)
    if user.balance_cents < cart_cents:  # new policy
        discount = 0
    final = user.balance_cents - cart_cents + discount
    return {
        "code": code,
        "day_key": day.isoformat(),
        "applied_discount_cents": discount,
        "final_balance_cents": final,
        "as_of": now.isoformat(),
    }
```

**`blindspot` 的必要输出不是一段描述，而是一份可独立执行的测试与一份不可随意覆盖的预言。** 最低可接受产物如下；字段缺少任一项，或测试不能按指定方式分别通过/失败，即判差异化失败。

```yaml
schema: blindspot.oracle/1
generator:
  name: blindspot
  version: 0.1.0
subject:
  callable: billing:eligible_promo_total(User, datetime, int) -> dict
  language: python
  python_version: ">=3.12"
revisions:
  base:
    commit: BASE_COMMIT_SHA
    build: "python -m build ."
    invocation: "blindspot capture --revision BASE_COMMIT_SHA"
  head:
    commit: HEAD_COMMIT_SHA
    invocation: "blindspot assert --oracle tests/blindspot/billing_promo.oracle.yaml"
input_model:
  strategy: type_directed_with_constraints
  sources:
    - src/billing.py
  constraints:
    - path: cart_cents
      kind: boundary
      values: [-1, 0, 1, 99, 100, 101]
    - path: balance_cents
      kind: boundary
      values: [-1, 0, 1, 9999, 10000]
    - path: now
      kind: boundary_crossing
      fixed_instants:
        - "2026-01-15T23:30:00+00:00"
        - "2026-01-15T23:30:00+12:00"
        - "2026-07-15T23:30:00-10:00"
    - path: tz_name
      values: ["UTC", "Pacific/Auckland", "Pacific/Honolulu"]
oracle_cases:
  - id: blindspot:billing:001
    inputs:
      user: {id: 1, tz_name: "Pacific/Auckland", balance_cents: 10000}
      now: "2026-01-15T23:30:00+00:00"
      cart_cents: 100
    base_observation:
      raw_value:
        code: EVENDAY
        day_key: "2026-01-15"
        applied_discount_cents: 10
        final_balance_cents: 9910
        as_of: "2026-01-15T23:30:00+00:00"
      side_effects: []
      captured_at: 2026-01-16T03:00:00Z
      environment: {platform: linux, tzdata: 2025b}
    equivalence:
      value_fields: exact
      side_effects: exact
      environment_free: false
    status: pending_review
generated_test:
  path: tests/blindspot/test_billing_promo_001.py
  runner: pytest
  head_failure_expected: true
  head_observed:
    code: EVENDAY
    day_key: "2026-01-16"
    applied_discount_cents: 10
    final_balance_cents: 9910
    as_of: "2026-01-15T23:30:00+00:00"
```

```python
# tests/blindspot/test_billing_promo_001.py
import zoneinfo
from datetime import datetime, timezone

import pytest
import yaml

from src.billing import eligible_promo_total
from src.billing import User

ORACLE = yaml.safe_load(open("tests/blindspot/billing_promo.oracle.yaml", encoding="utf-8"))


@pytest.fixture
def oracle_case():
    return ORACLE["oracle_cases"][0]


def test_billing_promo_old_behavior_locked(oracle_case):
    case = oracle_case
    user = User(**case["inputs"]["user"])
    now = datetime.fromisoformat(case["inputs"]["now"])
    result = eligible_promo_total(user, now, case["inputs"]["cart_cents"])
    expected = case["base_observation"]["raw_value"]

    assert result["code"] == expected["code"], (
        f"differential oracle {case['id']}: code changed from "
        f"{expected['code']!r} to {result['code']!r}; this is a behavior delta, "
        "not an input-shape error"
    )
    assert result["day_key"] == expected["day_key"], (
        f"differential oracle {case['id']}: date boundary changed "
        f"{expected['day_key']!r} -> {result['day_key']!r}"
    )
    assert result["applied_discount_cents"] == expected["applied_discount_cents"]
    assert result["final_balance_cents"] == expected["final_balance_cents"]
```

**这个验收刻意排除四类廉价替代方案。** 第一，若 `blindspot` 只重放已有 pytest，必须证明它能生成上表中跨越 UTC/奥克兰午夜的输入；否则它只是 RealDiff 风格的观测器。第二，若它只按类型随机生成，必须证明策略从 `cart_cents: int` 与业务语义推导出负值和 99/100/101 边界；纯 random int 没有可复现边界选择不算通过。第三，若它只保存 YAML 快照，必须证明 `status: pending_review`、base commit SHA、capture environment、版本号和批准记录不可被普通测试运行覆盖；否则只是 `pytest-regressions`。第四，若它只生成“当前代码通过”的测试，必须把 base 与 head 两侧实际执行结果一并呈现；在 base 上运行必须通过、在 head 上必须失败。

**通过条件必须是机器可判定的四重结果。** 用 base commit 运行 `pytest tests/blindspot/test_billing_promo_001.py` 应全部通过；用 head commit 运行应至少失败于 `day_key`；若不替换捕获环境无法解释时区数据库变化，且不能把差异静默转成新基线，则应明确 `environment_mismatch`；若生成的输入在两侧都无法构造有效 `User`，则必须输出 `input_generation_failure`，而不是假阳性绿。发现 `applied_discount_cents` 变化还必须区分“修复精度 bug”和“未批准的行为变化”：若产品没有人类批准流程，它只是 bug detector；只有引入 explicit `approved_breaking_change` 后，才可把 delta 从 failure 转为 exception。

**没有单一 artifact 可以让差异化幸存。** 最低完整交付物必须同时包括：版本化 oracle schema；base commit/build invocation/environment；callable 的稳定语义 ID；约束推导或来源；base 观测值和副作用；等价策略；生成测试路径；head 实际值；可重现的失败信息；过期与批准状态。任何只输出 trace JSON、PR comment、cURL reproducer、OpenAPI contract 或 snapshot 的工具都不满足该 artifact。

## 6. 最终判断、定位与决策门槛

**新颖性结论：可以主张，但必须降格为“可验证的新颖性”，不是“无争议的新颖性”。** RealDiff 是已实现、跨语言、版本化 trace、运行时行为 diff，且正在维护；这是直接邻接证据，不能淡化 [1][3][9]。EvoSuite 是测试自动生成的反例，证明自动断言并非新概念 [4][13]；MaruCheck 是 AI 漂移审阅的反例，证明独立版本化契约与 QA Memory 也不是空白 [6]；Schemathesis 证明从接口规约自动生成 API 探针同样已有先例 [5]。因此，“portable differential oracle generator”如果没有明确前缀，属于过度宣称。

**能存活的最窄定位是：base-implementation-derived, commit-ready differential oracle compiler。** 完整表述建议为：`blindspot` 接收 base/head revision 与函数/接口边界，从签名与可观察类型约束自动生成有效输入，在可复现的 base 环境执行并抽取副作用感知预言，输出版本化、可批准、机器可读的 oracle 与脱离 base 后仍可运行的失败测试。它的差异不是“diff”，而是**把旧版运行时行为编译成新代码下的可执行断言**。这一表述有可验证边界：输入生成、base 执行、artifact provenance、commit-ready test、head failure。

**必须预设三条自我证伪门槛。** 门槛一：在示例和至少 5 个真实 Python 仓库中，若无现有测试触发目标路径，生成器不能构造一个有效输入，则它不是“auto-generator”，只是 trace 工具。门槛二：若 base 输入无法稳定执行、产品却写出无来源的新测试，则它不是“oracle”，而是猜测器。门槛三：若 head 改变语义而生成测试不失败，或测试需要重新运行 base 才能判定，则它不“portable”。任何一条失败都应立即收缩定位，而不是用 LLM 解释来补救。

**建议的竞争写法与禁止写法。** 推荐：`blindspot differs from RealDiff: it targets behavior not yet exercised by existing tests and turns observed base behavior into committed regression tests.` 推荐：`Unlike EvoSuite, it derives oracles from an explicit base revision rather than summarizing the current implementation; unlike MaruCheck, it generates executable inputs and before-after deltas rather than requiring authored Quality Contracts.` 禁止：`RealDiff only replays tests`；禁止：`no existing tool turns a diff into tests`；禁止：`portable differential oracle generator with no competition`；禁止把 `findings.json` 直接称为 portable behavior oracle。

**公开资料缺口会反向决定立项风险。** 本报告能核验 RealDiff 的发布版本、六语言与 early preview 状态、trace schema、CLI artifact 和局限；不能访问完整 GitHub 历史、issues、PR review、内部测试规模或真实生产采用，因此不能断言其用户规模、商业成熟度或完整 field coverage。EvoSuite、MaruCheck、Qodo、Greptile、CodeAnt 等产品的“是否自动生成 before/after 可提交测试”也仅有公开检索证据；对未直接读取官方页面或明确无官方材料的部分，均不应写成确定否定。最高风险的后续反例检索应优先覆盖：base/head 双侧 API fuzzing 产品、自动 characterization test generators、spec-to-property-test generators，以及 2025–2026 尚未被通用搜索收录的私有产品。

## 引用来源

[1] https://github.com/issacnitin/RealDiff
> “Read the result findings.json is the stable integration surface.”

[2] https://hn.today/go/gG9qMC0-
> “It builds both branches with instrumentation, runs the same test suite on each, and diffs the recorded arguments and return values.”

[3] https://github.com/issacnitin/RealDiff/blob/main/TRACE-FORMAT.md
> “Version: realdiff.trace/1”

[4] https://www.evosuite.org/evosuite/
> “EvoSuite is a tool that automatically generates test cases with assertions for classes written in Java code.”

[5] https://schemathesis.readthedocs.io/
> “Schemathesis automatically generates property-based tests from OpenAPI and GraphQL schemas or gRPC service descriptors”

[6] https://marucheck.dev/faq
> “MaruCheck is an open-source verification tool that independently checks whether AI-generated code still satisfies approved product behavior.”

[7] https://linuxcommandlibrary.com/man/realdiff
> “Status is early preview (v0.4.0).”

[8] https://pytest-regressions.readthedocs.io/en/latest/overview.html
> “This file should be committed to version control.”

[9] https://github.com/issacnitin/RealDiff/releases/tag/v0.4.0
> “RealDiff 0.4.0 is the breaking product rename and adds Python 3.12+ as the sixth traced language.”

[10] https://fast-check.dev/docs/introduction/what-is-property-based-testing/
> “A property-based test allows users to focus on the behaviors they want to assess, rather than the specific values required to assess them.”

[11] https://stryker-mutator.io/docs
> “Mutation testing introduces changes to your code, then runs your unit tests against the changed code.”

[12] https://qodo-merge-docs.qodo.ai
> “Qodo analyzes pull requests using specialized review agents that evaluate code from multiple perspectives.”

[13] https://dl-acm-org.acm-stag.literatumonline.com/doi/10.1145/2025113.2025179
> “EvoSuite: automatic test suite generation for object-oriented software”

[14] https://orbilu.uni.lu/handle/10993/21407
> “using EVOSUITE leads to an average branch coverage increase of +13%, and 36% less time is spent on testing”

[15] https://arxiv.org/pdf/2601.15074.pdf
> “Differential fuzzing is a software testing methodology in which multiple versions or independent implementations of a system are subjected to identical, randomly-generated inputs”
