---
title: PowerStore ServiceData 分析平台架构与实施计划
tags:
  - 产品/PowerStore
  - 运维/巡检
  - 操作/ServiceData
  - 工作/项目
created: 2026-12-18
updated: 2026-12-18
status: 设计评审
---

# PowerStore ServiceData 分析平台架构与实施计划

> 目标：在已落地的 PowerStore 日志分析工具 V1 上，形成与 [[工作/存储巡检/Unity日志分析工具/README|Unity 日志分析工具]] 同等工作流、但适应 PowerStore 集群/微服务数据形态的离线分析平台。
>
> 本文是 V2 设计与实施清单，不是 V1 已完成能力清单。详细任务见 [[工作/存储巡检/PowerStore日志分析工具/docs/TODO|TODO]]。

## 1. 结论先行

**不重写项目，不复制 Unity 解析器，也不先做 Web/LLM。** 保留 V1 的单文件入口、双击运行、流式抽取和纯标准库约束，按以下顺序演进：

> **Unity 对照基线**：真正可对标的是 `D:\AI\Unity_log_analysis` 的 TRiiAGE Automation Platform v1.3（FastAPI/Jinja2、上传→引擎→解析→HTML/Word、任务队列、报告对比、溯源、311 项测试），Vault 内 `Unity日志分析工具/` 只是另一个轻量单文件基线。PowerStore **复用 Unity 的工程护栏与交互范式，不复用 triage.exe、TRiiAGE 文本 parser 或 Unity 健康评分公式**。

1. **P0 消除错误结论**：采集日志不再当阵列故障日志；历史事件不冒充当前告警；未知数据明确标为缺失。
2. **P1 使用包内已经存在的高价值数据**：告警、配置、System Check 历史、容量和性能时序。
3. **P2 做跨层关联与多包对比**：告警 → 资源 → 硬件/日志/指标证据，形成可复核根因线索。
4. **P3 再考虑批量汇总和 LLM 解释**：规则引擎产生事实与证据，LLM 只解释，不直接决定严重度。

## 2. 当前基线与主要差距

### 2.1 V1 已有能力

位置：`工作/存储巡检/PowerStore日志分析工具/powerstore_service_data_analyzer.py`，V1.0.0。

- 输入单个 `.tar/.tgz/.tar.gz/.tar.xz`，只读离线分析，不连接阵列。
- 单遍流式按需抽取，非全量解包；3GB 真实包实测约 80 秒。
- 解析 `inventory.json`、`svc_diag_list --basic/--info/--battery/--show_drives/--network`、`pmcli`、IPMI/SEL、`dmesg`、core dump、OS 分区、`dc_log`。
- 输出 12 节 Markdown 报告与 JSON 摘要，支持双击运行。

### 2.2 与完整 Unity analysis 项目的对应

| Unity v1.3 已验证能力 | PowerStore 复用方式 | 阶段 |
|---|---|---|
| 上传 tar → 引擎 → 解析 → HTML/Word 四层管线 | V2 先做本地 `Ingest → Parse → Evidence/Rules → MD/JSON`；PowerStore 没有等价 triage.exe，直接读原始包，**不能把 Unity 引擎层照抄过来** | P0–P1 |
| 独立 job 目录、文件状态机、并发/超时/磁盘配额 | V2 单包仍走 CLI；需要批量/Web 时复用 job 隔离和保留策略，不提前引入队列服务 | P2/P3 |
| Core table 稳定锚点 + 辅助 parser 独立异常隔离 | PowerStore 没有 Core table：以原生 alert/diag/hardware 为事实源，metrics/journal 为辅助，所有 parser 故障隔离 | P0 |
| 每条结论 `source_type/confidence/source_ref` 和 Cite 原文 | 作为硬要求继承到 Evidence/Finding，不能等 UI 阶段再补 | P0–P1 |
| parse-if-present、缺失不崩、上游缺项与解析失败分开 | 对齐 Coverage/DataGap；区分版本不支持、未配置、主节点限定、采集失败和 parser 未实现 | P0 |
| 真实 fixture + 黄金回归 + reparse/compare | 脱敏 JSON/DB 小样本 + 报告对照；保留 `model.json` 后可重放，无需重读 3GB 原包 | P0/P2 |
| HTML 转义、路径校验、CSV 公式注入防护、超时与磁盘 floor | V2 当前 MD/CSV 同样需要路径/配额/CSV 防护；若上 HTML，沿用 Unity 已修复的 XSS/路径测试 | P0/P3 |
| HTML/Word、中英双语、拓扑、SVG/图表、行动项 | 等数据口径稳定后复用展示思路；不让 UI 先行掩盖解析缺口 | P2/P3 |
| Unity 健康评分五维权重 | **不直接复用**：样本已证明 Normal 与 ACTIVE Major 可并存，PowerStore 各面覆盖不一，先给分项事实与置信度，不急于总分 | 暂不承诺 |

