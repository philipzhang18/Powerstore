# PowerStore HTML报告改进 - 完整参照Unity样式

**参考**: Unity report.html (307KB, D:\AI\Unity_log_analysis\jobs\20261204-153736-40db\report.html)  
**当前**: PowerStore HTML (68KB)  
**目标**: 达到Unity同等水平

---

## 🎨 Unity报告核心特性分析

### 1. 整体架构
```
✅ 文件大小: 307KB (我们: 68KB)
✅ 单文件HTML (内嵌CSS/JS/数据)
✅ 深色模式支持 (prefers-color-scheme)
✅ 响应式设计 (移动/平板/桌面)
✅ 平滑滚动 (scroll-behavior: smooth)
```

### 2. 视觉设计系统
```css
颜色系统 (CSS变量):
- 主题色: --surface-1, --page, --ink, --ink-2
- 状态色: --good, --warning, --serious, --critical
- 背景色: --ok-bg, --warn-bg, --ser-bg, --crit-bg
- 系列色: --series-1 (蓝), --series-2 (绿)
- 20个RAID颜色: --rg-color-0 ~ --rg-color-19

深色模式:
- @media (prefers-color-scheme: dark)
- 自动反转所有颜色
- 保持对比度
```

### 3. 布局组件
```
Header:
- 标题 + 副标题
- Meta chips (Array IP / OE Version / Hotfix / ...)
- 导航链接 (TOC)

Sections:
- Executive Summary
- Check Results
- Capacity Analysis
- Performance Analysis
- Hardware Status
- Configuration

每个section:
- 有色左边框 (--accent)
- 英文副标题 (.eng)
- 注释说明 (.sec-note)
```

### 4. 数据展示组件
```
KPI Tiles (6列网格):
- .tile (卡片)
- .label (标签)
- .value (大数字 + small单位)
- .foot (脚注)
- 状态顶边: .crit/.ser/.warn/.good

表格:
- 过滤按钮 (.filters)
- 状态标签 (.pill)
- 引用按钮 (Cite)
- 展开引用 (.quote)
- 悬停高亮

图表:
- SVG嵌入
- 图例 (.legend)
- Tooltip (#tip)
- 拓扑图 (.topo-svg)

进度条 (.meter-row):
- 名称 + 进度条 + 数值
- 阈值线 (.thresh)
- 颜色填充 (.fill)
```

---

## 📋 详细TODOs清单（按优先级）

### 阶段1: 核心样式系统 (2-3小时)

#### T301: CSS设计系统迁移 ⭐⭐⭐⭐⭐
**目标**: 采用Unity的CSS变量系统  
**工作量**: 1.5小时

**任务**:
1. 定义完整的CSS变量
```css
:root {
  /* 颜色系统 */
  --surface-1: #fcfcfb;
  --page: #f9f9f7;
  --ink: #0b0b0b;
  --ink-2: #52514e;
  --muted: #898781;
  --hairline: #e1e0d9;
  --baseline: #c3c2b7;
  
  /* 状态色 */
  --good: #0ca30c;
  --warning: #fab219;
  --serious: #ec835a;
  --critical: #d03b3b;
  
  /* 背景色 */
  --ok-bg: rgba(12,163,12,0.10);
  --warn-bg: rgba(250,178,25,0.13);
  --ser-bg: rgba(236,131,90,0.13);
  --crit-bg: rgba(208,59,59,0.11);
  
  /* 系列色 */
  --series-1: #2a78d6;
  --series-2: #1baf7a;
}

@media (prefers-color-scheme: dark) {
  :root:where(:not([data-theme="light"])) {
    --surface-1: #1a1a19;
    --page: #0d0d0d;
    --ink: #f0efec;
    /* ... */
  }
}
```

2. 应用到所有组件
3. 测试深色模式

**验收**:
- [ ] 完整颜色系统
- [ ] 深色模式自动切换
- [ ] 所有组件使用CSS变量
- [ ] 对比度符合WCAG标准

---

#### T302: Header重新设计 ⭐⭐⭐⭐⭐
**目标**: 参照Unity的Header样式  
**工作量**: 0.5小时

