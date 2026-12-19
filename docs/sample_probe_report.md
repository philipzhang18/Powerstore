# PowerStore Service Data 样本探测报告

**探测时间**: 2026-12-19T03:05:47.849112Z
**样本路径**: `E:\9L8NG24\powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data.tgz`
**SHA-256**: `566b103b03326379d78900145004fc7b680d0f872ef6250623885c7b27c00241`
**包大小**: 2.79 GB
**归档成员数**: 11942

## 1. 集群拓扑

- **Cluster ID**: N/A
- **Appliances**: N/A
- **Nodes**: N/A
- **PSOS版本**: 待提取
- **Profile**: 待提取

## 2. 告警概况

- **总告警数**: 0
- **按状态**: {}
- **按严重度**: {}

### ACTIVE 告警列表

| Name | Severity | Resource Type | Raised Time |
|------|----------|---------------|-------------|

## 3. System Check 历史

- **数据库表**: ['appliance_health_check_table', 'health_check_table', 'component_table']
- **总记录数**: 199
- **表行数**: {'appliance_health_check_table': 1, 'health_check_table': 53, 'component_table': 145}

## 4. 性能指标覆盖

### node_metrics_5min

- **行数**: 578
- **时间范围**: None


## 5. 容量指标覆盖

### appliance_capacity

- **行数**: 719
- **时间范围**: None

### cluster_capacity

- **行数**: 719
- **时间范围**: None


## 6. 文件清单

| Key | Path | Type | Size | Rows | Time Range | Status |
|-----|------|------|------|------|------------|--------|
| dc_log | powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data/dc_log.log | txt | 4909.8 KB | 22579 | N/A | ✅ |
| inventory | powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data/inventory.json | json | 770.6 KB | 1 | N/A | ✅ |
| version | powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data/version.json | json | 0.5 KB | 1 | N/A | ✅ |
| health_check | powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data/node_b/cyc_var/cyc_service/database/health_check.db | db | 140.0 KB | 199 | N/A | ✅ |
| svc_diag_battery | powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data/node_a/command_output/svc_diag_list_--battery_--sub_option_raw.txt | txt | 9.0 KB | 56 | N/A | ✅ |
| svc_diag_basic | powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data/node_a/command_output/svc_diag_list_--basic.txt | txt | 2.4 KB | 105 | N/A | ✅ |
| alerts | powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data/node_a/config_capture_management_internal_data/alert.json | json | 40.4 KB | 50 | N/A | ✅ |
| node_metrics_5min | powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data/node_a/config_capture_metrics_data/performance_metrics_by_node_rollup_five_mins.json | json | 1678.3 KB | 578 | N/A | ✅ |
| appliance_capacity | powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data/node_a/config_capture_metrics_data/space_metrics_by_appliance_rollup_one_hour.json | json | 1324.0 KB | 719 | N/A | ✅ |
| cluster_capacity | powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data/node_a/config_capture_metrics_data/space_metrics_by_cluster_rollup_one_hour.json | json | 1321.9 KB | 719 | N/A | ✅ |

## 7. 架构文档验证

与 §2.4 数据边界假设对照：

- ✅ alert.json 存在
- ❌ 包含 ACTIVE 告警
- ✅ 节点 24h 性能指标
- ✅ 集群/Appliance 容量约30天
- ✅ health_check.db 存在

## 8. 下一步建议

1. ℹ️ 该样本无告警，建议补充有故障的样本用于测试规则引擎

---

**生成工具**: `tools/probe_sample.py`
**数据模型**: V2.0.0-dev (P0)