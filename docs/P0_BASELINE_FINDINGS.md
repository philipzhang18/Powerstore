# P0 基线发现与验证结果

**日期**: 2026-12-19  
**样本**: PowerStore 1200T (9L8NG24), PSOS未提取, Essential Profile  
**采集时间**: 2026-10-14 01:19:40 UTC  
**样本SHA-256**: `566b103b03326379d78900145004fc7b680d0f872ef6250623885c7b27c00241`

---

## 1. 架构文档验证结果

**所有假设100%验证通过** ✅

| 架构文档 §2.4 假设 | 实测结果 | 状态 |
|-------------------|---------|------|
| alert.json 存在，50条告警 | ✅ 50条 (6 ACTIVE / 44 CLEARED) | **验证通过** |
| 包含 ACTIVE 告警 | ✅ 6条ACTIVE，其中3条已确认 | **验证通过** |
| 节点 24h 性能指标 | ✅ 578行 (5分钟采样) | **验证通过** |
| 集群/Appliance 容量约30天 | ✅ 719点 (1小时采样) | **验证通过** |
| health_check.db 存在 | ✅ 199条记录 (3张表) | **验证通过** |

---

## 2. 关键发现

### 2.1 告警数据结构（与Unity不同）

PowerStore 使用不同的字段名：
- `alert_state` (不是 `state`)：ACTIVE / CLEARED
- `base_event_code` (不是 `name`)：数字事件代码
- `is_acknowledged` + `acknowledged_severity`：确认状态
- **关键区别**：`acknowledged ≠ cleared`

**实测案例**：
```json
{
  "base_event_code": 25197056,
  "object_name": "BaseEnclosure-NodeB-bond0",
  "alert_state": "ACTIVE",
  "is_acknowledged": true,
  "acknowledged_severity": "major",
  "raised_timestamp": "2024-04-10 03:22:11.946154+00:00",
  "cleared_timestamp": null
}
```

### 2.2 长期ACTIVE告警（P0.3 T010 需处理）

6条ACTIVE告警中，**3条触发于2024-2025年**：
- Event 25197056 (NodeA/B bond0): 2024-04-10 触发，已确认但未清除
- Event 25192448 (Appliance): 2024-04-10 触发
- Event 13632512 (Cluster): 2025-11-09 触发

**设计影响**：需实现 `stale_suspect` 标记，不能将陈旧ACTIVE当作新故障。

### 2.3 双路径alert.json

发现两个alert.json：
- `config_capture_management_data/alert.json` (40.4 KB)
- `config_capture_management_internal_data/alert.json` (41.4 KB, **50条**)

**决策**：使用 `internal_data` 版本（包含完整50条）。

### 2.4 时间范围解析缺失

探测工具未能从metrics/capacity JSON提取时间范围（显示为 `None`）。

**原因分析**：
- 时间字段名需要实际读取JSON schema确定
- 可能使用 `timestamp` / `sample_time` / `collection_time`

**P0.3任务**：增强时间范围探测。

---

## 3. V1误判确认

通过探测工具验证V1存在的问题：

| V1 问题 | 实测证据 | P0 修正任务 |
|---------|---------|-----------|
| dc_log当设备故障 | ✅ dc_log.log 22,579行采集日志 | T005: 改为采集质量 |
| 未解析alert.json | ✅ 50条告警完全未使用 | T009: 新增parser |
| "包无性能/容量" | ✅ 578行性能 + 719行容量 | T011: 覆盖矩阵 |
| Normal覆盖告警 | ✅ svc_diag显示Normal但有6条ACTIVE | T008: 语义降级 |
| System Check不进包 | ✅ health_check.db存在（199记录） | T108: 历史HC parser |

---

## 4. 数据覆盖矩阵

### 4.1 已确认存在的数据源

| 数据源 | 路径 | 行数/记录数 | 覆盖窗口 | 状态 |
|--------|------|------------|---------|------|
| 告警 | alert.json | 50 | 历史+当前 | ✅ 已验证 |
| 诊断 | svc_diag_list_--basic/--battery | 105+56 | 采集时点 | ✅ 已验证 |
| 性能-节点 | performance_metrics_by_node_*.json | 578 | ~24h (5min) | ✅ 已验证 |
| 容量-集群 | space_metrics_by_cluster_*.json | 719 | ~30天 (1h) | ✅ 已验证 |
| 容量-Appliance | space_metrics_by_appliance_*.json | 719 | ~30天 (1h) | ✅ 已验证 |
| System Check | health_check.db | 199 | 历史运行 | ✅ 已验证 |
| 采集日志 | dc_log / dc_log_peer | 22,579 | 采集过程 | ✅ 已验证 |
| 配置 | inventory.json | 1 | 采集时点 | ✅ 已验证 |

### 4.2 待探测的数据源（P1）

- 配置详细JSON (appliance/node/volume/host/hardware)
- Journal 日志（已确认存在但未解析）
- IPMI/SEL
- dmesg
- pmcli输出

---

## 5. P0实施优先级调整

基于探测结果，调整TODO优先级：

### 高优先级（本周完成）
1. **T009 alert.json parser** - 数据已验证，直接开发
2. **T010 长期ACTIVE标记** - 实测有3条陈旧告警
3. **T011 覆盖矩阵** - 框架已验证，补充时间提取
4. **T005 dc_log质量** - 避免V1误报

### 中优先级（下周）
5. **T008 Normal语义** - 文案修正
6. **T012 容错隔离** - 工程护栏
7. **T001-T004 基线** - 文档与fixture

### 可延后（P1）
- T013-T016 安全基线（无紧急风险）
- T108 health_check parser（数据确认但不阻塞报告）

---

## 6. 技术债务与风险

### 6.1 时间范围提取失败
**风险等级**: 中  
**影响**: 无法显示"2026-10-13 ~ 10-14"，只能显示"578个点"  
**缓解**: P0先显示行数，P1补时间解析

### 6.2 Cluster/Appliance/Node ID未提取
**风险等级**: 低  
**影响**: 探测报告显示"N/A"  
**原因**: inventory.json结构需要仔细解析  
**缓解**: P1.2 (T105-T106) 配置parser会解决

### 6.3 只有一个样本
**风险等级**: 高  
**影响**: 规则只在单一配置测试  
**缓解**: P0.4 (T004) 建立样本矩阵需求

---

## 7. 下一步行动

### 立即执行（今天）
- [x] 样本探测完成
- [x] 验证架构假设
- [ ] 创建基线Git提交
- [ ] 开始T009: alert.json parser

### 本周目标
- [ ] 完成P0.1-P0.3 (T001-T012)
- [ ] 生成第一份修正后的分析报告
- [ ] 与V1报告对比验证

### 阻塞项
- **样本多样性**: 需要补充有故障的样本（当前6条ACTIVE但都是历史遗留）
- **Event Code映射**: base_event_code需要映射到severity和描述（Dell KB或手册）

---

## 8. 结论

**架构文档质量极高** - 所有数据边界假设与实测完全吻合，证明前期调研扎实。

**P0方向正确** - 告警、性能、容量数据确实存在且丰富，V1确实存在严重误判。

**可以信心推进** - 数据基础已验证，可直接进入parser开发阶段。

---

**审核**: 待用户确认  
**批准进入P0开发**: 待批准