**设计**:
```html
<header class="rep">
  <h1>PowerStore Service Data Analysis Report</h1>
  <p class="sub">
    Cluster <b>HK-Cloud</b> · Array <b>PS9159b4b74aa3</b>
  </p>
  <div class="meta-row">
    <span class="chip">Cluster ID <b>PS9159b4b74aa3</b></span>
    <span class="chip">PSOS Version <b>3.6.0.0</b></span>
    <span class="chip">Appliances <b>1</b></span>
    <span class="chip">Nodes <b>2</b></span>
    <span class="chip">ACTIVE Alerts <b>6</b></span>
  </div>
</header>

<nav class="toc">
  <a href="#summary">Summary</a>
  <a href="#alerts">Alerts</a>
  <a href="#capacity">Capacity</a>
  <a href="#performance">Performance</a>
  <a href="#config">Configuration</a>
</nav>
```

**样式**:
```css
header.rep {
  padding: 30px 0 16px;
  border-bottom: 1px solid var(--hairline);
  margin-bottom: 20px;
}
header.rep h1 {
  font-size: 24px;
  margin: 0 0 6px;
  letter-spacing: -0.01em;
}
.chip {
  font-size: 12.5px;
  color: var(--ink-2);
  background: var(--surface-1);
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 3px 12px;
}
nav.toc {
  display: flex;
  flex-wrap: wrap;
  gap: 4px 2px;
  margin: 0 0 26px;
  font-size: 13px;
}
```

**验收**:
- [ ] Header布局正确
- [ ] Meta chips显示集群信息
- [ ] TOC导航链接工作
- [ ] 响应式适配

---

#### T303: Section标题样式 ⭐⭐⭐⭐
**目标**: 彩色左边框 + 英文副标题  
**工作量**: 0.5小时

**样式**:
```css
section {
  margin-bottom: 36px;
  scroll-margin-top: 16px;
}

h2 {
  font-size: 18px;
  margin: 0 0 4px;
  letter-spacing: -0.01em;
  padding-left: 12px;
  border-left: 4px solid var(--accent, var(--hairline));
  border-radius: 2px 0 0 2px;
}

h2 .eng {
  font-size: 12.5px;
  color: var(--muted);
  font-weight: 400;
  margin-left: 8px;
}

/* 每个section不同颜色 */
#summary h2 { --accent: #2a78d6; }
#alerts h2 { --accent: #eb6834; }
#capacity h2 { --accent: #1baf7a; }
#performance h2 { --accent: #008300; }
#config h2 { --accent: #e34948; }
```

**HTML**:
```html
<section id="summary">
  <h2>Executive Summary <span class="eng">Overview</span></h2>
  <p class="sec-note">
    Health score and key metrics extracted from PowerStore data
  </p>
  ...
</section>
```

**验收**:
- [ ] 彩色左边框
- [ ] 英文副标题
- [ ] 注释文字 (.sec-note)
- [ ] 锚点滚动

---

### 阶段2: KPI组件 (2-3小时)

#### T304: KPI Tiles网格 ⭐⭐⭐⭐⭐
**目标**: 6列KPI卡片网格  
**工作量**: 1.5小时

**布局**:
```html
<div class="kpis">
  <div class="tile warn">
    <div class="label">Total Alerts</div>
    <div class="value">50<small>条</small></div>
    <div class="foot">6 ACTIVE / 44 CLEARED</div>
  </div>
  
  <div class="tile crit">
    <div class="label">ACTIVE Alerts</div>
    <div class="value">6</div>
    <div class="foot">需要关注</div>
  </div>
  
  <div class="tile warn">
    <div class="label">Long-term ACTIVE</div>
    <div class="value">4<small>条</small></div>
    <div class="foot">>180 days</div>
  </div>
  
  <div class="tile good">
    <div class="label">Collection Quality</div>
    <div class="value">89<small>%</small></div>
    <div class="foot">440/493 successful</div>
  </div>
  
  <div class="tile good">
    <div class="label">System Health Score</div>
    <div class="value">72<small>分</small></div>
    <div class="foot">良好</div>
  </div>
  
  <div class="tile">
    <div class="label">Data Window</div>
    <div class="value">24<small>h</small></div>
    <div class="foot">Performance / 30d Capacity</div>
  </div>
</div>
```