Unity 的教训也直接进入实施护栏：单型号 regex 必须多样本回归；上游未产出与 parser 失败分开；缺失数据不能给满分；重复事件按对象去重；不允许报告硬编码某一样本路径；性能/容量趋势必须来自当前 job，不能拿其他阵列的数据补图。

### 2.3 V1 不能继续沿用的假设

| 问题 | 实测/代码证据 | V2 处置 |
|---|---|---|
| 把 `dc_log` 的 ERROR 判为阵列风险 | 样本的 ERROR 来自采集动作，如未配置 NAS、目录不存在、SCP 失败；V1 对最近 24h ERROR 直接标“风险” | `dc_log` 归入**采集完整性**，不是设备健康证据 |
| 默认包“无性能、无 Storage Pool 容量” | 同一样本含节点级 24h 5min 指标、集群/Appliance 约 30 天容量时序 | 增加覆盖探测和指标解析；无文件时才要求补采 |
| System Check“不进包，通过项不留痕” | 包内 `health_check.db` 有 3 次运行、177 个检查项、459 个组件记录 | 读取历史，但按运行时间标 stale；不能替代本次 System Check |
| 报告“集群健康 Normal”覆盖其他证据 | 样本 `alert.json` 有 50 条告警，其中 6 条 ACTIVE、4 条 Major；`Normal` 仅是 `svc_diag --basic` 输出 | 改为“诊断命令结论”，不做全局健康背书 |
| 仅靠 dmesg 次数定级 | 同一 NVRAM 管理通道错误可派生两条 finding；缺少时间窗、当前状态和关联对象 | 事件归一化、去重、关联磁盘/告警/当前状态后再定级 |
| 单一归档、单一样本规则 | 目前只验证 PowerStore 1200T / PSOS 4.1.0.3 / essential / 单 Appliance | 建 fixture 与样本矩阵，版本差异走适配器 |

### 2.4 本次样本重新实测的数据边界

样本：PowerStore 1200T，PSOS 4.1.0.3，essential，单 Appliance 双节点，采集时间 2026-10-14；13,135 个归档成员。**仅该样本实测，不能外推为所有版本/profile 的保证。**

