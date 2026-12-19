# Event Code 映射：base_event_code → severity / description

**创建时间**: 2026-12-19 UTC  
**目标**: 将数字 `base_event_code` 映射到 `severity` 与 `description`（PowerStore）

---

## ✅ 结论（针对用户样本）

| 字段 | 值 |
|---|---|
| `base_event_code` | `25197056` = `0x01807A00` |
| 对应 `event_code` | `0x01807A03` |
| Alert ID | `ONV_BOND_STATE_FAILED` |
| **Severity** | **Major** |
| **Description** | **"All of the bond ports are down."** |
| Title | "Bond state (failed)" |
| Resource type | `bond` |
| 系统影响 | Network connectivity is limited. |
| 修复建议 | Ensure bond ports are properly cabled and data switch ports are up. |
| 关联 KB | Dell KB 000197305 |
| 官方文档 | Dell PowerStore Events and Alerts Reference Guide (Rev A08, Feb 2025) |

> **注意**: 用户样本中该告警出现在 `BaseEnclosure-NodeA-bond0` 与 `BaseEnclosure-NodeB-bond0` 两个对象上，
> 自 `2024-04-10 03:22:11` 起 ACTIVE、`is_acknowledged=true`、未清除（长期遗留告警）。

---

## 🔑 核心方法学：base_event_code 与 event_code 的关系

在 PowerStore 的 `alert` 数据中，**同一条告警**有两个编码字段：

- `base_event_code`（十进制数字，如 `25197056`）—— 告警"类型基码"
- `event_code`（十六进制字符串，如 `0x01807A03`）—— 告警的"具体事件码"

两者通过**相同的 `id` 一一对应**，且满足编码规律：

```
base_event_code = event_code & 0xFFFFFF00   （低 8 位清零）
event_code      = base_event_code | 子状态低位字节
```

### 验证（16 个样本全部成立）

| base_event_code | = event_code 低字节清零 | event_code | severity | name |
|---|---|---|---|---|
| 25197056 `0x01807A00` | ✅ | `0x01807A03` | Major | ONV_BOND_STATE_FAILED |
| 25193472 `0x01806C00` | ✅ | `0x01806C01` | Info | ONV_NTP_TRUST_LEVEL_OK |
| 25192448 `0x01806800` | ✅ | `0x01806802` | Minor | ONV_APPLIANCE_CABLING_... |
| 25193728 `0x01806D00` | ✅ | `0x01806D01` | Info | ONV_NODE_TIME_SYNC_STATUS_OK |
| 25196544 `0x01807800` | ✅ | `0x01807802` | Major | ONV_ICC_NETWORK_PING_STATUS_UNREACHABLE |
| 13632512 `0x00D00400` | ✅ | `0x00D00401` | Info | REMOTE_SUPPORT_ENABLE_REMINDER_NUDGE |
| 3183616 `0x00309400` | ✅ | `0x00309401` | Info | XMS_FANPACK_FRU_STATE_HEALTHY |
| 3175424 `0x00307400` | ✅ | `0x00307401` / **`0x00307404`** | Info / **Major** | XMS_FEPORT_PORT_STATE_UP / **DOWN_IN_USE** |
| 3197696 `0x0030CB00` | ✅ | `0x0030CB02` | Info | XMS_NODE_IO_SERVICE_LEVEL_READY |
| 3191040 `0x0030B100` | ✅ | `0x0030B101` | Info | XMS_NODE_LED_STATE_OFF |
| 3190784 `0x0030B000` | ✅ | `0x0030B001` | Info | XMS_ENCLOSURE_LED_STATE_OFF |
| （其余 6 个） | ✅ | — | — | — |

> **含义**: 官方参考指南按 `event_code`（含低位子状态字节）索引，不单独列出 `0x01807A00` 这类"基码"。
> 因此映射时需要**先从 base_event_code 还原到 event_code 族**（低字节可能为多个子状态），再查指南。
> 对同一 alert 实例，直接用其 `event_code` 即可命中指南表。

> ⚠️ **关键修正（2026-12-19）**: 同一 `base_event_code` 可对应**多个** `event_code`（不同告警实例）！
> 例如 `0x00307400` 既有 CLEARED 的 `0x00307401`(INFO, FEPort状态恢复)，也有 **ACTIVE 的 `0x00307404`(MAJOR, 管理端口link down)**。
> 因此仅凭 `base_event_code` 无法唯一确定子事件；**必须用每条告警自己的 `event_code`（management 侧）精确匹配**。
> 族匹配"取最高严重度"通常能给出正确的 severity，但 `alert_id`/描述在同严重度子事件时可能不准。