**样式**:
```css
.kpis {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 10px;
  margin-bottom: 22px;
}

@media (max-width: 980px) {
  .kpis { grid-template-columns: repeat(3, 1fr); }
}

@media (max-width: 560px) {
  .kpis { grid-template-columns: repeat(2, 1fr); }
}

.tile {
  background: var(--surface-1);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 12px 14px;
}

.tile.crit { border-top: 3px solid var(--critical); }
.tile.ser { border-top: 3px solid var(--serious); }
.tile.warn { border-top: 3px solid var(--warning); }
.tile.good { border-top: 3px solid var(--good); }

.tile .label {
  font-size: 12px;
  color: var(--ink-2);
  margin-bottom: 5px;
}

.tile .value {
  font-size: 26px;
  font-weight: 600;
  line-height: 1.1;
  letter-spacing: -0.01em;
}

.tile .value small {
  font-size: 14px;
  font-weight: 500;
  color: var(--ink-2);
  margin-left: 2px;
}

.tile .foot {
  font-size: 11.5px;
  color: var(--muted);
  margin-top: 6px;
}
```

**数据**:
- 计算健康分（T204）
- 统计数据
- 状态判断（good/warn/crit）

**验收**:
- [ ] 6列网格布局
- [ ] 响应式（3列/2列）
- [ ] 状态顶边颜色
- [ ] 数字/单位/脚注
- [ ] 至少6个KPI

---

#### T305: 状态标签系统 (.pill) ⭐⭐⭐⭐
**目标**: 统一的状态标签样式  
**工作量**: 0.5小时

**样式**:
```css
.pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 11.5px;
  font-weight: 600;
  padding: 2px 9px;
  border-radius: 999px;
  white-space: nowrap;
}

.pill .dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  flex: none;
}

.p-pass {
  color: var(--ink-2);
  background: transparent;
  border: 1px solid var(--border);
}
.p-pass .dot { background: var(--good); }

.p-warn {
  color: var(--ink);
  background: var(--warn-bg);
}
.p-warn .dot { background: var(--warning); }

.p-ser {
  color: var(--ink);
  background: var(--ser-bg);
}
.p-ser .dot { background: var(--serious); }

.p-crit {
  color: var(--ink);
  background: var(--crit-bg);
}
.p-crit .dot { background: var(--critical); }
```

**HTML**:
```html
<span class="pill p-pass">
  <span class="dot"></span>PASSED
</span>

<span class="pill p-warn">
  <span class="dot"></span>MINOR
</span>

<span class="pill p-ser">
  <span class="dot"></span>SERIOUS
</span>

<span class="pill p-crit">
  <span class="dot"></span>MAJOR
</span>
```

**验收**:
- [ ] 4种状态样式
- [ ] 圆点+文字
- [ ] 应用到告警表格
- [ ] 应用到所有状态显示

---

#### T306: 进度条组件 (.meter-row) ⭐⭐⭐⭐
**目标**: 带阈值线的进度条  
**工作量**: 1小时

**布局**:
```html
<div class="meter-row">
  <div class="meter-name">
    Pool Utilization
    <small>Pool-01</small>
  </div>
  <div class="meter">
    <div class="fill f-warn" style="width: 41%"></div>
    <div class="thresh" style="left: 70%"></div>
  </div>
  <div class="meter-val">
    <b>41</b>% / 70%
  </div>
</div>

<div class="meter-row">
  <div class="meter-name">
    Collection Quality
    <small>440/493 successful</small>
  </div>
  <div class="meter">
    <div class="fill f-blue" style="width: 89%"></div>
  </div>
  <div class="meter-val">
    <b>89</b>%
  </div>
</div>
```

**样式**:
```css
.meter-row {
  display: grid;
  grid-template-columns: 190px 1fr 90px;
  gap: 12px;
  align-items: center;
  padding: 8px 0;
}

.meter-row + .meter-row {
  border-top: 1px solid var(--hairline);
}

.meter-name {
  font-size: 13px;
}

.meter-name small {
  display: block;
  color: var(--muted);
  font-size: 11.5px;
}

.meter {
  height: 8px;
  background: var(--ok-bg);
  border-radius: 4px;
  overflow: hidden;
  position: relative;
}

.meter .fill {
  position: absolute;
  inset: 0 auto 0 0;
  border-radius: 4px 0 0 4px;
}

.meter .thresh {
  position: absolute;
  top: -3px;
  bottom: -3px;
  width: 2px;
  background: var(--baseline);
}

.meter-val {
  font-size: 13px;
  text-align: right;
  font-variant-numeric: tabular-nums;
  color: var(--ink-2);
}

.meter-val b {
  color: var(--ink);
  font-weight: 600;
}

.f-blue { background: var(--series-1); }
.f-warn { background: var(--warning); }
.f-ser { background: var(--serious); }
.f-crit { background: var(--critical); }
```

