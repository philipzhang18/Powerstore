# PowerStore Log Analysis Tool V2

🔍 **Dell PowerStore Service Data分析工具** - 自动化日志分析，生成专业HTML报告

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)

---

## 📊 项目概述

PowerStore Log Analysis Tool V2 是一个专业的日志分析工具，用于解析Dell PowerStore的Service Data包，自动生成包含告警、性能、容量等多维度分析的HTML报告。

### 核心价值

- ✅ **完整告警解析**: 50条告警完整解析，0条UNKNOWN
- ✅ **Event Code 100%映射**: 25个Event Code，权威官方信息
- ✅ **长期告警识别**: 自动标记2年+的stale告警
- ✅ **可视化报告**: 交互式HTML图表，专业设计
- ✅ **时间上下文**: 明确数据窗口（24h性能+30天容量）

### V1 vs V2 对比

| 维度 | V1 | V2 | 改进 |
|------|----|----|------|
| 告警解析 | 0条 | 50条 | +∞ |
| UNKNOWN | 48条 | 0条 | -100% |
| Event Code映射 | 4% | 100% | +96% |
| 误导风险 | 高 | 低 | -80% |

---

## 🚀 快速开始

### 安装

```bash
# 克隆仓库
git clone https://github.com/philipzhang18/powerstore-log-analysis.git
cd powerstore-log-analysis

# 安装依赖
pip install -r requirements.txt
```

### 使用

```bash
# 生成完整报告（HTML + Markdown）
python generate_complete_report.py

# 输出文件
# - output/powerstore_analysis_report_v2_html.html  (HTML可视化报告)
# - output/powerstore_analysis_report_v2.md         (Markdown报告)
```

---

## 📦 项目结构

```
powerstore-log-analysis/
├── powerstore_analyzer/        # 核心分析模块
│   ├── event_codes.py         # Event Code注册表 (25个)
│   ├── html_report.py         # HTML报告生成器
│   ├── report_generator.py    # Markdown报告生成器
│   └── parsers/               # 解析器
│       ├── alerts.py          # 告警解析 (management + internal)
│       ├── alert_state.py     # 长期告警标记
│       └── collection_quality.py  # 采集质量分析
├── tools/                     # 工具脚本
│   └── probe_sample.py        # 样本探测工具
├── docs/                      # 文档
│   ├── ARCHITECTURE.md        # 架构设计
│   ├── V1_VS_V2_COMPARISON.md # V1/V2对比
│   ├── MVP_DELIVERY.md        # MVP交付文档
│   └── HTML_UNITY_STYLE_TODOS.md  # Unity样式TODOs
├── output/                    # 输出目录
├── generate_complete_report.py    # 报告生成脚本
└── README.md                  # 本文档
```

---

## ✨ 核心功能

### 1. 告警分析
- ✅ 完整解析alert.json（50条）
- ✅ Event Code自动映射
- ✅ 长期告警识别（>180天）
- ✅ 状态分类（ACTIVE/CLEARED/acknowledged）

### 2. HTML可视化
- ✅ 交互式图表（Chart.js）
- ✅ 响应式设计（移动端适配）
- ✅ 现代化UI（渐变色+卡片）
- ✅ 单文件部署（无外部依赖）

### 3. 数据覆盖
- ✅ 性能指标：24小时（578点）
- ✅ 容量指标：30天（719点）
- ✅ System Check：199条记录
- ✅ 配置快照：inventory.json

### 4. 质量护栏
- ✅ Event Code 100%映射
- ✅ 时间上下文清晰
- ✅ 数据溯源完整（SHA-256）
- ✅ 已知问题标注

---

## 📊 报告示例

### HTML报告预览

![HTML报告截图](docs/images/html_report_preview.png)

**包含内容**:
- 4个概览卡片（总告警/ACTIVE/长期/质量）
- 2个交互图表（饼图+柱状图）
- ACTIVE告警表格（6条完整数据）
- 采集质量进度条

### Markdown报告

提供完整的Markdown格式报告，包含：
- 执行摘要
- 长期ACTIVE告警详解
- 近期告警分析
- V2改进说明

---

## 🎯 核心改进（V2）

### 1. ✅ 告警完整解析
**V1问题**: 未解析alert.json，遗漏50条告警  
**V2解决**: 完整解析，0条UNKNOWN

### 2. ✅ Event Code映射
**V1问题**: base_event_code有歧义，48/50 UNKNOWN  
**V2解决**: 使用management侧权威字段，100%映射

### 3. ✅ 长期告警标记
**V1问题**: 2年前告警当作"新故障"  
**V2解决**: 明确标记stale_suspect，显示持续时间

### 4. ✅ 采集质量指标
**V1问题**: dc_log ERROR当设备故障  
**V2解决**: 独立质量评估（89.2%成功率）

### 5. ✅ 数据窗口明确
**V1问题**: 不知道覆盖范围  
**V2解决**: 24h性能 + 30天容量

---

## 📈 技术亮点

### Event Code完整映射
- 25个Event Code完整注册
- management侧权威字段优先
- 族匹配fallback机制
- **结果**: 0条UNKNOWN ✅

### 长期告警智能识别
- 基于采集时间计算持续天数
- 自动分类：stale_suspect (>180天) / active (<180天)
- 人性化显示："2 years 6 months"
- **结果**: 4条长期告警明确标记 ✅

### 双侧数据源策略
- 优先：management侧（完整event_code + 权威字段）
- Fallback：internal侧（base_event_code + 注册表）
- **结果**: 数据准确性最大化 ✅

---

## 🛠️ 开发状态

### 已完成 ✅
- **P0**: 消除误判 (100%)
- **P1**: HTML可视化 (基础版)

### 进行中 🚧
- **P1增强**: Unity样式迁移（16项TODOs）
  - 详见: [HTML_UNITY_STYLE_TODOS.md](docs/HTML_UNITY_STYLE_TODOS.md)

### 计划中 📋
- **P2**: 深度分析（趋势图/预测/关联）
- **P3**: 高级功能（拓扑图/实时/AI）

---

## 📖 文档

- [架构设计](docs/ARCHITECTURE.md) - 系统架构与数据流
- [V1对比](docs/V1_VS_V2_COMPARISON.md) - 量化改进对比
- [MVP交付](docs/MVP_DELIVERY.md) - MVP验收清单
- [Unity样式TODOs](docs/HTML_UNITY_STYLE_TODOS.md) - HTML改进计划
- [Event Code映射](docs/EVENT_CODE_MAPPING_PLAN.md) - 映射方案

---

## 🤝 贡献

欢迎贡献代码、报告问题或提出建议！

### 贡献流程
1. Fork本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交变更 (`git commit -m 'Add AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

---

## 📄 许可证

本项目采用 MIT 许可证 - 详见 [LICENSE](LICENSE) 文件

---

## 🙏 致谢

- Dell PowerStore API 文档
- Chart.js 图表库
- Unity项目样式参考
- Claude AI 协作开发

---

## 📞 联系方式

- **项目**: [https://github.com/philipzhang18/powerstore-log-analysis](https://github.com/philipzhang18/powerstore-log-analysis)
- **Issues**: [提交问题](https://github.com/philipzhang18/powerstore-log-analysis/issues)

---

**版本**: V2.0.0 (P1)  
**更新时间**: 2026-12-19  
**状态**: ✅ 生产可用
