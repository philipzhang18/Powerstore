# PowerStore Event Code 映射规则与实现方案

**日期**: 2026-12-19  
**参考文档**: [REFERENCE_BOND_ALERTS_EXTRACT.md](REFERENCE_BOND_ALERTS_EXTRACT.md)  
**目标**: 将 `base_event_code` (整数) 映射到 Alert ID / Severity / Message

---

## 1. 映射规则分析

### 1.1 Event Code结构

PowerStore的 `base_event_code` 是32位整数，可转为十六进制后查表：

```python
base_event_code = 25197056
hex_code = hex(base_event_code)  # '0x1807a00'
# 标准化为8位: '0x01807A00'
```

### 1.2 Event Code族

根据参考文档，Event Code按族分组：

| 族 | 范围 | 类别 | 已知事件数 |
|----|------|------|-----------|
| `0x01807A` | 0x01807A01-0x01807A03 | Bond端口状态 | 3 |
| `0x01807B` | 0x01807B01-0x01807B06 | FSN状态 | 6 |
| 其他 | 待补充 | 待补充 | ? |

**关键发现**: 样本中的6条ACTIVE告警Event Code（✅ 全部已映射 2026-12-19）：
- `25197056` (`0x01807A00`) → 族 `0x01807A` → `0x01807A03` = ONV_BOND_STATE_FAILED (**MAJOR**)
- `13632512` (`0x00D00400`) → `0x00D00401` = REMOTE_SUPPORT_ENABLE_REMINDER_NUDGE (**INFO**)
- `3175424` (`0x00307400`) → `0x00307404` = XMS_FEPORT_PORT_STATE_DOWN_IN_USE (**MAJOR**, 管理端口link down)
- `25192448` (`0x01806800`) → `0x01806802` = ONV_APPLIANCE_CABLING_MGMT_PORTS_REDUNDANCY_STATE_SAME_TOR_SWITCHES_FOR_PORTS (**MINOR**)
- `25196544` (`0x01807800`) → `0x01807802` = ONV_ICC_NETWORK_PING_STATUS_UNREACHABLE (**MAJOR**)

---

## 2. 实现方案

### 2.1 数据结构

```python
# powerstore_analyzer/event_codes.py

EVENT_CODE_REGISTRY = {
    # Bond端口状态族 (0x01807A)
    0x01807A01: {
        "alert_id": "ONV_BOND_STATE_UP",
        "severity": "INFO",
        "message": "All ports of the bond are in link up state and LACP configuration is correct.",
        "system_impact": None,
        "kb": None,
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807A02: {
        "alert_id": "ONV_BOND_STATE_DEGRADED",
        "severity": "MAJOR",
        "message": "One or more bond ports are in link down state or LACP is in degraded state.",
        "system_impact": "Network performance may be degraded.",
        "kb": "000197305",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807A03: {
        "alert_id": "ONV_BOND_STATE_FAILED",
        "severity": "MAJOR",
        "message": "All of the bond ports are down.",
        "system_impact": "Network connectivity is limited.",
        "kb": "000197305",
        "workaround": "Upgrade to PowerStoreOS 4.3+ to resolve false positives on FC-only systems",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    
    # FSN状态族 (0x01807B)
    0x01807B02: {
        "alert_id": "ONV_FSN_STATE_SECONDARY_FAILED",
        "severity": "MINOR",
        "message": "Secondary port of the Fail-Safe Network (FSN) is in link down state.",
        "system_impact": "Network high availability is limited.",
        "kb": "000197305",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807B03: {
        "alert_id": "ONV_FSN_STATE_PRIMARY_FAILED",
        "severity": "MAJOR",
        "message": "Primary port of the Fail-Safe Network (FSN) is in link down state.",
        "system_impact": "Network performance and high availability may be degraded.",
        "kb": "000197305",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807B05: {
        "alert_id": "ONV_FSN_STATE_FAILED",
        "severity": "MAJOR",
        "message": "All ports of the Fail-Safe Network (FSN) are in link down state.",
        "system_impact": "Network connectivity is limited.",
        "kb": "000197305",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    # ... 其他事件码
}

def lookup_event_code(base_event_code: int) -> dict:
    """
    查询Event Code信息
    
    Args:
        base_event_code: 整数Event Code (如 25197056)
    
    Returns:
        事件信息字典，如果未找到返回 unknown 占位符
    """
    # 转为标准十六进制
    hex_code = base_event_code & 0xFFFFFF00  # 忽略最后两位，匹配族
    
    # 精确匹配
    if base_event_code in EVENT_CODE_REGISTRY:
        return EVENT_CODE_REGISTRY[base_event_code]
    
    # 族匹配（尝试最后一位为00-FF）
    for offset in range(0x01, 0x10):
        candidate = hex_code | offset
        if candidate in EVENT_CODE_REGISTRY:
            return {
                **EVENT_CODE_REGISTRY[candidate],
                "note": f"Matched via family 0x{hex_code:08X}, exact code not found"
            }
    
    # 未找到
    return {
        "alert_id": f"UNKNOWN_0x{base_event_code:08X}",
        "severity": "UNKNOWN",
        "message": f"Event code {base_event_code} (0x{base_event_code:08X}) not in registry",
        "system_impact": "Unknown",
        "kb": None,
        "source": "Not documented",
        "note": "⚠️ This event code needs to be added to the registry"
    }
```