---

## 📖 官方来源

### 1. Dell PowerStore Events and Alerts Reference Guide (Rev A08, Feb 2025)

- PDF（274 页）: `D:\AI\PowerStore_log_analysis\tmp\ps_events_alerts_refguide.pdf`
- 提取文本: `D:\AI\PowerStore_log_analysis\tmp\ps_events_alerts_refguide.txt`
- 表格列: Event code | Severity | Alert raised | Call home | Message | Repair flow | System impact | KB article ID

### 2. Dell KB 000197305 — PowerStore Alerts: Bond Ports Status and Fail-Safe Network State Alerts

- URL: `https://www.dell.com/support/kbdoc/en-us/000197305`
- 中文版: `https://www.dell.com/support/kbdoc/zh-cn/000197305`
- Last Modified: 18 Sep 2026, Version 14

---

## 🔗 Bond 事件族完整表（0x01807A / 0x01807B）

| event_code | Severity | Alert ID | 消息 | 修复 | 影响 | KB |
|---|---|---|---|---|---|---|
| `0x01807A01` | INFO | — | All ports of the bond are in link up state and LACP configuration is correct. | — | — | — |
| `0x01807A02` | **MAJOR** | ONV_BOND_STATE_DEGRADED | One or more bond ports are in link down state or LACP is in degraded state. | Ensure bond ports are properly cabled to data switches and LACP is properly configured. | Network performance may be degraded. | 000197305 |
| `0x01807A03` | **MAJOR** | ONV_BOND_STATE_FAILED | All of the bond ports are down. | Ensure bond ports are properly cabled and data switch ports are up. | Network connectivity is limited. | 000197305 |
| `0x01807B01` | INFO | — | All ports of the Fail-Safe Network (FSN) are up. | — | — | — |
| `0x01807B02` | MINOR | ONV_FSN_STATE_SECONDARY_FAILED | Secondary port of the Fail-Safe Network (FSN) is in link down state. | Ensure FSN ports are properly cabled and data switch ports are up. | Network high availability is limited. | 000197305 |
| `0x01807B03` | **MAJOR** | ONV_FSN_STATE_PRIMARY_FAILED | Primary port of the Fail-Safe Network (FSN) is in link down state. | Ensure FSN ports are properly cabled and data switch ports are up. | Network performance and high availability may be degraded. | 000197305 |

## 🔗 补充：样本中另外 4 个 Event Code 族（2026-12-19 新增）

### Support Connectivity 提醒族（0x00D004）

| event_code | Severity | Alert ID | 消息 | 修复 | 影响 | KB |
|---|---|---|---|---|---|---|
| `0x00D00401` | INFO | REMOTE_SUPPORT_ENABLE_REMINDER_NUDGE | Support Connectivity is not enabled for the cluster. | Navigate to Settings -> Support -> Support Connectivity to enable the connectivity status. | — | — |
| `0x00D00402` | INFO | REMOTE_SUPPORT_ENABLE_REMINDER_CLEARED | Reminder to enable Support Connectivity was cleared. | — | — | — |

### 前端端口状态族（0x003074）

| event_code | Severity | Alert ID | 消息 | 修复 | 影响 | KB |
|---|---|---|---|---|---|---|
| `0x00307401` | INFO | XMS_FEPORT_PORT_STATE_UP | Port state has changed from %(old_value) to %(port_state). | — | — | — |
| `0x00307402` | INFO | XMS_FEPORT_PORT_LINK_DOWN_NOT_IN_USE | Port link is down but not in use. | — | — | — |
| `0x00307403` | INFO | XMS_FEPORT_PORT_LINK_UNKNOWN | Port link status is unknown. | — | — | — |
| `0x00307404` | **MAJOR** | XMS_FEPORT_PORT_STATE_DOWN_IN_USE | Port link is down. | Check cabling, your SFP connectors, and connectivity to the port. | Data availability and performance may be degraded. | 000129881 |
| `0x00307405` | MINOR | XMS_FEPORT_PORT_SPEED_MISMATCH | Port link speed in each node of the appliance do not match. | Install identical components on each node. | Performance may be degraded. | 000129881 |

### 管理端口冗余/布线族（0x018068）