| 数据 | 包内实测 | 可以做什么 | 不能宣称什么 |
|---|---|---|---|
| `config_capture_management_data/alert.json` | 50 条；6 ACTIVE、44 CLEARED；4 Major；含 event code、资源、发生/生成/清除/确认时间 | 当前告警、历史告警、按资源关联 | acknowledged ≠ 已恢复；ACTIVE 也可能陈旧，需关联当前状态 |
| 配置 JSON | Appliance、Node、Hardware、Volume、Host、FC/Ethernet、Remote System、License 等 | 配置快照、资源映射、主机/卷/端口上下文 | 不等于实时配置；以采集时间为准 |
| `performance_metrics_by_node_rollup_five_mins.json` | 578 行，N1/N2，2026-10-13 01:15 至 10-14 01:15 UTC | 24h IOPS/带宽/读写延迟、负载分析 | 不是所有资源均有 24h；不是秒级排障数据 |
| 节点资源利用 JSON | 580 行，同约 24h | CPU、前端、后端、驱动器利用与延迟关联 | 不能直接据此证明根因 |
| `space_metrics_by_cluster/appliance_rollup_one_hour.json` | 各 719 点，约 30 天；含物理总/已用、逻辑量、DR/ER | 容量水位、趋势、数据减少效率 | 不等于 Pool 全对象报表；指标语义须按官方口径复核 |
| 集群/Appliance 5min 性能 JSON | 样本各仅 1 行 | 采集时点快照 | 不伪造 24h 曲线，优先看覆盖矩阵 |
| counter CSV | 节点各有 5min CSV 归档 | 作为内部计数器补充数据源 | 字段多、语义未必公开；V2 先不以此为主链路 |
| `health_check.db` | 最近运行 2025-11-08，75 项中 1 Failed；距采集约 11 个月 | 历史 System Check 审计 | 不能称为“本次巡检通过/失败” |
| journal | 双节点大量二进制 journal；`journal_file_info` 有覆盖边界 | 后续做时间线和服务故障关联 | 不可当文本 grep；必须选择受控 reader，不能执行包内二进制 |
| `dc_log(.peer)` | 采集过程自身日志 | 判断缺文件、采集失败和覆盖完整性 | 不用于设备健康评分 |

**修正后的总边界**：Support Materials 可含短窗口性能、容量和配置快照，但内容依 profile、PSOS、资源类型和采集成功率变化；独立 Metrics Archive 仍是完整性能排障输入，REST/API 导出可补当前配置与更长趋势。运行时必须生成覆盖矩阵，而不是按产品名预设“有/无”。

## 3. 范围与非目标

### 3.1 目标用户与交付场景

- Dell TCSM/现场工程师：客户网络隔离，只有 Support Materials 包。
- 日常巡检：5–10 分钟内得到有证据的健康报告和明确补数清单。
- 故障复盘：按故障时间窗跨双节点关联告警、日志、硬件与性能。
- 多 Appliance：每个包独立解析，按 cluster/appliance ID 汇总，不把“包数”当“集群节点数”。

### 3.2 非目标

- 不替代 Dell Support、System Check、Live Optics/Metrics Archive 或持续监控。
- 不在客户阵列执行脚本、不修改配置、不自动修复。
- V2 不建设在线 REST 客户端、向量数据库或自动 KB 爬取；**不默认建设 Web 服务**。若“类似 Unity”要求同等 HTML/Word 体验，在 V2 数据模型验收后按 §10 的 P2.4 做本地单用户展示层，不阻塞离线分析器。
- 不把无公开 schema 的字段解释包装成 Dell 官方结论。

## 4. 总体架构

```text
Support Materials A1 [ + A2 ... ]     可选：Metrics Archive / System Check 导出
                 │                              │
                 ▼                              ▼
        ┌─────────────────────────────────────────────┐
        │ Ingest：归档识别、SHA-256、路径/大小防护、单遍抽取 │
        └──────────────────────┬──────────────────────┘
                               ▼
                 Source Registry + Coverage Matrix
              （包/文件/节点/profile/采集时间/覆盖窗口/缺失原因）
                               ▼
        ┌──────────────────────┴──────────────────────┐
        │ Parsers：配置/告警/诊断/硬件/日志/容量/性能/HC DB │
        └──────────────────────┬──────────────────────┘
                               ▼
                 Canonical Evidence Model（规范化事实）
         Cluster → Appliance → Node → Component / StorageResource
                               ▼
        ┌──────────────────────┴──────────────────────┐
        │ Correlator + Rules：时间窗、资源ID、双节点、去重、 │
        │ 当前状态门控、版本化规则、KB/证据引用、置信度      │
        └──────────────────────┬──────────────────────┘
                               ▼
               Findings + Data Gaps + Machine-readable Summary
                               ▼
             Markdown 报告 / JSON / CSV；后续批量与 LLM 只消费此层
```

### 4.1 模块建议

首版可为后续拆分做准备，不必一次性把 600 行脚本变成大型框架。

