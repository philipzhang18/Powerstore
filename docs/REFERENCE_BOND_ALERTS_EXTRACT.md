# 引用文档摘录：PowerStore Bond / FSN 网络告警报错内容

**抓取时间**: 2026-12-19 UTC  
**抓取目的**: 将 Dell 官方文档中关于 Bond 端口 / Fail-Safe Network (FSN) 报错的内容落地存档，供日志分析引用  
**覆盖事件码**: `0x01807A01` ~ `0x01807A03`（Bond）、`0x01807B01` ~ `0x01807B06`（FSN）

---

## 📌 来源链接汇总

| # | 来源 | 链接 |
|---|---|---|
| A | Dell PowerStore Events and Alerts Reference Guide (Rev A08, Feb 2025) | https://dl.dell.com/content/manual39097742 |
| A' | 同上（PDF 原件副本） | https://objects.icecat.biz/objects/mmo_114546182_1749658522_2276_2582122.pdf |
| B | Dell KB 000197305（英文版） | https://www.dell.com/support/kbdoc/en-us/000197305/powerstore-alerts-bond-ports-status-and-fail-safe-network-state-alerts |
| B' | Dell KB 000197305（中文版，用户指定） | https://www.dell.com/support/kbdoc/zh-cn/000197305/powerstore-alerts-bond-ports-status-and-fail-safe-network-state-alerts |

> ⚠️ **抓取说明**: 来源 B'（中文版）在抓取时被 Dell 站点反爬拒绝（Akamai `edgesuite.net`，HTTP 403，curl / requests / playwright 均失败）。
> 因此 B' 的**内容取自英文版 B**（KB 各语言版正文一致，仅语言不同），B' 链接保留供人工访问核对；
> 中文描述取自搜索引擎索引的中文版摘要（见 §4）。

---

## 1️⃣ 报错核心结论（快速参考）

| event_code | Sev | Alert ID | 消息（英文） | 系统影响 | KB |
|---|---|---|---|---|---|
| `0x01807A02` | **MAJOR** | ONV_BOND_STATE_DEGRADED | One or more bond ports are in link down state or LACP is in degraded state. | Network performance may be degraded. | 000197305 |
| `0x01807A03` | **MAJOR** | **ONV_BOND_STATE_FAILED** | **All of the bond ports are down.** | **Network connectivity is limited.** | 000197305 |
| `0x01807B02` | MINOR | ONV_FSN_STATE_SECONDARY_FAILED | Secondary port of the Fail-Safe Network (FSN) is in link down state. | Network high availability is limited. | 000197305 |
| `0x01807B03` | **MAJOR** | ONV_FSN_STATE_PRIMARY_FAILED | Primary port of the Fail-Safe Network (FSN) is in link down state. | Network performance and high availability may be degraded. | 000197305 |
| `0x01807B05` | **MAJOR** | ONV_FSN_STATE_FAILED | All ports of the Fail-Safe Network (FSN) are in link down state. | Network connectivity is limited. | 000197305 |

> 信息级（无报错含义，仅状态正常/变更）：`0x01807A01`（Bond up, LACP 正确）、`0x01807B01`（FSN up）、`0x01807B04`（FSN 故障回切主端口）、`0x01807B06`（FSN 活动端口变更）。

---

## 2️⃣ 来源 A：Dell PowerStore Events and Alerts Reference Guide（Rev A08, Feb 2025）摘录

