# PowerStore Service Data 样本探测报告

**探测时间**: 2026-12-19T04:07:43.712136Z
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

- **总告警数**: 50
- **ACTIVE**: 6
- **CLEARED**: 44
- **已确认 (acknowledged)**: 3

### ACTIVE 告警列表

| Event Code | Object Name | Object ID | Raised Time | Acknowledged |
|------------|-------------|-----------|-------------|--------------|
| 13632512 | HK-Cloud | PS9159b4b74aa3 | 2025-11-09 03:48:47 | ❌ |
| 25197056 | BaseEnclosure-NodeB-bond0 | BOND1 | 2024-04-10 03:22:11 | ✅ |
| 25197056 | BaseEnclosure-NodeA-bond0 | BOND2 | 2024-04-10 03:22:11 | ✅ |
| 3175424 | BaseEnclosure-NodeB-EmbeddedModule-MgmtPort | b4e04ad31d03402da5e395580511d95f | 2026-08-04 16:33:26 | ❌ |
| 25192448 | HK-Cloud-appliance-1 | A1 | 2024-04-10 06:38:43 | ✅ |
| 25196544 | Default Management Network | NW1 | 2026-08-04 16:34:49 | ❌ |

## 3. System Check 历史

- **数据库表**: ['appliance_health_check_table', 'health_check_table', 'component_table']
- **总记录数**: 199
- **表行数**: {'appliance_health_check_table': 1, 'health_check_table': 53, 'component_table': 145}

## 4. 性能指标覆盖

### node_metrics_5min

- **行数**: 578
- **时间范围**: ('2026-10-13T01:15:00', '2026-10-14T01:15:00')


## 5. 容量指标覆盖

### appliance_capacity

- **行数**: 719
- **时间范围**: ('2026-09-14T02:00:00', '2026-10-14T01:00:00')

### cluster_capacity

- **行数**: 719
- **时间范围**: ('2026-09-14T02:00:00', '2026-10-14T01:00:00')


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
| node_metrics_5min | powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data/node_a/config_capture_metrics_data/performance_metrics_by_node_rollup_five_mins.json | json | 1678.3 KB | 578 | 2026-10-13 ~ 2026-10-14 | ✅ |
| appliance_capacity | powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data/node_a/config_capture_metrics_data/space_metrics_by_appliance_rollup_one_hour.json | json | 1324.0 KB | 719 | 2026-09-14 ~ 2026-10-14 | ✅ |
| cluster_capacity | powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data/node_a/config_capture_metrics_data/space_metrics_by_cluster_rollup_one_hour.json | json | 1321.9 KB | 719 | 2026-09-14 ~ 2026-10-14 | ✅ |

## 7. 架构文档验证

与 §2.4 数据边界假设对照：

- ✅ alert.json 存在 (50条告警)
- ✅ 包含 6 条 ACTIVE 告警
- ✅ 包含 44 条 CLEARED 告警
- ✅ 节点 24h 性能指标 (578行)
- ✅ 集群/Appliance 容量约30天 (719点)
- ✅ health_check.db 存在 (199记录)

## 8. 下一步建议

1. ✅ 发现 6 条 ACTIVE 告警，可用于测试

---

**生成工具**: `tools/probe_sample.py`
**数据模型**: V2.0.0-dev (P0)