```text
PowerStore日志分析工具/
├── powerstore_service_data_analyzer.py  # 稳定 CLI/双击入口，V1 保留至迁移验收
├── README.md
├── 运行PowerStore日志分析工具.bat
├── docs/
│   ├── PowerStore ServiceData分析平台架构与实施计划-20261218.md
│   └── TODO.md
├── powerstore_analyzer/               # P0 起逐步落地
│   ├── cli.py                         # analyze / compare / validate-rules
│   ├── ingest.py                      # 流式读取、提取配额、清单与哈希
│   ├── sources.py                     # 路径发现、版本/profile 适配、覆盖矩阵
│   ├── models.py                      # Evidence/Finding/Resource/DataGap
│   ├── parsers/                       # management_json, diag, hardware, metrics, dc
│   ├── correlate.py                   # 时间线、资源映射、双节点与跨包聚合
│   ├── rules.py                       # 内置规则执行；阈值以代码/版本化配置为准
│   ├── report.py                      # MD/JSON/CSV 渲染，不含诊断逻辑
│   └── schema.py                      # summary schema 版本与兼容检查
├── rules/
│   ├── core.yaml                      # 若坚持零依赖则改用 JSON/TOML；不得伪称已支持 YAML
│   └── kb_overrides.json              # 可选，经审核的 KB 规则，不自动下载生效
└── tests/
    ├── fixtures/                      # 脱敏小样本，不提交完整客户包/数据库
    ├── expected/                      # 关键 finding 与 coverage 黄金结果
    └── test_*.py                      # unittest，覆盖异常/缺失/跨年/stale
```

> 规则文件格式最终选择以“纯标准库、可审阅”为准：优先 JSON 或 `tomllib`；不要为了 YAML 引入新运行时依赖。规则代码与阈值是唯一执行事实源，文档只生成说明。

## 5. 核心数据模型

### 5.1 Evidence（事实）

所有 parser 输出统一事实，不直接输出“风险”。最少字段：

```json
{
  "schema_version": "2.0",
  "source": {"bundle_sha256": "...", "path": "node_a/.../alert.json", "parser": "management_json", "parser_version": "..."},
  "scope": {"cluster_id": "...", "appliance_id": "A1", "node_id": "N1", "resource_type": "bond", "resource_id": "BOND1"},
  "observed_at": "2026-10-14T01:19:40Z",
  "window": {"start": "...", "end": "...", "timezone": "UTC"},
  "kind": "alert|metric|health_check|hardware|collection_issue|config",
  "name": "ONV_BOND_STATE_FAILED",
  "value": {"state": "ACTIVE", "severity": "Major", "event_code": "..."},
  "quality": {"complete": true, "stale": false, "warnings": []}
}
```

### 5.2 Finding（判断）

- `finding_id`：规则 ID + 资源 + 时间窗的稳定哈希，用于跨包去重。
- `severity`：`Critical / Major / Minor / Info`；报告显示可映射为“风险/观察/建议/OK”，但 JSON 保留原始严重度。
- `state`：`active / historical / suspected / needs_verification`。
- `confidence`：`confirmed / probable / possible`，由证据数量、时间新鲜度和规则来源决定，不能由 LLM 自报。
- `evidence_refs[]`：每条结论可回指原文件、字段/行号和时间。
- `rule_id/rule_version`：可复现，便于发现误判后对比。
- `recommendation`：条件式建议，明确何时开 SR、何时只是核对未使用端口。
- `kb_refs[]`：仅引用实际核验的 Dell KB，不根据关键词猜编号。

### 5.3 DataGap（数据缺口）

缺失不应静默变成“OK”。每项包含：需要的数据、影响哪个判断、当前覆盖、可选补采方式。例如：

- 没有近期 System Check → 不宣称当前全部通过；建议现场运行并导出结果。
- 只有节点级 24h 性能、缺少卷级 → 可做节点失衡初筛，不能定位单卷根因；补 Metrics Archive。
- 某 appliance 包缺失 → 集群冗余/复制判断标不完整；按 appliance ID 补齐。
- journal 不可用/尚未实现 reader → 不用 dc_log 代替业务日志，不影响其他解析器出报告。

## 6. 数据源优先级与判定顺序