**应用场景**:
- 容量利用率
- 采集质量
- 性能指标（CPU/内存）
- 健康评分

**验收**:
- [ ] 3列网格布局
- [ ] 阈值线显示
- [ ] 颜色自动判断
- [ ] 数字等宽字体
- [ ] 至少3个进度条

---

### 阶段3: 表格增强 (2小时)

#### T307: 表格过滤按钮 ⭐⭐⭐⭐
**目标**: Unity风格的过滤器  
**工作量**: 1小时

**HTML**:
```html
<div class="filters" role="group" aria-label="Filter by severity">
  <button data-filter="all" aria-pressed="true">All (50)</button>
  <button data-filter="crit">MAJOR (4)</button>
  <button data-filter="warn">MINOR (13)</button>
  <button data-filter="pass">INFO (33)</button>
  <button data-filter="active">ACTIVE Only (6)</button>
</div>

<table id="alertTbl">
  <thead>...</thead>
  <tbody>
    <tr data-sev="crit" data-state="active">...</tr>
    <tr data-sev="warn" data-state="cleared">...</tr>
  </tbody>
</table>
```

**样式**:
```css
.filters {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin: 0 0 12px;
}

.filters button {
  font: 12.5px/1 system-ui;
  color: var(--ink-2);
  background: var(--surface-1);
  border: 1px solid var(--border);
  border-radius: 999px;
  padding: 5px 12px;
  cursor: pointer;
}

.filters button:hover {
  color: var(--ink);
}

.filters button[aria-pressed="true"] {
  color: var(--ink);
  font-weight: 600;
  border-color: var(--baseline);
  background: var(--ok-bg);
}

tr[data-sev].hide {
  display: none;
}
```

**JavaScript**:
```javascript
document.querySelectorAll('.filters button').forEach(btn => {
  btn.addEventListener('click', () => {
    // 更新aria-pressed
    document.querySelectorAll('.filters button').forEach(b => {
      b.setAttribute('aria-pressed', 'false');
    });
    btn.setAttribute('aria-pressed', 'true');
    
    // 过滤表格
    const filter = btn.dataset.filter;
    document.querySelectorAll('#alertTbl tbody tr').forEach(row => {
      if (filter === 'all') {
        row.classList.remove('hide');
      } else if (filter === 'active') {
        row.classList.toggle('hide', row.dataset.state !== 'active');
      } else {
        row.classList.toggle('hide', row.dataset.sev !== filter);
      }
    });
  });
});
```

**验收**:
- [ ] 过滤按钮工作
- [ ] 状态切换正确
- [ ] 计数实时更新
- [ ] 无障碍支持（aria）

---

#### T308: 引用按钮 (Cite) ⭐⭐⭐
**目标**: 展开数据来源  
**工作量**: 1小时

**HTML**:
```html
<td>
  <button class="src-btn" data-cite>Cite</button>
  <span class="quote" hidden>
    <span class="where">Source: alert.json (line 42)</span>
    <pre>{
  "id": "f7f89341-f8a1-403f-9f5b-2d980b3f5e0e",
  "event_code": "0x00d00401",
  "name": "REMOTE_SUPPORT_ENABLE_REMINDER_NUDGE",
  "severity": "Info",
  ...
}</pre>
  </span>
</td>
```

**样式**:
```css
.src-btn {
  border: 1px solid var(--border);
  background: transparent;
  color: var(--muted);
  border-radius: 6px;
  font-size: 11.5px;
  padding: 1px 7px;
  cursor: pointer;
  vertical-align: middle;
}

.src-btn:hover {
  color: var(--series-1);
  border-color: var(--series-1);
}

.quote {
  display: none;
  margin: 6px 0 2px;
  padding: 7px 11px;
  background: var(--page);
  border-left: 3px solid var(--series-1);
  border-radius: 0 8px 8px 0;
  font-family: ui-monospace, Consolas, monospace;
  font-size: 11.5px;
  white-space: pre-wrap;
  color: var(--ink-2);
}

.quote.open {
  display: block;
}

.quote .where {
  font-family: inherit;
  color: var(--series-1);
  font-weight: 600;
  display: block;
  margin-bottom: 3px;
  font-size: 11.5px;
}
```

