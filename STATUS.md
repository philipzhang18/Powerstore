# PowerStore 日志分析工具 V2 - 项目状态看板

**更新时间**: 2026-12-19 11:17 UTC  
**当前阶段**: P0 Iteration 0 → P0.2 (准备启动)  
**Git Commit**: 4ee9358

---

## 🎯 里程碑进度

```
[████████████░░░░░░░░░░░░░░░░░░░░] P0 - 消除误判 (40% - 探测完成)
[░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░] P1 - 完整数据覆盖 (0%)
[░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░] P2 - 深度关联 (0%)
```

---

## ✅ 已完成 (Iteration 0)

### 项目初始化
- ✅ 在 `D:\AI\PowerStore_log_analysis` 建立项目结构
- ✅ 迁移V1基线到 `legacy/v1.0.0_baseline.py`
- ✅ 复制架构文档和TODO清单
- ✅ 配置Git仓库和.gitignore

### 样本探测工具
- ✅ 开发 `tools/probe_sample.py` (570行)
- ✅ SHA-256哈希计算
- ✅ 单遍流式提取（2.8GB → 关键文件）
- ✅ JSON/SQLite/文本解析
- ✅ 生成Markdown+JSON报告

### 真实样本验证
- ✅ 分析 PowerStore 1200T Essential 样本
- ✅ 验证架构文档§2.4所有假设 (6/6通过)
- ✅ 发现50条告警 (6 ACTIVE / 44 CLEARED)
- ✅ 确认578行性能指标 + 719行容量指标
- ✅ 验证health_check.db存在 (199记录)

### 关键发现
- ✅ PowerStore字段名与Unity不同 (alert_state vs state)
- ✅ acknowledged ≠ cleared (3条已确认但未清除)
- ✅ 3条ACTIVE告警为2024-2025年长期告警
- ✅ 确认V1的4个误判问题

### 文档输出
- ✅ [ITERATION_0_SUMMARY.md](docs/ITERATION_0_SUMMARY.md) - 完成报告
- ✅ [P0_BASELINE_FINDINGS.md](docs/P0_BASELINE_FINDINGS.md) - 基线发现
- ✅ [sample_probe_report_v2.md](docs/sample_probe_report_v2.md) - 探测报告
- ✅ samples.local.json - 样本登记

---

## 🔄 进行中 (无)

当前无进行中任务，等待批准启动P0.2。

---

## 📋 下一步 (P0.2 - 本周)

### 高优先级 (H)
- [ ] **T009** - alert.json parser (PowerStore字段适配)
  - 解析 alert_state / base_event_code / is_acknowledged
  - 区分 ACTIVE / CLEARED / acknowledged
  - 输出规范化 Evidence 模型
  
- [ ] **T010** - 长期ACTIVE告警标记
  - 计算 raised_timestamp 距离采集时间
  - 标记 active / stale_suspect / needs_verification
  - 显示"首次触发于2024-04-10，距今XX天"

- [ ] **T011** - 覆盖矩阵生成
  - 修复时间范围提取（当前显示None）
  - 显示"2026-10-13 01:15 ~ 10-14 01:15 UTC"
  - 明确标注缺失数据和原因

### 中优先级 (M)
- [ ] **T005** - dc_log改为采集质量
  - 从"设备风险"规则移除
  - 输出"采集失败53项"质量指标
  
- [ ] **T008** - Normal语义降级
  - "svc_diag --basic: Normal"
  - 不作为全局健康结论

### 低优先级 (L)
- [ ] **T001-T004** - 基线与fixture
  - 冻结V1报告作为对照
  - 创建脱敏fixture
  - 建立黄金测试

---

## 🚫 阻塞项

### 已解决 ✅
1. **Event Code映射** ✅ 已解决 (2026-12-19)
   - 解决方案: Dell官方文档已提取到 `docs/REFERENCE_BOND_ALERTS_EXTRACT.md`
   - 映射规则: `base_event_code` (整数) → 十六进制 → 查表
   - 示例: `25197056` = `0x01807A00` → 族 `0x01807A` → `0x01807A03` = **ONV_BOND_STATE_FAILED / MAJOR**
   - 已覆盖: Bond (0x01807A01-03) + FSN (0x01807B01-06)
   - ✅ 已补充: 另外4个未知Event Code（2026-12-19）
     - `0x00D00400` → `0x00D00401` = REMOTE_SUPPORT_ENABLE_REMINDER_NUDGE (INFO)
     - `0x00307400` → `0x00307404` = XMS_FEPORT_PORT_STATE_DOWN_IN_USE (**MAJOR**)
       - ACTIVE 告警 = 管理端口 link down（同族另有 CLEARED 的 0x00307401 INFO）
     - `0x01806800` → `0x01806802` = ONV_APPLIANCE_CABLING_MGMT_PORTS_REDUNDANCY_STATE_SAME_TOR_SWITCHES_FOR_PORTS (MINOR)
     - `0x01807800` → `0x01807802` = ONV_ICC_NETWORK_PING_STATUS_UNREACHABLE (MAJOR)
   - ⚠️ 族匹配局限: 仅有 base_event_code 时无法区分同族子事件，建议优先用完整 event_code 精确匹配