| event_code | Severity | Alert ID | 消息 | 修复 | 影响 | KB |
|---|---|---|---|---|---|---|
| `0x01806801` | INFO | ONV_APPLIANCE_CABLING_MGMT_PORTS_REDUNDANCY_STATE_OK | Management ports are properly connected to different management switches. | — | — | — |
| `0x01806802` | MINOR | ONV_APPLIANCE_CABLING_MGMT_PORTS_REDUNDANCY_STATE_SAME_TOR_SWITCHES_FOR_PORTS | Management ports are connected to the same management switch %(physical_switch_id). | For high availability, connect the management ports to two management switches. | Management availability may be impacted in case of a management switch failure. | — |

### 网络 ICMP/MTU 连通性族（0x018078）

| event_code | Severity | Alert ID | 消息 | 修复 | 影响 | KB |
|---|---|---|---|---|---|---|
| `0x01807801` | INFO | ONV_ICC_NETWORK_PING_STATUS_OK | Network ICMP connectivity and MTU sizes are consistent. | — | — | — |
| `0x01807802` | **MAJOR** | ONV_ICC_NETWORK_PING_STATUS_UNREACHABLE | Network ICMP connectivity issues with %(count) addresses. | Check cabling and VLAN configuration within the nodes and switches. | Network connectivity may be limited. | 000182008 |
| `0x01807803` | **MAJOR** | ONV_ICC_NETWORK_MTU_ISSUES_MISMATCH_DETECTED | Network MTU size issues with %(count) addresses. | Check the port MTU sizes of switches. | Network connectivity may be limited. | 000182008 |
| `0x01807804` | **MAJOR** | ONV_ICC_NETWORK_PING_MTU_ISSUES | Network ICMP connectivity and MTU size issues with %(count) addresses. | Check cabling, VLAN and MTU configuration. | Network connectivity may be limited. | — |
| `0x01807805` | **MAJOR** | ONV_ICC_INTRACLUSTER_PING_UNREACHABLE | Intra-cluster data network addresses are not reachable via ICMP from %(count) addresses. | Check cabling and VLAN configuration. | Software upgrade on NAS-enabled appliances may fail. | — |
| `0x01807806` | **MAJOR** | ONV_ICC_NETWORK_MTU_CONSISTENCY_ISSUES | Network MTU sizes are not consistent for %(count) addresses. | Check the port MTU sizes of switches. | Network connectivity and performance may be impacted. | — |
| `0x01807807` | **MAJOR** | ONV_ICC_INTRACLUSTER_PING_MTU_ISSUES | Intra-cluster data network addresses are not reachable via ICMP and network MTU sizes are not consistent for %(count) addresses. | Check cabling, VLAN and MTU configuration. | Network connectivity and performance may be impacted. | — |

---

## ⚠️ 已知问题（KB 000197305 补充）

`0x01807A02` / `0x01807A03` 在以下情况可能出现**误报**：

- PowerStoreOS 3.0 起引入 User-Defined Bonds（配合 SDNAS / 文件服务）。
- **FC-only 设备**（无文件服务、未使用系统 bond）升级到 PowerStoreOS 3.0 后可能误报此告警。

处理：

- 若使用文件服务 + 用户定义 bond 或系统 bond：确保 bond 端口正确布线、数据交换机端口 up。
- 若为纯 FC 设备（无文件服务、未用系统 bond）：可**忽略**此告警。
- 可**确认（acknowledge）** 告警 —— 暂时修复，但节点重启后可能复发。
- **升级到 PowerStoreOS 4.3 及以上可解决**该误报。

---

## 🛠 落地建议

- `probe_sample.py` / T009 parser：解析 `base_event_code` 后，按 `event_code`（同一 alert 的 `event_code` 字段或 `base_event_code | 子状态`）查映射表。
- ✅ 已实现（2026-12-19）：`lookup_event_code(base_event_code, event_code)` 支持传入完整 `event_code` 精确匹配；`alerts.py` 优先使用 management 侧权威字段（name/description_l10n/severity）。
- ⚠️ 仅有 `base_event_code`（低字节=0）时族匹配无法区分同族子事件（如 `0x00307400` 可能误判 MAJOR），应尽量使用完整 `event_code`。
- 建议内置一个 `event_code_map`（可从官方参考指南提取）作为离线映射，severity 缺失时回退到 `acknowledged_severity`。
- 对无法命中指南的 code：标注"待核验"，避免静默误判。
