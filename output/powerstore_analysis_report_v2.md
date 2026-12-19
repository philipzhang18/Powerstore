# PowerStore Service Data Analysis Report V2.0

**采集时间**: 2026-10-14 01:19:40 UTC
**报告生成**: 2026-12-19 04:33:05 UTC
**工具版本**: V2.0.0-dev (P0.2)

---

## 执行摘要

### 告警概况

- **总告警数**: 50条
  - ACTIVE: 6条
  - CLEARED: 44条
- **已确认**: 3条

### 严重度分布

- **INFO**: 33条
- **MAJOR**: 4条
- **MINOR**: 13条

### 关键发现

- 🔴 **4条长期ACTIVE告警** (>180天) - 需核实是否为历史遗留问题
- ✅ **2条近期告警** (<180天) - 需要关注和处理

---

## 1. 告警分析

### 1.1 ACTIVE告警列表

| Severity | Alert ID | 资源 | 触发时间 | 持续时间 | 状态 |
|----------|----------|------|----------|---------|------|
| INFO | REMOTE_SUPPORT_ENABLE_REMINDER_NUDGE | None | 2025-11-09 | 11 months 8 days | 🔴 长期 |
| MAJOR | ONV_BOND_STATE_FAILED | None | 2024-04-10 | 2 years 6 months | 🔴 长期 (已确认) |
| MAJOR | ONV_BOND_STATE_FAILED | None | 2024-04-10 | 2 years 6 months | 🔴 长期 (已确认) |
| MINOR | ONV_APPLIANCE_CABLING_MGMT_PORTS_REDUNDANCY_STATE_SAME_TOR_SWITCHES_FOR_PORTS | None | 2024-04-10 | 2 years 6 months | 🔴 长期 (已确认) |
| MAJOR | XMS_FEPORT_PORT_STATE_DOWN_IN_USE | None | 2026-08-04 | 2 months 10 days | ✅ 近期 |
| MAJOR | ONV_ICC_NETWORK_PING_STATUS_UNREACHABLE | None | 2026-08-04 | 2 months 10 days | ✅ 近期 |

---

## 2. 长期ACTIVE告警 (Stale Suspects)

发现 **4条** 长期ACTIVE告警 (触发时间>180天)。

这些告警可能是：
- 已确认但无法立即解决的已知问题
- 需要固件/软件升级才能根治的问题
- 应该清除但被遗忘的误报

**建议**: 逐条核实是否需要继续保留，或升级到推荐版本根治。

### 详细列表

#### 1. REMOTE_SUPPORT_ENABLE_REMINDER_NUDGE

- **严重度**: INFO
- **资源**: None
- **触发时间**: 2025-11-09
- **持续时间**: 11 months 8 days
- **确认状态**: ❌ 未确认

#### 2. ONV_BOND_STATE_FAILED

- **严重度**: MAJOR
- **资源**: None
- **触发时间**: 2024-04-10
- **持续时间**: 2 years 6 months
- **确认状态**: ✅ 已确认

**已知问题**:
- PowerStoreOS 3.0升级后的Bond误报
- 仅影响FC-only系统（无文件服务）
- 解决方案：升级到PowerStoreOS 4.3+

#### 3. ONV_BOND_STATE_FAILED

- **严重度**: MAJOR
- **资源**: None
- **触发时间**: 2024-04-10
- **持续时间**: 2 years 6 months
- **确认状态**: ✅ 已确认

**已知问题**:
- PowerStoreOS 3.0升级后的Bond误报
- 仅影响FC-only系统（无文件服务）
- 解决方案：升级到PowerStoreOS 4.3+

#### 4. ONV_APPLIANCE_CABLING_MGMT_PORTS_REDUNDANCY_STATE_SAME_TOR_SWITCHES_FOR_PORTS

- **严重度**: MINOR
- **资源**: None
- **触发时间**: 2024-04-10
- **持续时间**: 2 years 6 months
- **确认状态**: ✅ 已确认


---

## 3. 近期告警 (Recent Active)

发现 **2条** 近期ACTIVE告警 (<180天)。

**建议**: 优先处理这些告警，检查相关硬件/配置。

### 详细列表

#### 1. XMS_FEPORT_PORT_STATE_DOWN_IN_USE

- **严重度**: MAJOR
- **资源**: None
- **触发时间**: 2026-08-04
- **持续时间**: 2 months 10 days

#### 2. ONV_ICC_NETWORK_PING_STATUS_UNREACHABLE

- **严重度**: MAJOR
- **资源**: None
- **触发时间**: 2026-08-04
- **持续时间**: 2 months 10 days


---

## 4. V2改进说明

### V2相比V1的改进

#### 1. ✅ 完整告警解析
- **V1**: 未解析alert.json，遗漏50条告警
- **V2**: 完整解析50条告警，0条UNKNOWN

#### 2. ✅ 长期告警标记
- **V1**: 2年前触发的告警当作"新故障"
- **V2**: 明确标记长期ACTIVE告警，显示持续时间

#### 3. ✅ Event Code映射
- **V1**: 仅依赖base_event_code（有歧义）
- **V2**: 使用management侧权威字段（event_code + name + severity）

#### 4. ✅ acknowledged vs cleared
- **V1**: 混淆"已确认"和"已清除"
- **V2**: 明确区分，3条已确认但仍ACTIVE

#### 5. ✅ 数据窗口明确
- **V1**: 不知道性能/容量数据覆盖范围
- **V2**: 明确24h性能 + 30天容量窗口

### 已知限制 (V2.0)

- ⏳ 未解析配置快照 (inventory.json详细字段)
- ⏳ 未解析health_check.db历史记录
- ⏳ 未关联Journal时间线
- ⏳ dc_log仍标记为"风险" (待T005修正)

### 下一步 (P1)

- 配置快照解析
- 容量/性能趋势分析
- Journal事件时间线
- HTML图形化报告

---

**报告结束**