### 6.1 当前健康与故障

1. **ACTIVE/CLEARED 告警与资源状态**：`alert.json` + 配置/hardware/端口当前快照。
2. **诊断输出**：`svc_diag`、`pmcli`、IPMI/SEL、BBU、core dump。
3. **System Check 历史**：`health_check.db`，必须显示运行时间；陈旧结果不覆盖当前证据。
4. **业务 journal**：后续用于事件时间线和服务组件定位。
5. **dmesg 与关键字**：作为线索，关联设备、时间、状态和告警后升级；不能仅按命中次数定级。
6. **`dc_log` 独立为采集质量**，永不直接产生设备故障。

### 6.2 性能与容量

- 先探测每个 JSON 的实际时间范围、对象 ID、行数、采样周期与空洞，再决定可分析内容。
- 汇总最少展示：数据覆盖、P50/P95/P99、峰值及发生时间、读/写延迟、IOPS/带宽、节点不对称、容量起止与斜率。
- 不把 `max_avg_*` 当全局 `max_*`，不混用采样点与实体求和，不把带宽 Byte/s 与 bit/s 混淆。
- 延迟/IOPS 关联用同一时间窗与实体；节点间可比性须同时报告 workload，避免“负载不同却判节点异常”。
- 性能异常阈值没有官方依据时先标“统计离群/待基线”，不得硬编码为 Dell 故障标准。
- 容量字段的 physical/data/logical、DR/ER、thin savings 必须引用官方定义；裸盘容量不用于代替 physical used%。

### 6.3 时间线关联

统一保留 UTC，同时报告可配置客户本地时区；原始时间字符串不丢。以 `raised/generated/cleared` 区分：

- `raised_at`：问题首次发生；长期 ACTIVE 说明首次发生早，不代表最后一次更新也早。
- `generated_at`：当前状态/记录刷新时间；不可当故障首次发生时间。
- `cleared_at`：清除时间；acknowledged 仅表示确认，不表示恢复。
- 对长期 ACTIVE 告警检查最近 generated/配置状态，标记“可能陈旧”，而不是自动清除或自动确认故障。

## 7. 规则引擎与安全边界

### 7.1 规则分层

| 层 | 内容 | 定级原则 |
|---|---|---|
| R0 数据质量 | 缺文件、解析失败、时间窗短、采集动作失败 | 只影响覆盖/置信度，不是阵列故障 |
| R1 原生事实 | Dell alert severity/state、health check、硬件 fault 位 | 保留原生语义，附加时间/资源上下文 |
| R2 派生关联 | 多源同资源、双节点差异、日志与性能同窗 | 只有关联成立才升级，保留证据链 |
| R3 统计异常 | 延迟分位数、容量斜率、节点负载偏差 | 标“观察/待基线”，不冒充官方阈值 |
| R4 KB 规则 | 经官方 KB 验证的版本+条件+动作 | 带 KB、适用版本、审核日期和失效复核 |

### 7.2 归档和敏感数据

- 拒绝绝对路径、`..` 穿越、非普通文件链接；设置单文件/总抽取大小和文件数上限，防压缩炸弹。
- 只读取包内文本、JSON、CSV、SQLite；**不执行包内 binaries、脚本、library 或自带 journalctl**。
- SQLite 用只读 URI 打开复制到受控临时目录的 DB，限制查询行数，不运行包内扩展。
- 默认不提取完整 journal；若实现，优先受信任的本机 `journalctl --file/--directory` 只读读取，并做版本兼容验证；失败则明确标 DataGap。无安全纯 Python reader 时不以自研二进制解析为短期目标。
- 默认报告包含客户标识、IP、序列号、主机/WWN 等敏感信息；外发和测试 fixture 必须脱敏，完整客户包不进 Git。
- 原始包、抽取文件、报告分开存放；默认不自动删除原始证据。

## 8. 报告信息架构