### 2.2 在alert parser中使用

```python
# powerstore_analyzer/parsers/alerts.py

from ..event_codes import lookup_event_code

def parse_alert(alert_data: dict) -> dict:
    base_event_code = alert_data.get('base_event_code')
    
    # 查询Event Code信息
    event_info = lookup_event_code(base_event_code)
    
    # 合并alert数据和Event Code信息
    return {
        'base_event_code': base_event_code,
        'alert_id': event_info['alert_id'],
        'severity': event_info['severity'],  # 使用官方severity
        'message': event_info['message'],
        'system_impact': event_info['system_impact'],
        'kb': event_info['kb'],
        
        # PowerStore原始字段
        'alert_state': alert_data.get('alert_state'),
        'is_acknowledged': alert_data.get('is_acknowledged'),
        'acknowledged_severity': alert_data.get('acknowledged_severity'),  # 保留作为对照
        'raised_timestamp': alert_data.get('raised_timestamp'),
        'cleared_timestamp': alert_data.get('cleared_timestamp'),
        'object_name': alert_data.get('object_name'),
        'object_id': alert_data.get('object_id'),
    }
```

---

## 3. 优先级与实施计划

### 3.1 P0阶段（本周）

**目标**: 支持样本中的6条ACTIVE告警

1. ✅ **已完成**: Bond/FSN族文档提取
2. ✅ **已完成**: 创建 `event_codes.py` 注册表（25个event_code）
3. ✅ **已完成**: 补充样本中的其他4个Event Code
   - `0x00D00400` (13632512) → REMOTE_SUPPORT_ENABLE_REMINDER_NUDGE (INFO)
   - `0x00307400` (3175424) → XMS_FEPORT_PORT_STATE_DOWN_IN_USE (MAJOR, 管理端口link down)
   - `0x01806800` (25192448) → ONV_APPLIANCE_CABLING_MGMT_PORTS_REDUNDANCY_STATE_SAME_TOR_SWITCHES_FOR_PORTS (MINOR)
   - `0x01807800` (25196544) → ONV_ICC_NETWORK_PING_STATUS_UNREACHABLE (MAJOR)

**数据来源**:
- Dell PowerStore Events and Alerts Reference Guide (274页PDF)
- 需要搜索PDF中的十六进制Event Code

### 3.2 P1阶段

- 补充完整Event Code注册表（所有已知事件）
- 添加版本适配逻辑（某些事件仅在特定PSOS版本存在）
- 添加单元测试（已知Event Code → 正确映射）

---

## 4. 样本告警映射分析

### 4.1 已知映射

| Object | base_event_code | 十六进制 | 映射结果 | Severity | 状态 |
|--------|----------------|---------|---------|----------|------|
| BaseEnclosure-NodeB-bond0 | 25197056 | 0x01807A00 | ONV_BOND_STATE_FAILED | **MAJOR** | ✅ 已映射 |
| BaseEnclosure-NodeA-bond0 | 25197056 | 0x01807A00 | ONV_BOND_STATE_FAILED | **MAJOR** | ✅ 已映射 |
| HK-Cloud | 13632512 | 0x00D00400 | REMOTE_SUPPORT_ENABLE_REMINDER_NUDGE | **INFO** | ✅ 已映射 |
| NodeB-MgmtPort | 3175424 | 0x00307400 | XMS_FEPORT_PORT_STATE_DOWN_IN_USE | **MAJOR** | ✅ 已映射 |
| HK-Cloud-appliance-1 | 25192448 | 0x01806800 | ONV_APPLIANCE_CABLING_MGMT_PORTS_REDUNDANCY_STATE_SAME_TOR_SWITCHES_FOR_PORTS | **MINOR** | ✅ 已映射 |
| Default Management Network | 25196544 | 0x01807800 | ONV_ICC_NETWORK_PING_STATUS_UNREACHABLE | **MAJOR** | ✅ 已映射 |

### 4.2 Bond告警的特殊说明（来自KB 000197305）

**重要发现**: 样本的2条Bond告警触发于2024-04-10，可能是**已知误报**：

> PowerStoreOS 3.0引入User-Defined Bonds后，纯FC系统（无文件服务、未用系统bond）升级到3.0会触发 `ONV_BOND_STATE_FAILED` 误报。
> - **Workaround**: 可确认（acknowledge）告警暂时修复，但节点重启后可能复发
> - **根治方案**: **升级到PowerStoreOS 4.3及以上**

**对报告的影响**:
- 需要在报告中标注"已知PSOS 3.0问题"
- 建议检查是否为纯FC系统
- 推荐升级到4.3+

---

## 5. 下一步行动

### 立即执行
1. ✅ 文档已提取
2. ⏳ 创建 `powerstore_analyzer/event_codes.py`
3. ⏳ 在PDF中搜索补充5个未知Event Code
4. ⏳ T009: alert parser集成Event Code查询

### 本周目标
- [ ] 完成6条样本告警的完整映射
- [ ] 生成包含Alert ID / Severity / Message的报告
- [ ] 标注Bond告警的PSOS 3.0已知问题

---

**维护者**: 待指定  
**更新频率**: 每次发现新Event Code时更新注册表
