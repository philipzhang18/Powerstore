# PowerStore Service Data Analysis Platform

Dell PowerStore service data 离线分析平台，对标 Unity 日志分析工具的工程护栏，适应 PowerStore 集群/微服务数据形态。

## 项目状态

- **当前版本**：V2.0.0-dev (P0 阶段)
- **V1 基线**：已迁移至 `legacy/v1.0.0_baseline.py`
- **架构文档**：`docs/ARCHITECTURE.md`
- **实施清单**：`docs/TODO.md`

## 快速开始

### 双击运行（Windows）

```bash
运行PowerStore日志分析工具.bat
```

### 命令行

```bash
python -m powerstore_analyzer analyze -i <service-data.tgz> -o <output_dir>
```

## V2 核心改进（相比V1）

### P0 - 消除误判
- ✅ `dc_log` 不再误报为设备故障（改为采集质量指标）
- ✅ 解析 `alert.json`，区分 ACTIVE/CLEARED/acknowledged
- ✅ `svc_diag --basic: Normal` 不覆盖其他证据
- ✅ 生成覆盖矩阵，明确数据边界与缺口
- ✅ System Check 历史标注时间，不伪装为本次运行

### P1 - 完整数据覆盖（进行中）
- 🔄 配置快照（appliance/node/volume/host/hardware）
- 🔄 容量时序（约30天，physical/logical/DR/ER）
- 🔄 性能指标（节点24h，5min采样）
- 🔄 统一 Evidence/Finding 模型
- 🔄 新12节报告结构

### P2 - 深度关联（计划中）
- ⏳ Journal 时间线
- ⏳ 多包对比
- ⏳ KB规则库
- ⏳ HTML/Word报告

## 架构设计原则

1. **数据准确性优先**：不让UI先行掩盖解析缺口
2. **证据溯源**：每个结论可回指原文件/字段/时间
3. **版本适配**：样本驱动验证，不虚构兼容承诺
4. **安全边界**：只读包、路径防护、不执行包内程序
5. **工程护栏**：独立异常隔离、缺失数据不等于OK、黄金回归测试

## 目录结构

```
PowerStore_log_analysis/
├── powerstore_analyzer/       # 核心分析模块
│   ├── cli.py                 # 命令行入口
│   ├── ingest.py              # 归档识别与流式抽取
│   ├── sources.py             # 路径发现与覆盖矩阵
│   ├── models.py              # Evidence/Finding/DataGap
│   ├── parsers/               # 各数据源解析器
│   │   ├── alerts.py
│   │   ├── diagnostics.py
│   │   ├── hardware.py
│   │   ├── metrics.py
│   │   └── health_check.py
│   ├── correlate.py           # 时间线与资源关联
│   ├── rules.py               # 规则引擎
│   ├── report.py              # Markdown/JSON 渲染
│   └── schema.py              # 数据模型版本
├── rules/                     # 规则库（版本化）
├── tests/                     # 单元测试与fixture
│   ├── fixtures/              # 脱敏小样本
│   ├── expected/              # 黄金结果
│   └── test_*.py
├── docs/                      # 架构与实施文档
├── legacy/                    # V1 基线存档
├── 运行PowerStore日志分析工具.bat
└── samples.local.json         # 本地样本登记（不提交Git）
```

## 验收标准（V2.0）

- [ ] 现有样本不再出现"dc_log ERROR → 阵列风险"
- [ ] 报告列出 6 ACTIVE / 44 CLEARED 告警，Major进入摘要
- [ ] 显示真实覆盖窗口（节点24h性能、集群约30天容量）
- [ ] System Check 显示为历史结果，标注运行时间
- [ ] 任一 parser 失败不影响其他报告生成
- [ ] 重复运行结论稳定（finding ID、计数、关键结论）
- [ ] 单元测试覆盖：路径穿越、损坏JSON/DB、缺节点、时区、空指标

## 开发环境

```bash
# 克隆项目
git clone <repo_url>
cd PowerStore_log_analysis

# 安装依赖（可选，核心解析器零依赖）
pip install -e .

# 运行测试
python -m unittest discover tests
```

## 参考资料

- [Unity 日志分析工具](D:\AI\Unity_log_analysis)：工程护栏基线
- [Dell KB 000133407](https://www.dell.com/support/kbdoc/en-us/000133407)：PowerStore 日志收集
- [PowerStore Monitoring](https://www.dell.com/support/manuals/en-us/powerstore-1000/pwrstr-monitoring)：性能指标定义

## License

Internal Use Only - Dell TCSM/现场工程师

---

**构建日期**：2026-12-18  
**维护者**：PowerStore Analysis Team