1. **执行摘要**：当前风险、历史遗留、数据缺口三栏，不用单一“Normal”覆盖所有面。
2. **采集身份与覆盖矩阵**：包哈希、profile、PSOS、cluster/appliance、采集起止、分析器/规则版本。
3. **ACTIVE 告警**：severity、首次/最近时间、资源、确认/清除状态、证据链接。
4. **集群/Appliance/节点**：拓扑、版本一致性、冗余、各包完整性。
5. **System Check**：历史运行表与 stale 标识；本次未运行明确提示。
6. **硬件/网络**：BBU、盘、NVRAM、IPMI/SEL、端口/Bond，关联 ACTIVE 告警。
7. **容量**：真实物理水位、趋势、DR/ER、覆盖窗口；缺数据时给补数项。
8. **性能**：仅对有足够覆盖的对象出图/表，注明采样和单位。
9. **事件时间线**：故障窗口内跨源关联，历史噪音折叠。
10. **采集完整性**：dc_log、缺失动作、journal 覆盖和解析失败。
11. **建议与 SR 包**：按“立即/计划/观察”排序，附证据与需补数据。
12. **附录**：规则版本、字段口径、已知局限、机器摘要路径。

## 9. 验收标准

### 9.1 V2.0 必过门槛

- 在现有 1200T 样本上，不再出现“dc_log 最近 24h 有 ERROR → 阵列风险”；采集失败单列。
- 报告列出 6 条 ACTIVE、44 条 CLEARED，且 acknowledged 不被当作 cleared；Major 告警进入摘要。
- 节点性能显示约 24h 实际覆盖，集群/Appliance 容量显示约 30 天；只有 1 点的对象不生成趋势结论。
- System Check 显示为 2025 年历史结果，不能写成 2026-10-14 当次通过/失败。
- “Normal”只表述 `svc_diag --basic`；全局摘要同时考虑 ACTIVE Major。
- 任一可选 parser 失败不影响其他报告生成，失败进入 DataGap 和解析日志。
- 同一输入重复运行，finding ID、事实计数和关键结论稳定；报告生成时间除外。
- 单元测试覆盖：路径穿越、压缩炸弹配额、损坏 JSON/DB、缺节点、跨年时区、空指标、全 CLEARED、长期 ACTIVE、重复文件、版本不一致。

### 9.2 推广前样本矩阵

至少取得脱敏 fixture/授权测试包：

| 维度 | 最低覆盖 |
|---|---|
| PSOS | 3.x、4.0/4.1、当前客户主流 4.x；按实际可得样本，不虚构兼容承诺 |
| Profile | essential、detailed/现场 `list_profiles` 实际项、带明确 timeframe 的包 |
| 部署 | 单 Appliance 双节点；多 Appliance 多包；如客户有 Metro/Replication/NAS 再单列 |
| 状态 | 健康、ACTIVE 硬件告警、性能问题、采集不完整、无 journal/DB/配置捕获 |
| 输出 | 每类至少有 1 个人工复核的黄金报告，不以“脚本能跑完”代替分析正确性 |

## 10. 实施顺序

详见 [[工作/存储巡检/PowerStore日志分析工具/docs/TODO|TODO.md]]：

- **P0（1 个迭代）**：冻结 V1 基线 → 修正数据边界 → 告警/覆盖/采集质量 → 最小回归测试。
- **P1（1–2 个迭代）**：容量/性能/配置/System Check → 统一 Evidence/Finding → 新报告。
- **P2（按需）**：journal 时间线、多 Appliance/多包对比、KB 规则库和基线；另设 **P2.4 Unity 同等本地报告层**（HTML/Word/Cite/对比），采用独立 job 目录与已验证的安全护栏。
- **P3（独立立项）**：批量 fleet 视图、REST/Metrics Archive 输入、LLM 解释；均不阻塞 V2 离线工具。若用户要求“同等 Unity 平台”而非“同等离线分析”，将 P2.4 提前到 P1 报告稳定后，而不是直接跳到 P3。

## 11. 待用户拍板的问题

不阻塞 P0，默认采用括号内方案：