**链接**: [https://dl.dell.com/content/manual39097742](https://dl.dell.com/content/manual39097742)  
**本地副本**: `tmp\ps_events_alerts_refguide.pdf`（274 页） / `tmp\ps_events_alerts_refguide.txt`（提取文本）  
**表格结构**: Event code | Severity | Alert raised | Call home | Message | Repair Flow | System Impact | KB article ID

### 2.1 Bond 端口状态族（0x01807A）

| event_code | Severity | Alert raised | Call home | Message | Repair Flow | System Impact | KB |
|---|---|---|---|---|---|---|---|
| `0x01807A01` | INFO | FALSE | FALSE | All ports of the bond are in link up state and Link Aggregation Control Protocol (LACP) configuration is correct. | — | — | — |
| `0x01807A02` | **MAJOR** | TRUE | FALSE | One or more bond ports are in link down state or Link Aggregation Control Protocol (LACP) is in degraded state. | Ensure that bond ports are properly cabled to the data switches and Link Aggregation Control Protocol (LACP) is properly configured. | Network performance may be degraded. | 000197305 |
| `0x01807A03` | **MAJOR** | TRUE | FALSE | All of the bond ports are down. | Ensure bond ports are properly cabled and data switch ports are up. | Network connectivity is limited. | 000197305 |

### 2.2 Fail-Safe Network (FSN) 状态族（0x01807B）

| event_code | Severity | Alert raised | Call home | Message | Repair Flow | System Impact | KB |
|---|---|---|---|---|---|---|---|
| `0x01807B01` | INFO | FALSE | FALSE | All ports of the Fail-Safe Network (FSN) are up. | — | — | — |
| `0x01807B02` | MINOR | TRUE | FALSE | Secondary port of the Fail-Safe Network (FSN) is in link down state. | Ensure Fail-Safe Network (FSN) ports are properly cabled and data switch ports are up. | Network high availability is limited. | 000197305 |
| `0x01807B03` | **MAJOR** | TRUE | FALSE | Primary port of the Fail-Safe Network (FSN) is in link down state. | Ensure Fail-Safe Network (FSN) ports are properly cabled and data switch ports are up. | The network performance and high availability may be degraded. | 000197305 |
| `0x01807B04` | INFO | FALSE | FALSE | Fail-Safe Network (FSN) is failing back to the primary port. | — | — | — |
| `0x01807B05` | **MAJOR** | TRUE | FALSE | All ports of the Fail-Safe Network (FSN) are in link down state. | Ensure Fail-Safe Network (FSN) ports are properly cabled and data switch ports are up. | Network connectivity is limited. | 000197305 |
| `0x01807B06` | INFO | FALSE | FALSE | Active port of Fail-Safe Network (FSN) has changed. | — | — | — |

---

## 3️⃣ 来源 B：Dell KB 000197305（英文版）摘录

**链接**: [https://www.dell.com/support/kbdoc/en-us/000197305](https://www.dell.com/support/kbdoc/en-us/000197305)  
**摘要**: 本文描述 PowerStore Ongoing Network Validation (ONV) 的 Bond 端口状态与 FSN 状态告警。  
**文章属性**: 编号 000197305 | 类型 Solution | Last Modified: 18 Sep 2026 | Version 14 | 适用产品: PowerStore

### 3.1 ONV_BOND_STATE_DEGRADED
- **Alert ID**: `ONV_BOND_STATE_DEGRADED`
- **Error Code**: `0x01807A02`
- **Alert Text**: One or more bond ports are in link down state or Link Aggregation Control Protocol (LACP) is in degraded state.
- **Impact**: Network performance may be degraded.
- **Resolution**: Ensure that bond ports are properly cabled to the data switches and the Link Aggregation Control Protocol (LACP) is properly configured. See the Dell PowerStore PowerStore T and Q Networking Guide for Storage Services.

### 3.2 ONV_BOND_STATE_FAILED
- **Alert ID**: `ONV_BOND_STATE_FAILED`
- **Error Code**: `0x01807A03`
- **Alert Text**: All of the bond ports are down.
- **Impact**: Network connectivity is limited.
- **Resolution**:
  - PowerStoreOS 3.0 引入 "User-Defined Bonds"（供 SDNAS 使用）。
  - 此告警跟踪所有 bond（用户定义 + 默认系统 bond）并验证其运行；**若 bond 的两个端口均断开则触发**。
  - **已知问题**: 仅 FC 系统升级到 PowerStoreOS 3.0 后可能误报此告警。
  - **Workaround**:
    - 若使用文件服务 + 用户定义 bond 或系统 bond：确保 bond 端口正确布线且数据交换机端口 up（见 PowerStore T/Q Networking Guide for Storage Services）。
    - 若为**纯 FC 设备**（无文件服务、未用系统 bond）：**可忽略此告警**。
    - 可**确认（acknowledge）** 告警 —— 暂时修复，但节点重启后可能复发；此问题计划在后续版本修复。
  - **Note**: **升级到 PowerStoreOS 4.3 及以上可解决**该告警。

### 3.3 ONV_FSN_STATE_SECONDARY_FAILED
- **Alert ID**: `ONV_FSN_STATE_SECONDARY_FAILED`
- **Error Code**: `0x01807B02`
- **Alert Text**: Secondary port of the Fail-Safe Network (FSN) is in link down state.
- **Impact**: Network high availability is limited.
- **Resolution**: Ensure Fail-Safe Network (FSN) ports are properly cabled and data switch ports are up.

### 3.4 ONV_FSN_STATE_PRIMARY_FAILED
- **Alert ID**: `ONV_FSN_STATE_PRIMARY_FAILED`
- **Error Code**: `0x01807B03`
- **Alert Text**: Primary port of the Fail-Safe Network (FSN) is in link down state.
- **Impact**: The network performance and high availability may be degraded.
- **Resolution**: Ensure Fail-Safe Network (FSN) ports are properly cabled and data switch ports are up.

### 3.5 ONV_FSN_STATE_FAILED
- **Alert ID**: `ONV_FSN_STATE_FAILED`
- **Error Code**: `0x01807B05`
- **Alert Text**: All ports of the Fail-Safe Network (FSN) are in link down state.
- **Impact**: Network connectivity is limited.
- **Resolution**: Ensure Fail-Safe Network (FSN) ports are properly cabled and data switch ports are up.

### 3.6 Additional Information
- 部分告警并非所有 PowerStore 版本都支持。
- 完整告警列表见：Dell PowerStore Events and Alerts Reference Guide。

---

## 4️⃣ 来源 B'：Dell KB 000197305（中文版）补充

**链接**: [https://www.dell.com/support/kbdoc/zh-cn/000197305](https://www.dell.com/support/kbdoc/zh-cn/000197305)  
**抓取状态**: ⚠️ Dell 反爬（Akamai 403），正文取自英文版；以下为搜索引擎索引的中文版核心摘要。

- **ONV_BOND_STATE_DEGRADED / `0x01807A02`**: 「一个或多个绑定端口处于链路关闭状态或链路聚合控制协议（LACP）处于降级状态。」影响：网络性能可能会下降。解决：确保绑定端口已正确连接到数据交换机，并且 LACP 已正确配置。
- **ONV_BOND_STATE_FAILED / `0x01807A03`**: 「**所有绑定端口均已关闭。**」影响：网络连接受限。解决：若 bond 两个端口均断开则触发；仅 FC 系统升级到 PowerStoreOS 3.0 后可能误报；纯 FC 设备可忽略；可确认（暂时修复，节点重启后可能复发）；**升级到 PowerStoreOS 4.3 及以上可解决**。

---

## 5️⃣ 对你样本（base_event_code 25197056 = 0x01807A00）的落地

- `25197056`（`0x01807A00`）→ `event_code 0x01807A03` → **ONV_BOND_STATE_FAILED / MAJOR** / "All of the bond ports are down."
- 你样本对象: `BaseEnclosure-NodeA-bond0` 与 `BaseEnclosure-NodeB-bond0`，`raised_timestamp 2024-04-10 03:22:11`，ACTIVE、已确认、未清除。
- **建议**: 结合 KB §3.2 —— 若该机器为纯 FC（无文件服务、未用系统 bond），此告警很可能是 **PowerStoreOS 3.0 升级后的已知误报**，可忽略；否则排查 bond 端口布线/交换机端口状态；**升级到 PowerStoreOS 4.3+ 可根治**。
