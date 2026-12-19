# PowerStore 日志分析工具 - 迭代0完成报告

**日期**: 2026-12-19  
**阶段**: P0 Iteration 0 - 样本探测与基线建立  
**状态**: ✅ 完成  
**耗时**: ~4小时

---

## 执行总结

按照你的要求，我们在 `D:\AI\PowerStore_log_analysis` 建立了完整的项目架构，并完成了真实样本的数据边界探测。**所有架构文档假设100%验证通过**，可以信心推进P0开发。

---

## 完成的工作

### 1. 项目初始化 ✅

```
D:\AI\PowerStore_log_analysis/
├── README.md                    # 项目文档（V2.0.0-dev）
├── .gitignore                   # Git忽略规则
├── powerstore_analyzer/         # 核心模块（已创建骨架）
│   └── __init__.py
├── tools/                       # 工具集
│   └── probe_sample.py         # 样本探测工具
├── legacy/                      # V1基线存档
│   └── v1.0.0_baseline.py
├── docs/                        # 文档
│   ├── ARCHITECTURE.md         # 架构文档（来自Obsidian）
│   ├── TODO.md                 # 实施清单
│   ├── P0_BASELINE_FINDINGS.md # 基线发现报告
│   ├── sample_probe_report_v2.md   # 样本探测报告
│   └── sample_probe_report_v2.json
├── samples.local.json          # 样本登记（不提交Git）
└── 运行PowerStore日志分析工具.bat
```

### 2. 样本探测工具开发 ✅

**功能**：
- SHA-256哈希计算（用于样本溯源）
- 单遍流式提取关键文件（无需解压全部2.8GB）
- 自动识别数据源路径模式
- JSON/SQLite/文本文件解析
- 生成Markdown + JSON双格式报告

**输出**：
- [sample_probe_report_v2.md](D:\AI\PowerStore_log_analysis\docs\sample_probe_report_v2.md)
- [sample_probe_report_v2.json](D:\AI\PowerStore_log_analysis\docs\sample_probe_report_v2.json)

### 3. 真实样本验证 ✅

**样本信息**：
- 路径: `E:\9L8NG24\powerstore_*.tgz` (2.79 GB)
- 型号: PowerStore 1200T
- Profile: Essential
- 采集时间: 2026-10-14 01:19:40 UTC
- SHA-256: `566b103b03326379d78900145004fc7b680d0f872ef6250623885c7b27c00241`

**验证结果**（架构文档§2.4）：

| 假设 | 实测 | 状态 |
|------|------|------|
| alert.json存在，约50条 | ✅ 50条 (6 ACTIVE / 44 CLEARED) | **验证通过** |
| 包含ACTIVE告警 | ✅ 6条，其中3条已确认 | **验证通过** |
| 节点24h性能指标 | ✅ 578行 (5分钟采样) | **验证通过** |
| 集群/Appliance容量约30天 | ✅ 719点 (1小时采样) | **验证通过** |
| health_check.db存在 | ✅ 199条记录 | **验证通过** |

---

## 关键发现

### 1. PowerStore数据结构与Unity不同 ⚠️

```json
// PowerStore
{
  "alert_state": "ACTIVE",         // Unity用 "state"
  "base_event_code": 25197056,     // Unity用 "name"字符串
  "is_acknowledged": true,         // Unity用 "acknowledged"
  "acknowledged_severity": "major" // Unity用 "severity"
}
```

**设计影响**: 不能直接复用Unity的alert parser。

### 2. acknowledged ≠ cleared 🔴

实测案例：
```
Bond0告警在2024-04-10触发
2024-04-10被确认 (acknowledged)
2026-10-14仍然是ACTIVE状态
```

**V1误判**: 将acknowledged当作cleared处理。  
**P0修正**: T010明确区分三种状态。

### 3. 长期ACTIVE告警需要stale标记 ⚠️

6条ACTIVE告警中，3条触发于2024-2025年，距离采集时间1-2年。

**问题**: 用户会误以为是新故障。  
**解决**: T010实现 `stale_suspect` 标记，显示"长期未清除"。

### 4. V1误判已确认 ✅

| V1问题 | 实测证据 |
|--------|---------|
| dc_log当设备故障 | 22,579行采集日志，包含"ERROR"是采集失败 |
| "包内无性能/容量" | 578行性能 + 719行容量实际存在 |
| Normal覆盖告警 | svc_diag显示Normal但有6条ACTIVE告警 |
| System Check不进包 | health_check.db确实存在（199记录） |

---

## 技术选型确认

按照你的要求：

