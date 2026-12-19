"""HTML Report Generator for PowerStore Analysis - P1

生成带图表的HTML可视化报告
"""

from pathlib import Path
from typing import Dict, List
import json
from datetime import datetime


class HTMLReportGenerator:
    """HTML报告生成器"""

    def __init__(self):
        self.template = self._load_template()

    def generate_html_report(
        self,
        alert_summary: Dict,
        state_analysis: Dict,
        collection_quality: Dict,
        output_path: Path,
        inventory_data: Dict = None,
        event_code_registry: Dict = None
    ) -> str:
        """
        生成HTML报告

        Args:
            alert_summary: 告警汇总
            state_analysis: 状态分析
            collection_quality: 采集质量
            output_path: 输出路径
            inventory_data: 配置信息 (可选)
            event_code_registry: 事件代码注册表 (可选)

        Returns:
            HTML文件路径
        """
        # 准备数据
        data = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'alert_summary': alert_summary,
            'state_analysis': state_analysis,
            'collection_quality': collection_quality,
            'charts': self._prepare_chart_data(alert_summary, state_analysis),
            'inventory': inventory_data or {},
            'event_codes': event_code_registry or {},
        }

        # 渲染HTML
        html = self._render_html(data)

        # 写入文件
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(html, encoding='utf-8')

        return str(output_path)

    def _prepare_chart_data(self, alert_summary: Dict, state_analysis: Dict) -> Dict:
        """准备图表数据"""
        return {
            'severity_distribution': self._severity_chart_data(alert_summary),
            'state_distribution': self._state_chart_data(alert_summary),
            'timeline': self._timeline_chart_data(state_analysis),
        }

    def _severity_chart_data(self, alert_summary: Dict) -> Dict:
        """严重度分布图表数据"""
        by_severity = alert_summary.get('by_severity', {})

        return {
            'labels': list(by_severity.keys()),
            'data': list(by_severity.values()),
            'colors': [
                '#dc3545' if s == 'MAJOR' else
                '#ffc107' if s == 'MINOR' else
                '#17a2b8' if s == 'INFO' else
                '#6c757d'
                for s in by_severity.keys()
            ]
        }

    def _state_chart_data(self, alert_summary: Dict) -> Dict:
        """状态分布图表数据"""
        return {
            'labels': ['ACTIVE', 'CLEARED'],
            'data': [
                alert_summary.get('active_count', 0),
                alert_summary.get('cleared_count', 0)
            ],
            'colors': ['#dc3545', '#28a745']
        }

    def _timeline_chart_data(self, state_analysis: Dict) -> List[Dict]:
        """时间线图表数据"""
        timeline = []

        # Stale suspects
        for alert in state_analysis.get('stale_suspects', []):
            timeline.append({
                'name': alert.get('alert_id', 'Unknown'),
                'start': alert.get('raised_timestamp', '')[:10],
                'duration_days': alert.get('_duration_days', 0),
                'severity': alert.get('severity', 'UNKNOWN'),
                'type': 'stale'
            })

        # Active recent
        for alert in state_analysis.get('active_details', []):
            timeline.append({
                'name': alert.get('alert_id', 'Unknown'),
                'start': alert.get('raised_timestamp', '')[:10],
                'duration_days': alert.get('_duration_days', 0),
                'severity': alert.get('severity', 'UNKNOWN'),
                'type': 'active'
            })

        return sorted(timeline, key=lambda x: x['start'])

    def _load_template(self) -> str:
        """加载HTML模板"""
        return """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PowerStore Service Data Analysis Report V2</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"></script>
    <style>
        /* T301: Unity CSS Design System */
        :root {
            /* Surface & Layout Colors */
            --surface-1: #fcfcfb;
            --page: #f9f9f7;
            --ink: #0b0b0b;
            --ink-2: #52514e;
            --muted: #898781;
            --hairline: #e1e0d9;
            --baseline: #c3c2b7;
            --border: #d4d3cc;

            /* Status Colors */
            --good: #0ca30c;
            --warning: #fab219;
            --serious: #ec835a;
            --critical: #d03b3b;

            /* Background Colors */
            --ok-bg: rgba(12,163,12,0.10);
            --warn-bg: rgba(250,178,25,0.13);
            --ser-bg: rgba(236,131,90,0.13);
            --crit-bg: rgba(208,59,59,0.11);

            /* Series Colors */
            --series-1: #2a78d6;
            --series-2: #1baf7a;
            --series-3: #e34948;

            /* Legacy compatibility */
            --primary: var(--series-1);
            --danger: var(--critical);
            --success: var(--good);
            --info: var(--series-1);
            --dark: var(--ink);
            --light: var(--page);
        }

        /* T301: Dark Mode Support */
        @media (prefers-color-scheme: dark) {
            :root:where(:not([data-theme="light"])) {
                --surface-1: #1a1a19;
                --page: #0d0d0d;
                --ink: #f0efec;
                --ink-2: #aaa89f;
                --muted: #767469;
                --hairline: #2b2b28;
                --baseline: #3f3e37;
                --border: #35342f;

                --good: #0ed80e;
                --warning: #fcc84d;
                --serious: #f19d78;
                --critical: #eb6565;

                --ok-bg: rgba(14,216,14,0.15);
                --warn-bg: rgba(252,200,77,0.18);
                --ser-bg: rgba(241,157,120,0.18);
                --crit-bg: rgba(235,101,101,0.16);
            }
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        html {
            scroll-behavior: smooth;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.6;
            color: var(--ink);
            background: var(--page);
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }

        /* T302: Unity-style Header */
        header.rep {
            padding: 30px 0 16px;
            border-bottom: 1px solid var(--hairline);
            margin-bottom: 20px;
        }

        header.rep h1 {
            font-size: 24px;
            font-weight: 600;
            margin: 0 0 6px;
            letter-spacing: -0.01em;
            color: var(--ink);
        }

        header.rep .sub {
            font-size: 14px;
            color: var(--ink-2);
            margin-bottom: 12px;
        }

        header.rep .sub b {
            color: var(--ink);
            font-weight: 600;
        }

        .meta-row {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-top: 12px;
        }

        .chip {
            font-size: 12.5px;
            color: var(--ink-2);
            background: var(--surface-1);
            border: 1px solid var(--border);
            border-radius: 999px;
            padding: 3px 12px;
            white-space: nowrap;
        }

        .chip b {
            color: var(--ink);
            font-weight: 600;
        }

        /* T302: TOC Navigation */
        nav.toc {
            display: flex;
            flex-wrap: wrap;
            gap: 4px 2px;
            margin: 0 0 26px;
            font-size: 13px;
        }

        nav.toc a {
            color: var(--ink-2);
            text-decoration: none;
            padding: 4px 10px;
            border-radius: 6px;
            transition: all 0.2s;
        }

        nav.toc a:hover {
            color: var(--series-1);
            background: var(--ok-bg);
        }

        /* Language Switcher */
        .lang-switcher {
            position: fixed;
            top: 20px;
            right: 20px;
            z-index: 1000;
            display: flex;
            gap: 4px;
            background: var(--surface-1);
            border: 1px solid var(--border);
            border-radius: 999px;
            padding: 4px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }

        .lang-switcher button {
            font-size: 12px;
            font-weight: 600;
            color: var(--ink-2);
            background: transparent;
            border: none;
            border-radius: 999px;
            padding: 4px 12px;
            cursor: pointer;
            transition: all 0.2s;
        }

        .lang-switcher button:hover {
            color: var(--ink);
        }

        .lang-switcher button.active {
            color: var(--ink);
            background: var(--series-1);
            color: white;
        }

        /* Multi-language support */
        [data-lang="en"] .zh-only {
            display: none !important;
        }

        [data-lang="zh"] .en-only {
            display: none !important;
        }

        .bilingual {
            display: inline;
        }

        /* T303: Section Titles with Colored Border */
        section {
            margin-bottom: 36px;
            scroll-margin-top: 16px;
        }

        h2 {
            font-size: 18px;
            font-weight: 600;
            margin: 0 0 4px;
            letter-spacing: -0.01em;
            padding-left: 12px;
            border-left: 4px solid var(--accent, var(--hairline));
            border-radius: 2px 0 0 2px;
            color: var(--ink);
        }

        h2 .eng {
            font-size: 12.5px;
            color: var(--muted);
            font-weight: 400;
            margin-left: 8px;
        }

        .sec-note {
            font-size: 13px;
            color: var(--ink-2);
            margin: 8px 0 16px;
        }

        /* Section-specific accent colors */
        #summary h2 { --accent: var(--series-1); }
        #alerts h2 { --accent: var(--serious); }
        #charts h2 { --accent: var(--series-2); }
        #quality h2 { --accent: var(--good); }
        #config h2 { --accent: var(--series-3); }

        /* T304: KPI Tiles - 6 Column Grid */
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
            color: var(--ink);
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

        /* T305: Status Pills */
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

        /* T306: Progress Meter Rows */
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
            color: var(--ink);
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
        .f-green { background: var(--series-2); }
        .f-warn { background: var(--warning); }
        .f-ser { background: var(--serious); }
        .f-crit { background: var(--critical); }

        /* Section card styling */
        .section {
            background: var(--surface-1);
            border-radius: 8px;
            border: 1px solid var(--border);
            padding: 25px;
            margin-bottom: 20px;
        }

        .section-title {
            font-size: 20px;
            font-weight: 600;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid var(--border);
            color: var(--ink);
        }

        /* Chart containers */
        .chart-container {
            position: relative;
            height: 300px;
            margin: 20px 0;
        }

        .legend {
            display: flex;
            gap: 16px;
            font-size: 12px;
            color: var(--ink-2);
            margin-bottom: 8px;
            flex-wrap: wrap;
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

        /* T307: Table Filters */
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
            transition: all 0.2s;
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

        /* Alert Table */
        .alert-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }

        .alert-table th,
        .alert-table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid var(--hairline);
        }

        .alert-table th {
            background: var(--page);
            font-weight: 600;
            font-size: 14px;
            color: var(--ink);
        }

        .alert-table tr:hover {
            background: var(--page);
        }

        .alert-table tr.hide {
            display: none;
        }

        /* Legacy badge support */
        .badge {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 600;
        }

        .badge-major { background: var(--critical); color: white; }
        .badge-minor { background: var(--warning); color: var(--ink); }
        .badge-info { background: var(--series-1); color: white; }
        .badge-stale { background: var(--muted); color: white; }
        .badge-active { background: var(--good); color: white; }

        .quality-bar {
            height: 30px;
            background: var(--light);
            border-radius: 15px;
            overflow: hidden;
            margin: 15px 0;
        }

        .quality-bar-fill {
            height: 100%;
            background: linear-gradient(90deg, var(--success) 0%, var(--success) 100%);
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: 600;
            font-size: 14px;
        }

        /* T311: Callout boxes */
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
            color: var(--ink);
        }

        /* Quality bar (legacy - converted to meter-row) */
        .quality-bar {
            height: 30px;
            background: var(--ok-bg);
            border-radius: 15px;
            overflow: hidden;
            margin: 15px 0;
        }

        .quality-bar-fill {
            height: 100%;
            background: var(--series-1);
            display: flex;
            align-items: center;
            justify-content: center;
            color: white;
            font-weight: 600;
            font-size: 14px;
        }

        /* T316: Footer */
        footer.rep {
            margin-top: 40px;
            padding-top: 16px;
            border-top: 1px solid var(--hairline);
            color: var(--muted);
            font-size: 12px;
            line-height: 1.7;
        }

        footer.rep b {
            color: var(--ink-2);
            font-weight: 600;
        }

        /* T314: Responsive design */
        @media (max-width: 820px) {
            .meter-row {
                grid-template-columns: 1fr;
                gap: 8px;
            }

            .meter-val {
                text-align: left;
            }
        }

        @media (max-width: 768px) {
            .chart-container {
                height: 250px;
            }

            .alert-table {
                font-size: 13px;
            }

            .alert-table th,
            .alert-table td {
                padding: 8px;
            }
        }

        @media (max-width: 560px) {
            header.rep h1 {
                font-size: 20px;
            }

            .meta-row {
                flex-direction: column;
                gap: 6px;
            }

            .chip {
                display: block;
            }
        }

        /* T315: Print styles */
        @media print {
            body {
                background: white;
                color: black;
            }

            nav.toc,
            .filters {
                display: none;
            }

            .section,
            .tile {
                break-inside: avoid;
                page-break-inside: avoid;
            }

            .alert-table {
                break-inside: avoid;
            }

            h2 {
                page-break-after: avoid;
            }

            @page {
                margin: 2cm;
            }
        }
    </style>
</head>
<body data-lang="zh">
    <!-- Language Switcher -->
    <div class="lang-switcher">
        <button class="lang-btn active" data-lang="zh">中文</button>
        <button class="lang-btn" data-lang="en">English</button>
    </div>

    <div class="container">
        <!-- T302: Unity-style Header -->
        <header class="rep">
            <h1>
                <span class="zh-only">PowerStore 服务数据分析报告</span>
                <span class="en-only">PowerStore Service Data Analysis Report</span>
            </h1>
            <p class="sub">
                <span class="zh-only">集群 <b>{{cluster_name}}</b> · 分析版本 <b>V2.0</b></span>
                <span class="en-only">Cluster <b>{{cluster_name}}</b> · Analysis Version <b>V2.0</b></span>
            </p>
            <div class="meta-row">
                <span class="chip">
                    <span class="zh-only">报告时间</span>
                    <span class="en-only">Report Time</span>
                    <b>{{timestamp}}</b>
                </span>
                <span class="chip">
                    <span class="zh-only">总告警</span>
                    <span class="en-only">Total Alerts</span>
                    <b>{{total_alerts}}</b>
                </span>
                <span class="chip">
                    <span class="zh-only">活跃告警</span>
                    <span class="en-only">ACTIVE Alerts</span>
                    <b>{{active_count}}</b>
                </span>
                <span class="chip">
                    <span class="zh-only">工具版本</span>
                    <span class="en-only">Tool Version</span>
                    <b>V2.0</b>
                </span>
                <span class="chip">
                    <span class="zh-only">集群节点</span>
                    <span class="en-only">Nodes</span>
                    <b>{{node_count}}</b>
                </span>
                <span class="chip">
                    <span class="zh-only">软件版本</span>
                    <span class="en-only">PSOS Version</span>
                    <b>{{psos_version}}</b>
                </span>
            </div>
        </header>

        <!-- T302: TOC Navigation -->
        <nav class="toc">
            <a href="#summary">
                <span class="zh-only">概览</span>
                <span class="en-only">Summary</span>
            </a>
            <a href="#alerts">
                <span class="zh-only">告警</span>
                <span class="en-only">Alerts</span>
            </a>
            <a href="#charts">
                <span class="zh-only">图表</span>
                <span class="en-only">Charts</span>
            </a>
            <a href="#quality">
                <span class="zh-only">质量</span>
                <span class="en-only">Quality</span>
            </a>
            <a href="#config">
                <span class="zh-only">配置</span>
                <span class="en-only">Config</span>
            </a>
            <a href="#events">
                <span class="zh-only">事件代码</span>
                <span class="en-only">Event Codes</span>
            </a>
        </nav>

        <!-- T304: KPI Tiles Section -->
        <section id="summary">
            <h2>
                <span class="zh-only">执行摘要</span>
                <span class="en-only">Executive Summary</span>
                <span class="eng">
                    <span class="zh-only">概览</span>
                    <span class="en-only">Overview</span>
                </span>
            </h2>
            <p class="sec-note">
                <span class="zh-only">从PowerStore服务数据中提取的关键指标和健康指示</span>
                <span class="en-only">Key metrics and health indicators extracted from PowerStore service data</span>
            </p>

            <div class="kpis">
                <div class="tile">
                    <div class="label">
                        <span class="zh-only">总告警数</span>
                        <span class="en-only">Total Alerts</span>
                    </div>
                    <div class="value">{{total_alerts}}<small class="zh-only">条</small></div>
                    <div class="foot">
                        <span class="zh-only">历史+当前</span>
                        <span class="en-only">Historical + Current</span>
                    </div>
                </div>

                <div class="tile crit">
                    <div class="label">
                        <span class="zh-only">活跃告警</span>
                        <span class="en-only">ACTIVE Alerts</span>
                    </div>
                    <div class="value">{{active_count}}</div>
                    <div class="foot">
                        <span class="zh-only">需要关注</span>
                        <span class="en-only">Requires Attention</span>
                    </div>
                </div>

                <div class="tile warn">
                    <div class="label">
                        <span class="zh-only">长期活跃</span>
                        <span class="en-only">Long-term ACTIVE</span>
                    </div>
                    <div class="value">{{stale_count}}<small class="zh-only">条</small></div>
                    <div class="foot">&gt;180 <span class="zh-only">天</span><span class="en-only">days</span></div>
                </div>

                <div class="tile good">
                    <div class="label">
                        <span class="zh-only">采集质量</span>
                        <span class="en-only">Collection Quality</span>
                    </div>
                    <div class="value">{{quality_percent}}<small>%</small></div>
                    <div class="foot">
                        <span class="zh-only">数据完整性</span>
                        <span class="en-only">Data Integrity</span>
                    </div>
                </div>

                <div class="tile good">
                    <div class="label">
                        <span class="zh-only">系统健康</span>
                        <span class="en-only">System Health</span>
                    </div>
                    <div class="value">{{health_score}}<small class="zh-only">分</small></div>
                    <div class="foot">{{health_level}}</div>
                </div>

                <div class="tile">
                    <div class="label">
                        <span class="zh-only">数据窗口</span>
                        <span class="en-only">Data Window</span>
                    </div>
                    <div class="value">30<small>d</small></div>
                    <div class="foot">
                        <span class="zh-only">分析周期</span>
                        <span class="en-only">Analysis Period</span>
                    </div>
                </div>
            </div>
        </section>

        <!-- T306: Quality Meter Rows -->
        <section id="quality">
            <h2>
                <span class="zh-only">采集质量</span>
                <span class="en-only">Collection Quality</span>
                <span class="eng">
                    <span class="zh-only">数据完整性</span>
                    <span class="en-only">Data Integrity</span>
                </span>
            </h2>
            <p class="sec-note">
                <span class="zh-only">PowerStore服务数据采集质量指标</span>
                <span class="en-only">PowerStore service data collection quality metrics</span>
            </p>

            <div class="meter-row">
                <div class="meter-name">
                    <span class="zh-only">采集成功率</span>
                    <span class="en-only">Collection Success Rate</span>
                    <small id="successRateDetail">0/0 <span class="zh-only">成功</span><span class="en-only">successful</span></small>
                </div>
                <div class="meter">
                    <div class="fill f-blue" id="qualityMeterFill"></div>
                </div>
                <div class="meter-val">
                    <b id="qualityMeterVal">0</b>%
                </div>
            </div>
        </section>

        <!-- Charts Section -->
        <section id="charts">
            <h2>
                <span class="zh-only">告警分布</span>
                <span class="en-only">Alert Distribution</span>
                <span class="eng">
                    <span class="zh-only">分析</span>
                    <span class="en-only">Analysis</span>
                </span>
            </h2>
            <p class="sec-note">
                <span class="zh-only">PowerStore告警的严重度和状态分布</span>
                <span class="en-only">Severity and state distribution of PowerStore alerts</span>
            </p>

            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 30px;">
                <div>
                    <div class="legend">
                        <div class="key">
                            <span class="swatch" style="background: var(--critical)"></span>
                            MAJOR
                        </div>
                        <div class="key">
                            <span class="swatch" style="background: var(--warning)"></span>
                            MINOR
                        </div>
                        <div class="key">
                            <span class="swatch" style="background: var(--series-1)"></span>
                            INFO
                        </div>
                    </div>
                    <div class="chart-container">
                        <canvas id="severityChart"></canvas>
                    </div>
                </div>
                <div>
                    <div class="legend">
                        <div class="key">
                            <span class="swatch" style="background: var(--critical)"></span>
                            ACTIVE
                        </div>
                        <div class="key">
                            <span class="swatch" style="background: var(--good)"></span>
                            CLEARED
                        </div>
                    </div>
                    <div class="chart-container">
                        <canvas id="stateChart"></canvas>
                    </div>
                </div>
            </div>
        </section>

        <!-- T307: Active Alerts with Filters -->
        <section id="alerts">
            <h2>
                <span class="zh-only">活跃告警</span>
                <span class="en-only">ACTIVE Alerts</span>
                <span class="eng">
                    <span class="zh-only">当前问题</span>
                    <span class="en-only">Current Issues</span>
                </span>
            </h2>
            <p class="sec-note">
                <span class="zh-only">所有需要关注的活跃告警</span>
                <span class="en-only">All active alerts requiring attention</span>
            </p>

            <div class="filters" role="group" aria-label="Filter by severity">
                <button data-filter="all" aria-pressed="true">
                    <span class="zh-only">全部</span>
                    <span class="en-only">All</span>
                    (<span id="filterAllCount">0</span>)
                </button>
                <button data-filter="crit">MAJOR (<span id="filterCritCount">0</span>)</button>
                <button data-filter="warn">MINOR (<span id="filterWarnCount">0</span>)</button>
                <button data-filter="pass">INFO (<span id="filterPassCount">0</span>)</button>
                <button data-filter="stale">
                    <span class="zh-only">长期</span>
                    <span class="en-only">STALE</span>
                    (<span id="filterStaleCount">0</span>)
                </button>
            </div>

            <table class="alert-table">
                <thead>
                    <tr>
                        <th><span class="zh-only">严重度</span><span class="en-only">Severity</span></th>
                        <th><span class="zh-only">告警ID</span><span class="en-only">Alert ID</span></th>
                        <th><span class="zh-only">资源</span><span class="en-only">Resource</span></th>
                        <th><span class="zh-only">触发时间</span><span class="en-only">Raised Time</span></th>
                        <th><span class="zh-only">持续时间</span><span class="en-only">Duration</span></th>
                        <th><span class="zh-only">状态</span><span class="en-only">Status</span></th>
                    </tr>
                </thead>
                <tbody id="activeAlertsTable">
                    <!-- Filled by JavaScript -->
                </tbody>
            </table>
        </section>

        <!-- T313: Configuration Section -->
        <section id="config">
            <h2>
                <span class="zh-only">系统配置</span>
                <span class="en-only">System Configuration</span>
                <span class="eng">
                    <span class="zh-only">配置快照</span>
                    <span class="en-only">Configuration Snapshot</span>
                </span>
            </h2>
            <p class="sec-note">
                <span class="zh-only">从inventory.json提取的系统配置信息</span>
                <span class="en-only">System configuration information extracted from inventory.json</span>
            </p>

            <!-- Cluster Info -->
            <div style="margin-bottom: 24px;">
                <h3 style="font-size: 16px; font-weight: 600; margin-bottom: 12px; color: var(--ink);">
                    <span class="zh-only">集群信息</span>
                    <span class="en-only">Cluster Information</span>
                </h3>
                <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 12px;">
                    <div class="tile">
                        <div class="label"><span class="zh-only">集群ID</span><span class="en-only">Cluster ID</span></div>
                        <div class="value" style="font-size: 14px; word-break: break-all;" id="clusterId">{{cluster_id}}</div>
                    </div>
                    <div class="tile">
                        <div class="label"><span class="zh-only">集群名称</span><span class="en-only">Cluster Name</span></div>
                        <div class="value" style="font-size: 14px;" id="clusterName">{{cluster_name}}</div>
                    </div>
                    <div class="tile">
                        <div class="label"><span class="zh-only">节点数</span><span class="en-only">Node Count</span></div>
                        <div class="value" style="font-size: 14px;" id="nodeCount">{{node_count}}</div>
                    </div>
                    <div class="tile">
                        <div class="label"><span class="zh-only">软件版本</span><span class="en-only">Software Version</span></div>
                        <div class="value" style="font-size: 14px;" id="softwareVersion">{{psos_version}}</div>
                    </div>
                    <div class="tile">
                        <div class="label"><span class="zh-only">加密状态</span><span class="en-only">Encryption</span></div>
                        <div class="value" style="font-size: 14px;" id="encryptionStatus">{{encryption_enabled}}</div>
                    </div>
                    <div class="tile">
                        <div class="label"><span class="zh-only">服务标签</span><span class="en-only">Service Tag</span></div>
                        <div class="value" style="font-size: 14px;" id="serviceTag">{{service_tag}}</div>
                    </div>
                </div>
            </div>

            <!-- Appliances & Nodes Tables -->
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 24px;">
                <div>
                    <h3 style="font-size: 16px; font-weight: 600; margin-bottom: 12px; color: var(--ink);">
                        <span class="zh-only">设备列表</span>
                        <span class="en-only">Appliances</span>
                    </h3>
                    <table class="alert-table" style="margin-top: 0;">
                        <thead>
                            <tr>
                                <th><span class="zh-only">名称</span><span class="en-only">Name</span></th>
                                <th><span class="zh-only">型号</span><span class="en-only">Model</span></th>
                                <th><span class="zh-only">节点数</span><span class="en-only">Nodes</span></th>
                            </tr>
                        </thead>
                        <tbody id="appliancesTable">
                            <!-- Filled by JavaScript -->
                        </tbody>
                    </table>
                </div>
                <div>
                    <h3 style="font-size: 16px; font-weight: 600; margin-bottom: 12px; color: var(--ink);">
                        <span class="zh-only">节点列表</span>
                        <span class="en-only">Nodes</span>
                    </h3>
                    <table class="alert-table" style="margin-top: 0;">
                        <thead>
                            <tr>
                                <th><span class="zh-only">名称</span><span class="en-only">Name</span></th>
                                <th><span class="zh-only">插槽</span><span class="en-only">Slot</span></th>
                                <th><span class="zh-only">类型</span><span class="en-only">Type</span></th>
                            </tr>
                        </thead>
                        <tbody id="nodesTable">
                            <!-- Filled by JavaScript -->
                        </tbody>
                    </table>
                </div>
            </div>
        </section>

        <!-- Event Codes Section -->
        <section id="events">
            <h2>
                <span class="zh-only">事件代码注册表</span>
                <span class="en-only">Event Code Registry</span>
                <span class="eng">
                    <span class="zh-only">参考</span>
                    <span class="en-only">Reference</span>
                </span>
            </h2>
            <p class="sec-note">
                <span class="zh-only">PowerStore事件代码及其详细说明（来自官方文档）</span>
                <span class="en-only">PowerStore event codes and their detailed descriptions (from official documentation)</span>
            </p>

            <table class="alert-table">
                <thead>
                    <tr>
                        <th><span class="zh-only">事件代码</span><span class="en-only">Event Code</span></th>
                        <th><span class="zh-only">事件名称</span><span class="en-only">Event Name</span></th>
                        <th><span class="zh-only">严重度</span><span class="en-only">Severity</span></th>
                        <th><span class="zh-only">说明</span><span class="en-only">Description</span></th>
                    </tr>
                </thead>
                <tbody id="eventCodesTable">
                    <!-- Filled by JavaScript -->
                </tbody>
            </table>
        </section>

        <!-- T316: Footer -->
        <footer class="rep">
            <p>
                <b>PowerStore Log Analysis Tool V2.0</b> · P1 HTML Report<br>
                <span class="zh-only">生成时间</span>
                <span class="en-only">Generated</span>: {{timestamp}}<br>
                <span class="zh-only">工具版本</span>
                <span class="en-only">Tool Version</span>: V2.0.0 (Unity Style + i18n)
            </p>
            <p style="margin-top: 8px; font-size: 11px;">
                Powered by Claude & Dell PowerStore API ·
                <span class="zh-only">数据来源</span>
                <span class="en-only">Data Sources</span>: alert.json, inventory.json, metrics ·
                <span class="zh-only">事件代码</span>
                <span class="en-only">Event Codes</span>: {{event_code_count}}
            </p>
        </footer>
    </div>

    <script>
        // Data injection
        const reportData = {{data_json}};

        // T309: Use CSS variables for charts
        const cssColors = {
            series1: getComputedStyle(document.documentElement).getPropertyValue('--series-1').trim(),
            series2: getComputedStyle(document.documentElement).getPropertyValue('--series-2').trim(),
            critical: getComputedStyle(document.documentElement).getPropertyValue('--critical').trim(),
            warning: getComputedStyle(document.documentElement).getPropertyValue('--warning').trim(),
            good: getComputedStyle(document.documentElement).getPropertyValue('--good').trim(),
            ink2: getComputedStyle(document.documentElement).getPropertyValue('--ink-2').trim(),
        };

        // Chart.js defaults
        Chart.defaults.font.family = 'inherit';
        Chart.defaults.font.size = 12;
        Chart.defaults.color = cssColors.ink2;

        // Render charts
        function renderCharts() {
            const charts = reportData.charts;

            // Severity distribution (doughnut)
            new Chart(document.getElementById('severityChart'), {
                type: 'doughnut',
                data: {
                    labels: charts.severity_distribution.labels,
                    datasets: [{
                        data: charts.severity_distribution.data,
                        backgroundColor: charts.severity_distribution.labels.map(l =>
                            l === 'MAJOR' ? cssColors.critical :
                            l === 'MINOR' ? cssColors.warning :
                            cssColors.series1
                        ),
                        borderWidth: 2,
                        borderColor: getComputedStyle(document.documentElement).getPropertyValue('--surface-1').trim()
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        }
                    }
                }
            });

            // State distribution (bar)
            new Chart(document.getElementById('stateChart'), {
                type: 'bar',
                data: {
                    labels: charts.state_distribution.labels,
                    datasets: [{
                        label: 'Count',
                        data: charts.state_distribution.data,
                        backgroundColor: [cssColors.critical, cssColors.good],
                        borderWidth: 0
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            display: false
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            ticks: {
                                precision: 0
                            }
                        }
                    }
                }
            });
        }

        // T307: Table filtering
        function setupFilters() {
            const stale = reportData.state_analysis.stale_suspects || [];
            const active = reportData.state_analysis.active_details || [];
            const allActive = [...stale, ...active];

            // Count by severity
            const counts = {
                all: allActive.length,
                crit: allActive.filter(a => a.severity === 'MAJOR').length,
                warn: allActive.filter(a => a.severity === 'MINOR').length,
                pass: allActive.filter(a => a.severity === 'INFO').length,
                stale: stale.length
            };

            // Update filter counts
            document.getElementById('filterAllCount').textContent = counts.all;
            document.getElementById('filterCritCount').textContent = counts.crit;
            document.getElementById('filterWarnCount').textContent = counts.warn;
            document.getElementById('filterPassCount').textContent = counts.pass;
            document.getElementById('filterStaleCount').textContent = counts.stale;

            // Filter button handlers
            document.querySelectorAll('.filters button').forEach(btn => {
                btn.addEventListener('click', () => {
                    // Update aria-pressed
                    document.querySelectorAll('.filters button').forEach(b => {
                        b.setAttribute('aria-pressed', 'false');
                    });
                    btn.setAttribute('aria-pressed', 'true');

                    // Filter table
                    const filter = btn.dataset.filter;
                    document.querySelectorAll('#activeAlertsTable tr').forEach(row => {
                        if (filter === 'all') {
                            row.classList.remove('hide');
                        } else if (filter === 'stale') {
                            row.classList.toggle('hide', row.dataset.state !== 'stale');
                        } else {
                            row.classList.toggle('hide', row.dataset.sev !== filter);
                        }
                    });
                });
            });
        }

        // Render ACTIVE alerts table
        function renderActiveAlerts() {
            const tbody = document.getElementById('activeAlertsTable');
            const stale = reportData.state_analysis.stale_suspects || [];
            const active = reportData.state_analysis.active_details || [];
            const allActive = [...stale, ...active];

            allActive.forEach(alert => {
                const row = tbody.insertRow();

                // Determine severity class and pill
                const sevMap = {
                    'MAJOR': { class: 'p-crit', text: 'MAJOR' },
                    'MINOR': { class: 'p-warn', text: 'MINOR' },
                    'INFO': { class: 'p-pass', text: 'INFO' }
                };
                const sev = sevMap[alert.severity] || sevMap['INFO'];

                // Determine state
                const isStale = alert._analyzed_state === 'stale_suspect';
                const stateClass = isStale ? 'p-ser' : 'p-pass';
                const stateText = isStale ? 'STALE' : 'ACTIVE';

                // Set data attributes for filtering
                const sevFilter = alert.severity === 'MAJOR' ? 'crit' :
                                 alert.severity === 'MINOR' ? 'warn' : 'pass';
                row.dataset.sev = sevFilter;
                row.dataset.state = isStale ? 'stale' : 'active';

                row.innerHTML = `
                    <td><span class="pill ${sev.class}"><span class="dot"></span>${sev.text}</span></td>
                    <td>${alert.alert_id || 'N/A'}</td>
                    <td>${alert.resource_name || alert.object_name || 'N/A'}</td>
                    <td>${alert.raised_timestamp ? alert.raised_timestamp.substring(0, 10) : 'N/A'}</td>
                    <td>${alert._duration_human || 'N/A'}</td>
                    <td><span class="pill ${stateClass}"><span class="dot"></span>${stateText}</span></td>
                `;
            });
        }

        // T306: Render quality meter
        function renderQuality() {
            const quality = reportData.collection_quality;
            const total = quality.successful_actions + quality.failed_actions;
            const percent = total > 0 ? Math.round(quality.successful_actions / total * 100) : 0;

            const fill = document.getElementById('qualityMeterFill');
            const val = document.getElementById('qualityMeterVal');
            const detail = document.getElementById('successRateDetail');

            fill.style.width = percent + '%';
            val.textContent = percent;

            const lang = document.body.dataset.lang;
            const successText = lang === 'zh' ? '成功' : 'successful';
            detail.textContent = `${quality.successful_actions}/${total} ${successText}`;

            // Change color based on quality
            if (percent >= 90) {
                fill.className = 'fill f-blue';
            } else if (percent >= 70) {
                fill.className = 'fill f-warn';
            } else {
                fill.className = 'fill f-crit';
            }
        }

        // Render configuration data
        function renderConfiguration() {
            const inventory = reportData.inventory || {};

            // Render appliances
            const appliancesTable = document.getElementById('appliancesTable');
            if (appliancesTable && inventory.appliances) {
                inventory.appliances.forEach(app => {
                    const row = appliancesTable.insertRow();
                    row.innerHTML = `
                        <td>${app.name || 'N/A'}</td>
                        <td>${app.model || 'N/A'}</td>
                        <td>${app.node_count || 0}</td>
                    `;
                });
            }

            // Render nodes
            const nodesTable = document.getElementById('nodesTable');
            if (nodesTable && inventory.nodes) {
                const lang = document.body.dataset.lang;
                inventory.nodes.forEach(node => {
                    const row = nodesTable.insertRow();
                    const typeText = node.is_witness ?
                        (lang === 'zh' ? '见证' : 'Witness') :
                        (lang === 'zh' ? '常规' : 'Regular');
                    row.innerHTML = `
                        <td>${node.name || 'N/A'}</td>
                        <td>${node.slot || 'N/A'}</td>
                        <td>${typeText}</td>
                    `;
                });
            }
        }

        // Render event codes
        function renderEventCodes() {
            const eventCodes = reportData.event_codes || {};
            const eventCodesTable = document.getElementById('eventCodesTable');

            if (eventCodesTable && Object.keys(eventCodes).length > 0) {
                Object.entries(eventCodes).forEach(([code, info]) => {
                    const row = eventCodesTable.insertRow();

                    // Determine severity class
                    const sevMap = {
                        'Critical': 'p-crit',
                        'Major': 'p-crit',
                        'Minor': 'p-warn',
                        'Warning': 'p-warn',
                        'Info': 'p-pass',
                        'Information': 'p-pass'
                    };
                    const sevClass = sevMap[info.severity] || 'p-pass';

                    row.innerHTML = `
                        <td><code style="font-size: 11px; color: var(--series-1);">${code}</code></td>
                        <td>${info.name || 'N/A'}</td>
                        <td><span class="pill ${sevClass}"><span class="dot"></span>${info.severity || 'N/A'}</span></td>
                        <td style="font-size: 12px;">${info.description || 'N/A'}</td>
                    `;
                });
            } else {
                const row = eventCodesTable.insertRow();
                const lang = document.body.dataset.lang;
                const noDataText = lang === 'zh' ? '无事件代码数据' : 'No event code data available';
                row.innerHTML = `<td colspan="4" style="text-align: center; color: var(--muted);">${noDataText}</td>`;
            }
        }

        // Language switcher
        function setupLanguageSwitcher() {
            const buttons = document.querySelectorAll('.lang-btn');
            buttons.forEach(btn => {
                btn.addEventListener('click', () => {
                    const targetLang = btn.dataset.lang;

                    // Update body data-lang
                    document.body.dataset.lang = targetLang;

                    // Update button states
                    buttons.forEach(b => b.classList.remove('active'));
                    btn.classList.add('active');

                    // Update quality detail text
                    const quality = reportData.collection_quality;
                    const total = quality.successful_actions + quality.failed_actions;
                    const successText = targetLang === 'zh' ? '成功' : 'successful';
                    document.getElementById('successRateDetail').textContent = `${quality.successful_actions}/${total} ${successText}`;

                    // Save preference
                    localStorage.setItem('powerstore-report-lang', targetLang);
                });
            });

            // Load saved preference
            try {
                const savedLang = localStorage.getItem('powerstore-report-lang');
                if (savedLang && (savedLang === 'zh' || savedLang === 'en')) {
                    document.body.dataset.lang = savedLang;
                    buttons.forEach(btn => {
                        btn.classList.toggle('active', btn.dataset.lang === savedLang);
                    });
                }
            } catch (e) {
                // localStorage not available
            }
        }

        // Initialize on page load
        window.addEventListener('DOMContentLoaded', () => {
            renderCharts();
            renderActiveAlerts();
            renderQuality();
            setupFilters();
            renderConfiguration();
            renderEventCodes();
            setupLanguageSwitcher();
        });
    </script>
</body>
</html>
"""

    def _render_html(self, data: Dict) -> str:
        """渲染HTML模板"""
        html = self.template

        # T312: Calculate health score
        health = self._calculate_health_score(
            data['alert_summary'],
            data['state_analysis'],
            data['collection_quality']
        )

        # Extract inventory data
        inventory = data.get('inventory', {})
        cluster = inventory.get('cluster', {})

        # 替换简单变量
        replacements = {
            '{{timestamp}}': data['timestamp'],
            '{{total_alerts}}': str(data['alert_summary']['total']),
            '{{active_count}}': str(data['alert_summary']['active_count']),
            '{{stale_count}}': str(len(data['state_analysis']['stale_suspects'])),
            '{{quality_percent}}': str(self._calc_quality_percent(data['collection_quality'])),
            '{{health_score}}': str(health['score']),
            '{{health_level}}': health['level'],
            '{{cluster_name}}': cluster.get('name', 'PowerStore'),
            '{{cluster_id}}': cluster.get('id', 'N/A'),
            '{{node_count}}': str(cluster.get('node_count', 0)),
            '{{psos_version}}': inventory.get('software', {}).get('release_version', 'N/A'),
            '{{encryption_enabled}}': '启用' if cluster.get('is_encryption_enabled') else '未启用',
            '{{service_tag}}': cluster.get('service_tag', 'N/A'),
            '{{event_code_count}}': str(len(data.get('event_codes', {}))),
        }

        for key, value in replacements.items():
            html = html.replace(key, value)

        # 注入JSON数据
        html = html.replace('{{data_json}}', json.dumps(data, ensure_ascii=False))

        return html

    def _calc_quality_percent(self, quality: Dict) -> int:
        """计算采集质量百分比"""
        success = quality.get('successful_actions', 0)
        failed = quality.get('failed_actions', 0)
        total = success + failed

        if total == 0:
            return 0

        return round(success / total * 100)

    def _calculate_health_score(
        self,
        alert_summary: Dict,
        state_analysis: Dict,
        collection_quality: Dict
    ) -> Dict:
        """
        T312: 计算系统健康评分

        算法:
        1. 基础分: 100
        2. 告警扣分:
           - MAJOR: -20分/条
           - MINOR: -10分/条
           - INFO: -5分/条
        3. 长期告警额外扣分: -10分/条
        4. 采集质量加权

        Returns:
            {
                'score': 72,
                'level': '良好'
            }
        """
        base = 100
        penalty = 0

        # 按严重度扣分
        by_severity = alert_summary.get('by_severity', {})
        penalty += by_severity.get('MAJOR', 0) * 20
        penalty += by_severity.get('MINOR', 0) * 10
        penalty += by_severity.get('INFO', 0) * 5

        # 长期告警额外扣分
        stale_count = len(state_analysis.get('stale_suspects', []))
        penalty += stale_count * 10

        # 计算采集质量权重
        quality_percent = self._calc_quality_percent(collection_quality)
        quality_weight = quality_percent / 100.0

        # 计算最终分数
        score = max(0, base - penalty) * quality_weight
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
            'level': level
        }


if __name__ == '__main__':
    print("HTML Report Generator - Ready")
    print("Use from report_generator.py")