**JavaScript**:
```javascript
document.querySelectorAll('.src-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    const quote = btn.nextElementSibling;
    quote.classList.toggle('open');
    btn.textContent = quote.classList.contains('open') ? 'Hide' : 'Cite';
  });
});
```

**验收**:
- [ ] Cite按钮可点击
- [ ] 展开/折叠工作
- [ ] 显示JSON源数据
- [ ] 单色字体（monospace）

---

### 阶段4: 图表优化 (3-4小时)

#### T309: SVG图表优化 ⭐⭐⭐⭐
**目标**: 参照Unity的SVG图表样式  
**工作量**: 2小时

**图例样式**:
```html
<div class="legend">
  <div class="key">
    <span class="swatch" style="background: var(--series-1)"></span>
    Physical Used
  </div>
  <div class="key">
    <span class="swatch" style="background: var(--series-2)"></span>
    Logical Used
  </div>
  <div class="key">
    <span class="swatch" style="background: var(--warning)"></span>
    80% Threshold
  </div>
</div>

<div class="chartbox">
  <canvas id="capacityChart"></canvas>
</div>
```

**样式**:
```css
.legend {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: var(--ink-2);
  margin-bottom: 8px;
}

.legend .key {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.legend .swatch {
  width: 13px;
  height: 3px;
  border-radius: 2px;
  flex: none;
}

.chartbox {
  position: relative;
}

.chartbox canvas {
  display: block;
  width: 100%;
  height: auto;
}

#tip {
  position: absolute;
  pointer-events: none;
  display: none;
  background: var(--surface-1);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 7px 11px;
  font-size: 12px;
  box-shadow: 0 4px 16px rgba(0,0,0,0.12);
  min-width: 140px;
  z-index: 5;
  color: var(--ink);
}
```

**Chart.js配置**:
```javascript
// 使用CSS变量
const colors = {
  series1: getComputedStyle(document.documentElement)
    .getPropertyValue('--series-1').trim(),
  series2: getComputedStyle(document.documentElement)
    .getPropertyValue('--series-2').trim(),
  warning: getComputedStyle(document.documentElement)
    .getPropertyValue('--warning').trim(),
};

// 图表默认配置
Chart.defaults.font.family = 'inherit';
Chart.defaults.font.size = 12;
Chart.defaults.color = getComputedStyle(document.documentElement)
  .getPropertyValue('--ink-2').trim();
```

**验收**:
- [ ] 图例样式统一
- [ ] Tooltip样式统一
- [ ] 颜色使用CSS变量
- [ ] 深色模式正确

---

#### T310: 容量/性能趋势图 ⭐⭐⭐⭐⭐
**目标**: 解析metrics数据并绘制  
**工作量**: 2小时

**任务**:
1. 解析 `space_metrics_by_cluster_rollup_one_hour.json` (719点)
2. 解析 `performance_metrics_by_node_rollup_five_mins.json` (578点)
3. 绘制折线图
4. 添加阈值线
5. 计算增长率

**代码位置**:
- `powerstore_analyzer/parsers/capacity.py` (新建)
- `powerstore_analyzer/parsers/performance.py` (新建)
- `powerstore_analyzer/html_report.py` (修改)

**验收**:
- [ ] 容量趋势图（30天）
- [ ] 性能趋势图（24h）
- [ ] 阈值线显示
- [ ] 增长率计算

---

### 阶段5: 高级功能 (3-4小时)

#### T311: Callout提示框 ⭐⭐⭐⭐
**目标**: 重要提示框  
**工作量**: 0.5小时

**HTML**:
```html
<div class="callout warn">
  <b>注意</b>: 2条Bond告警已持续2年6个月，可能是PowerStoreOS 3.0的已知误报。
</div>

<div class="callout ser">
  <b>警告</b>: 管理端口link down，可能影响远程管理连接。
</div>

<div class="callout crit">
  <b>严重</b>: 4条长期ACTIVE告警需要核实，建议逐条确认是否需要处理。
</div>
```

