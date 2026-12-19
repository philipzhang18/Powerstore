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
        output_path: Path
    ) -> str:
        """
        生成HTML报告

        Args:
            alert_summary: 告警汇总
            state_analysis: 状态分析
            collection_quality: 采集质量
            output_path: 输出路径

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
<body>
    <div class="container">
        <!-- T302: Unity-style Header -->
        <header class="rep">
            <h1>PowerStore Service Data Analysis Report</h1>
            <p class="sub">
                Cluster <b>PowerStore</b> · Analysis Version <b>V2.0</b>
            </p>
            <div class="meta-row">
                <span class="chip">Report Time <b>{{timestamp}}</b></span>
                <span class="chip">Total Alerts <b>{{total_alerts}}</b></span>
                <span class="chip">ACTIVE Alerts <b>{{active_count}}</b></span>
                <span class="chip">Tool Version <b>V2.0 (P1)</b></span>
            </div>
        </header>

        <!-- T302: TOC Navigation -->
        <nav class="toc">
            <a href="#summary">Summary</a>
            <a href="#alerts">Alerts</a>
            <a href="#charts">Charts</a>
            <a href="#quality">Quality</a>
        </nav>

        <!-- T304: KPI Tiles Section -->
        <section id="summary">
            <h2>Executive Summary <span class="eng">Overview</span></h2>
            <p class="sec-note">
                Key metrics and health indicators extracted from PowerStore service data
            </p>

            <div class="kpis">
                <div class="tile">
                    <div class="label">Total Alerts</div>
                    <div class="value">{{total_alerts}}<small>条</small></div>
                    <div class="foot">历史+当前</div>
                </div>

                <div class="tile crit">
                    <div class="label">ACTIVE Alerts</div>
                    <div class="value">{{active_count}}</div>
                    <div class="foot">需要关注</div>
                </div>

                <div class="tile warn">
                    <div class="label">Long-term ACTIVE</div>
                    <div class="value">{{stale_count}}<small>条</small></div>
                    <div class="foot">&gt;180 days</div>
                </div>

                <div class="tile good">
                    <div class="label">Collection Quality</div>
                    <div class="value">{{quality_percent}}<small>%</small></div>
                    <div class="foot">数据完整性</div>
                </div>

                <div class="tile good">
                    <div class="label">System Health</div>
                    <div class="value">{{health_score}}<small>分</small></div>
                    <div class="foot">{{health_level}}</div>
                </div>

                <div class="tile">
                    <div class="label">Data Window</div>
                    <div class="value">30<small>d</small></div>
                    <div class="foot">Analysis Period</div>
                </div>
            </div>
        </section>

        <!-- T306: Quality Meter Rows -->
        <section id="quality">
            <h2>Collection Quality <span class="eng">Data Integrity</span></h2>
            <p class="sec-note">
                PowerStore service data collection quality metrics
            </p>

            <div class="meter-row">
                <div class="meter-name">
                    Collection Success Rate
                    <small id="successRateDetail">0/0 successful</small>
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
            <h2>Alert Distribution <span class="eng">Analysis</span></h2>
            <p class="sec-note">
                Severity and state distribution of PowerStore alerts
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
            <h2>ACTIVE Alerts <span class="eng">Current Issues</span></h2>
            <p class="sec-note">
                All active alerts requiring attention
            </p>

            <div class="filters" role="group" aria-label="Filter by severity">
                <button data-filter="all" aria-pressed="true">All (<span id="filterAllCount">0</span>)</button>
                <button data-filter="crit">MAJOR (<span id="filterCritCount">0</span>)</button>
                <button data-filter="warn">MINOR (<span id="filterWarnCount">0</span>)</button>
                <button data-filter="pass">INFO (<span id="filterPassCount">0</span>)</button>
                <button data-filter="stale">STALE (<span id="filterStaleCount">0</span>)</button>
            </div>

            <table class="alert-table">
                <thead>
                    <tr>
                        <th>Severity</th>
                        <th>Alert ID</th>
                        <th>Resource</th>
                        <th>Raised Time</th>
                        <th>Duration</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody id="activeAlertsTable">
                    <!-- Filled by JavaScript -->
                </tbody>
            </table>
        </section>

        <!-- T316: Footer -->
        <footer class="rep">
            <p>
                <b>PowerStore Log Analysis Tool V2.0</b> · P1 HTML Report<br>
                Generated: {{timestamp}}<br>
                Tool Version: V2.0.0 (Unity Style Implementation)
            </p>
            <p style="margin-top: 8px; font-size: 11px;">
                Powered by Claude & Dell PowerStore API ·
                Data Sources: alert.json, inventory.json, metrics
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
            detail.textContent = `${quality.successful_actions}/${total} successful`;

            // Change color based on quality
            if (percent >= 90) {
                fill.className = 'fill f-blue';
            } else if (percent >= 70) {
                fill.className = 'fill f-warn';
            } else {
                fill.className = 'fill f-crit';
            }
        }

        // Initialize on page load
        window.addEventListener('DOMContentLoaded', () => {
            renderCharts();
            renderActiveAlerts();
            renderQuality();
            setupFilters();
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

        # 替换简单变量
        replacements = {
            '{{timestamp}}': data['timestamp'],
            '{{total_alerts}}': str(data['alert_summary']['total']),
            '{{active_count}}': str(data['alert_summary']['active_count']),
            '{{stale_count}}': str(len(data['state_analysis']['stale_suspects'])),
            '{{quality_percent}}': str(self._calc_quality_percent(data['collection_quality'])),
            '{{health_score}}': str(health['score']),
            '{{health_level}}': health['level'],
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