### 需要决策
1. **Event Code映射** ✅ 已解决
   - 结论: `25197056` = `0x01807A00` → `0x01807A03` = `ONV_BOND_STATE_FAILED`
     - Severity: **Major** | 描述: "All of the bond ports are down."
   - 来源: Dell PowerStore Events and Alerts Reference Guide (Rev A08, Feb 2025) + KB 000197305
   - 详见: [docs/EVENT_CODE_MAPPING.md](docs/EVENT_CODE_MAPPING.md)
   - 方法学: `base_event_code = event_code & 0xFFFFFF00`（低字节清零，16样本验证通过）
   
2. **样本多样性** 🟡
   - 当前: 1个健康样本（6条ACTIVE都是历史遗留）
   - 影响: 规则测试覆盖不足
   - 方案: 如有故障样本可补充

### 技术债务
- 🟡 时间范围提取失败 - P1修复
- 🟡 Cluster/Node ID未提取 - P1.2修复
- 🟡 只验证Essential profile - P1扩展

---

## 📊 质量指标

| 指标 | 目标 | 当前 | 状态 |
|------|------|------|------|
| 架构假设验证率 | 100% | 100% (6/6) | ✅ |
| 样本覆盖数 | ≥1 (P0) | 1 | ✅ |
| Git提交 | >0 | 2 | ✅ |
| 文档完整性 | 100% | 100% | ✅ |
| 单元测试覆盖 | >0 (P0.4) | 0 | ⏳ |

---

## 📁 项目结构

```
D:\AI\PowerStore_log_analysis/
├── 📄 README.md                 # 项目主文档
├── 📄 .gitignore               # Git忽略规则
├── 📁 powerstore_analyzer/     # 核心模块（骨架）
│   └── __init__.py
├── 📁 tools/                   # 工具集
│   └── probe_sample.py        # ✅ 样本探测工具
├── 📁 legacy/                  # V1基线
│   └── v1.0.0_baseline.py     # ✅ V1备份
├── 📁 docs/                    # 文档
│   ├── ARCHITECTURE.md        # ✅ 架构设计
│   ├── TODO.md                # ✅ 实施清单
│   ├── ITERATION_0_SUMMARY.md # ✅ 迭代0总结
│   ├── P0_BASELINE_FINDINGS.md # ✅ 基线发现
│   ├── EVENT_CODE_MAPPING.md   # ✅ Event Code映射（官方来源+方法学）
│   ├── REFERENCE_BOND_ALERTS_EXTRACT.md # ✅ Bond/FSN告警报错内容摘录（含链接来源）
│   └── sample_probe_*.{md,json} # ✅ 探测报告
├── 📁 tests/ (未创建)
├── 📁 rules/ (未创建)
├── 📄 samples.local.json       # ✅ 样本登记（不提交）
└── 📄 运行PowerStore日志分析工具.bat
```

---

## 🎓 经验教训

### 做得好的
1. ✅ **架构文档质量高** - 所有假设与实测吻合，前期调研扎实
2. ✅ **探测工具先行** - 避免盲目开发parser，数据驱动设计
3. ✅ **实事求是** - 不回避V1问题，明确修正路径

### 需要改进
1. ✅ Event Code映射已解决（官方参考指南 Rev A08 + KB 000197305），方法学记录在 [docs/EVENT_CODE_MAPPING.md](docs/EVENT_CODE_MAPPING.md)
2. ⚠️ 时间范围提取失败，说明探测工具还需要增强

---

## 📞 联系与沟通

**待用户确认**:
1. Event Code映射已确认，是否采纳并集成到 T009 parser？
2. 是否有更多样本可用于测试？
3. 批准启动P0.2开发？

---

**更新时间**: 2026-12-19 03:39 UTC  
**工具版本**: V2.0.0-dev (P0 Iteration 0)