**样式**:
```css
.callout {
  border-left: 3px solid var(--warning);
  background: var(--warn-bg);
  border-radius: 0 10px 10px 0;
  padding: 10px 14px;
  font-size: 13px;
  margin: 10px 0;
}

.callout.ser {
  border-left-color: var(--serious);
  background: var(--ser-bg);
}

.callout.crit {
  border-left-color: var(--critical);
  background: var(--crit-bg);
}

.callout b {
  font-weight: 600;
}
```

**验收**:
- [ ] 3种严重度
- [ ] 左边框颜色
- [ ] 半透明背景
- [ ] 应用到关键提示

---

#### T312: 健康评分算法 ⭐⭐⭐⭐⭐
**目标**: 计算综合健康分  
**工作量**: 1小时

**算法**:
```python
def calculate_health_score(
    alerts: List[Dict],
    collection_quality: Dict,
    system_check_pass_rate: float = 1.0
) -> Dict:
    """
    计算综合健康分 (0-100)
    
    算法:
    1. 基础分: 100
    2. 告警扣分:
       - MAJOR: -20分/条
       - MINOR: -10分/条
       - INFO: -5分/条
    3. 长期告警额外扣分: -10分/条
    4. 采集质量加权: 20%
    5. System Check加权: 10%
    
    Returns:
        {
            'score': 72,
            'level': '良好',  # 优秀/良好/一般/差
            'breakdown': {
                'base': 100,
                'alerts_penalty': -28,
                'stale_penalty': -10,
                'collection_weight': 0.89,
                'check_weight': 1.0
            }
        }
    """
    base = 100
    penalty = 0
    
    # 告警扣分
    for alert in alerts:
        if alert['alert_state'] == 'ACTIVE':
            if alert['severity'] == 'MAJOR':
                penalty += 20
            elif alert['severity'] == 'MINOR':
                penalty += 10
            elif alert['severity'] == 'INFO':
                penalty += 5
            
            # 长期告警额外扣分
            if alert.get('_analyzed_state') == 'stale_suspect':
                penalty += 10
    
    # 采集质量加权
    quality_rate = collection_quality['successful_actions'] / (
        collection_quality['successful_actions'] + 
        collection_quality['failed_actions']
    )
    
    # 计算最终分数
    score = max(0, base - penalty) * quality_rate * system_check_pass_rate
    score = int(score)
    
    # 判断等级
    if score >= 90:
        level = '优秀'
    elif score >= 70:
        level = '良好'
    elif score >= 50:
        level = '一般'
    else:
        level = '差'
    
    return {
        'score': score,
        'level': level,
        'breakdown': {
            'base': base,
            'alerts_penalty': -penalty,
            'collection_weight': quality_rate,
            'check_weight': system_check_pass_rate
        }
    }
```

**验收**:
- [ ] 算法实现
- [ ] 显示在KPI tile
- [ ] 显示详细breakdown
- [ ] 颜色自动判断

---

#### T313: 配置快照章节 ⭐⭐⭐⭐
**目标**: 解析inventory.json  
**工作量**: 1.5小时

**内容**:
```
1. 集群信息
   - Cluster ID
   - Cluster Name
   - PSOS Version
   - Profile (Essential/...)

2. Appliance列表
   - Appliance ID
   - 型号
   - 序列号

3. Node列表
   - Node ID
   - IP地址
   - 状态

4. 网络配置
   - Management Network
   - Storage Network
   - MTU设置
```

**代码位置**:
- `powerstore_analyzer/parsers/config.py` (新建)

**验收**:
- [ ] 提取所有配置信息
- [ ] 表格或卡片展示
- [ ] 应用到HTML报告

---

### 阶段6: 细节完善 (2小时)

#### T314: 响应式优化 ⭐⭐⭐⭐
**目标**: 移动端完美适配  
**工作量**: 1小时

**断点**:
```css
/* Unity的断点 */
@media (max-width: 980px) {
  .kpis { grid-template-columns: repeat(3, 1fr); }
}

@media (max-width: 820px) {
  .grid-2, .grid-3 { grid-template-columns: minmax(0, 1fr); }
}

@media (max-width: 560px) {
  .kpis { grid-template-columns: repeat(2, 1fr); }
  .meter-row {
    grid-template-columns: 1fr;
  }
}
```