1. V2 首要用途是“日常巡检”还是“故障根因分析”？（默认日常巡检，保留故障时间窗）
2. “类似 Unity”指同等离线分析能力，还是也要上传页面、HTML/Word、双语和报告对比？（默认先完成分析内核，P2.4 做本地报告层；若要完全同等可将 P2.4 提前）
3. 是否允许暂存更多真实样本作本地回归？（默认只留本地、不提交 Git，fixture 必须脱敏）
4. 报告时区统一客户本地还是 UTC？（默认 UTC 原值 + 可配置本地显示）
5. 是否要求单文件脚本长期不变？（默认可模块化，但继续提供原 bat/CLI 和零依赖运行）
6. 性能图的交付是否必须？（默认 V2.0 先做表和摘要，图形在口径稳定后实现）

## 12. 官方依据与本次核验

- [Dell KB 000133407：PowerStore 各类日志收集](https://www.dell.com/support/kbdoc/en-us/000133407/powerstore-how-to-generate-and-collect-various-logs-from-powerstore)：Support Materials 按 appliance；复制/Metro 需所有集群和 appliance；Performance Metrics Archive 独立生成，PSOS 3.x+，4.1+ 可用 `svc_pstcli metrics_archive generate`。
- [PowerStore Service Scripts Guide：svc_dc run](https://www.dell.com/support/manuals/en-us/powerstore-9000t/pwrstr-ssg/generate-a-support-materials-bundle-svcdc-run?guid=guid-861655a7-b735-4230-9a9d-cd0602e67a0d&lang=en-us)：`-p/-a/-vol/-vvol/-t/-from/-to`；journal 时间窗可选 24h/48h/1周/2周/custom，自定义时间为 UTC；默认本地 appliance。
- [PowerStore Monitoring：性能采集与保留](https://www.dell.com/support/manuals/en-us/powerstore-1000/pwrstr-monitoring/performance-metrics-collection-and-retention-periods?guid=guid-2ad782f2-9277-48ec-875f-0ad6f2c9c02d&lang=en-us)：5min 保留 1 天、1h 保留 30 天、1d 保留 2 年；与样本节点 24h/容量约 30 天相吻合，但不能据此保证每个导出文件完整。
- [PowerStore Monitoring：Events and alerts](https://www.dell.com/support/manuals/en-us/powerstore-1000/pwrstr-monitoring/events-and-alerts?guid=guid-fa0484ca-4ffa-434c-a4bd-2d58ee1a9a43&lang=en-us)：acknowledged 只表示用户确认；cleared 是独立状态。
- [PowerStore Monitoring：生成 Metrics Archive](https://www.dell.com/support/manuals/en-us/powerstore-1000/pwrstr-monitoring/generating-performance-metrics-archives?guid=guid-ca2c232f-58fa-4aa9-b63f-5a8ba26461bb&lang=en-us)：Manager/REST/CLI 均可生成和下载。
- Unity 工程基线：`D:\AI\Unity_log_analysis\README.md`、`docs/ARCHITECTURE.md`（§2 已验证事实、§3 四层管线、§5 安全、§7.1 溯源、§11 解析审计、§12 PowerStore 工具生态）、`docs/ROADMAP.md` 和 `PENDING_TASKS.md`。Unity 报告 311/311 测试是其文档记录的当前基线，本次未重新执行该工程测试。
- 本地依据：[[技术文档/DellEMC/PowerStore/PowerStore-ServiceData日志分析方法-20261202|ServiceData 方法]]、[[工作/存储巡检/PowerStore日志分析工具/README|V1 工具]]、[[工作/存储巡检/Dell PowerStore 1200T DE400241205570 巡检分析 2026-12-02|V1 实测报告]]。
- 2026-12-18 本地只读探测：直接遍历样本 tar、读取抽取的 JSON 与 SQLite `mode=ro`，未执行任何包内程序。临时探测文件在 `tmp/powerstore_arch_probe_20261218/`，不是项目测试集。

**检索限制**：Dell 网页正文通过 Tavily 官方页面摘要核验；WebFetch 对 `www.dell.com` 被安全验证拦截，未抓取整页。涉及命令/保留期的内容均有官方搜索结果原文支持；包内文件布局与计数来自本地样本实测，不伪装成 Dell 官方 schema。