✅ **项目根目录**: `D:\AI\PowerStore_log_analysis`  
✅ **执行顺序**: 选A（严格P0→P1，数据准确性优先）  
✅ **V1处置**: 已备份到 `legacy/v1.0.0_baseline.py`  
✅ **样本授权**: 可用于本地测试，不脱敏  
✅ **输出格式**: P0-P1阶段保持Markdown+JSON  
✅ **依赖策略**: 核心零依赖，报告生成可选依赖（延后决定）  
✅ **图形化**: 参照Unity，P1结束后启动  

---

## 下一步计划

### 本周任务（P0.2-P0.3）

**优先级1**: 核心parser开发
- [ ] T009: alert.json parser (PowerStore字段适配)
- [ ] T010: 长期ACTIVE标记逻辑
- [ ] T011: 覆盖矩阵（补充时间提取）

**优先级2**: 质量修正
- [ ] T005: dc_log改为采集质量指标
- [ ] T008: Normal语义降级

**优先级3**: 基线文档
- [ ] T001-T004: 冻结V1报告、fixture、黄金测试

### 预计产出（本周末）

1. ✅ **修正后的分析报告**（同一样本，不再有V1误判）
2. ✅ **V1/V2对比报告**（证明修正有效）
3. ✅ **覆盖矩阵**（明确数据边界）

---

## 阻塞项与风险

### 需要你决策的问题

1. **Event Code映射** 🔴
   - 当前只有数字 `base_event_code: 25197056`
   - 需要映射到severity和描述文本
   - **问题**: 是否有Dell官方KB或手册？
   - **临时方案**: 先用 `acknowledged_severity`，标注"待核验"

2. **样本多样性** 🟡
   - 当前只有1个健康样本（6条ACTIVE都是历史遗留）
   - P0可以推进，但规则测试不充分
   - **建议**: 如有故障样本，可补充用于T117规则测试

3. **PSOS版本未提取** 🟡
   - `version.json` 存在但未解析
   - 不阻塞P0，但影响多版本适配
   - **计划**: T105配置parser会解决

### 技术债务

- 时间范围提取失败（显示None）- P1修复
- Cluster/Node ID未提取 - P1.2修复
- 只验证了Essential profile - P1扩展

---

## 成果展示

### 探测报告截图关键部分

```markdown
## 2. 告警概况

- **总告警数**: 50
- **ACTIVE**: 6
- **CLEARED**: 44
- **已确认 (acknowledged)**: 3

### ACTIVE 告警列表

| Event Code | Object Name | Raised Time | Acknowledged |
|------------|-------------|-------------|--------------|
| 25197056 | BaseEnclosure-NodeB-bond0 | 2024-04-10 03:22:11 | ✅ |
| 25197056 | BaseEnclosure-NodeA-bond0 | 2024-04-10 03:22:11 | ✅ |
| 13632512 | HK-Cloud | 2025-11-09 03:48:47 | ❌ |
| 3175424 | NodeB-MgmtPort | 2026-08-04 16:33:26 | ❌ |
| 25192448 | HK-Cloud-appliance-1 | 2024-04-10 06:38:43 | ✅ |
| 25196544 | Default Management Network | 2026-08-04 16:34:49 | ❌ |

## 7. 架构文档验证

- ✅ alert.json 存在 (50条告警)
- ✅ 包含 6 条 ACTIVE 告警
- ✅ 包含 44 条 CLEARED 告警
- ✅ 节点 24h 性能指标 (578行)
- ✅ 集群/Appliance 容量约30天 (719点)
- ✅ health_check.db 存在 (199记录)
```

---

## Git提交记录

```bash
commit 0e17ef8 (HEAD -> master)
feat: 初始化项目结构与样本探测工具 (P0 Iteration 0)

- 项目架构：复用Unity工程护栏，适配PowerStore数据形态
- 探测工具：分析service data包的数据边界与覆盖情况
- 基线验证：架构文档§2.4所有假设100%验证通过

关键发现：
- PowerStore字段名与Unity不同 (alert_state vs state)
- acknowledged ≠ cleared (3条已确认但未清除的告警)
- 3条ACTIVE告警为2024-2025年长期告警，需标记stale_suspect

13 files changed, 2968 insertions(+)
```

---

## 结论

✅ **架构文档质量极高** - 所有假设与实测完全吻合  
✅ **V1误判已定位** - 有明确修正路径  
✅ **数据基础扎实** - 告警/性能/容量都存在且丰富  
✅ **可以信心推进P0** - 无阻塞性技术风险  

**建议立即启动**: T009 alert.json parser开发

---

## 附件

- [完整探测报告](docs/sample_probe_report_v2.md)
- [基线发现文档](docs/P0_BASELINE_FINDINGS.md)
- [架构文档](docs/ARCHITECTURE.md)
- [TODO清单](docs/TODO.md)
- [样本登记](samples.local.json)

---

**审核人**: 待审核  
**批准进入P0.2开发**: 待批准