**测试设备**:
- iPhone (375px)
- iPad (768px)
- Desktop (1080px+)

**验收**:
- [ ] 所有组件响应式
- [ ] 移动端可用
- [ ] 无横向滚动
- [ ] 触摸友好

---

#### T315: 打印样式 ⭐⭐⭐
**目标**: CSS打印优化  
**工作量**: 0.5小时

**样式**:
```css
@media print {
  body {
    background: white;
    color: black;
  }
  
  nav.toc,
  .filters,
  .src-btn {
    display: none;
  }
  
  .card {
    break-inside: avoid;
    page-break-inside: avoid;
  }
  
  table {
    break-inside: avoid;
  }
  
  h2 {
    page-break-after: avoid;
  }
  
  @page {
    margin: 2cm;
  }
}
```

**验收**:
- [ ] 打印预览正常
- [ ] 分页合理
- [ ] 隐藏交互元素
- [ ] 颜色可读

---

#### T316: Footer信息 ⭐⭐
**目标**: 报告元信息  
**工作量**: 0.5小时

**HTML**:
```html
<footer class="rep">
  <p>
    <b>PowerStore Log Analysis Tool V2.0</b> · P1 HTML Report<br>
    Generated: 2026-12-19 14:30:00 UTC<br>
    Collection Time: 2026-10-14 01:19:40 UTC<br>
    Sample: powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570<br>
    SHA-256: 566b103b0332...
  </p>
  <p style="margin-top: 8px; font-size: 11px;">
    Powered by Claude & Dell PowerStore API ·
    Event Code Registry: 25 codes ·
    Data Sources: alert.json (50), inventory.json, metrics (1297 points)
  </p>
</footer>
```

**样式**:
```css
footer.rep {
  margin-top: 40px;
  padding-top: 16px;
  border-top: 1px solid var(--hairline);
  color: var(--muted);
  font-size: 12px;
  line-height: 1.7;
}
```

**验收**:
- [ ] 生成时间
- [ ] 采集时间
- [ ] 样本信息
- [ ] 版本信息

---

## 📊 实施计划

### 时间估算
```
阶段1: CSS系统 (2-3小时)
阶段2: KPI组件 (2-3小时)
阶段3: 表格增强 (2小时)
阶段4: 图表优化 (3-4小时)
阶段5: 高级功能 (3-4小时)
阶段6: 细节完善 (2小时)

总计: 14-18小时
```

### 分批实施
```
第1批 (4-5小时):
T301 CSS系统
T302 Header
T303 Section标题
T304 KPI Tiles

第2批 (4-5小时):
T305 状态标签
T306 进度条
T307 表格过滤
T312 健康评分

第3批 (3-4小时):
T309 SVG优化
T310 趋势图
T311 Callout

第4批 (3-4小时):
T308 Cite按钮
T313 配置快照
T314 响应式
T315 打印
T316 Footer
```

---

## 🎯 验收标准

### 视觉对比
```
Unity报告     PowerStore报告
307KB         →  200-250KB
深色模式       →  ✅ 支持
KPI网格       →  ✅ 6列
状态标签       →  ✅ 4种
进度条        →  ✅ 带阈值
图表          →  ✅ 趋势+图例
过滤器        →  ✅ 交互
响应式        →  ✅ 3断点
```

### 功能对比
```
✅ 深色模式自动切换
✅ 锚点平滑滚动
✅ 表格过滤
✅ 展开/折叠
✅ 状态标签
✅ 进度条
✅ 图例
✅ Tooltip
✅ 引用按钮
✅ 打印优化
```

---

## 📦 GitHub仓库

### 创建新仓库
```bash
仓库名: powerstore-log-analysis
描述: PowerStore Service Data Analysis Tool V2
可见性: Public
初始化: README + .gitignore (Python)
```

### 推送代码
```bash
cd D:\AI\PowerStore_log_analysis
git remote add origin https://github.com/philipzhang18/powerstore-log-analysis.git
git branch -M main
git push -u origin main
```

---

**TODOs状态**: 📋 **已完整列出，参照Unity样式**  
**预计耗时**: 14-18小时  
**建议**: 分4批实施，每批4-5小时
