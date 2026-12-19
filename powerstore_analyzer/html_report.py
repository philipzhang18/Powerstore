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
        :root {
            --primary: #0066cc;
            --danger: #dc3545;
            --warning: #ffc107;
            --success: #28a745;
            --info: #17a2b8;
            --dark: #343a40;
            --light: #f8f9fa;
            --border: #dee2e6;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.6;
            color: var(--dark);
            background: var(--light);
        }

        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }

        header {
            background: linear-gradient(135deg, #0066cc 0%, #004999 100%);
            color: white;
            padding: 30px 0;
            margin-bottom: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }

        header h1 {
            font-size: 28px;
            font-weight: 600;
            margin-bottom: 10px;
        }

        header .meta {
            font-size: 14px;
            opacity: 0.9;
        }

        .summary-cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }

        .card {
            background: white;
            border-radius: 8px;
            padding: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }

        .card-title {
            font-size: 14px;
            color: #666;
            margin-bottom: 10px;
            text-transform: uppercase;
            font-weight: 600;
        }

        .card-value {
            font-size: 32px;
            font-weight: 700;
            color: var(--primary);
        }

        .card-label {
            font-size: 12px;
            color: #999;
            margin-top: 5px;
        }

        .card.danger .card-value { color: var(--danger); }
        .card.warning .card-value { color: var(--warning); }
        .card.success .card-value { color: var(--success); }

        .section {
            background: white;
            border-radius: 8px;
            padding: 25px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }

        .section-title {
            font-size: 20px;
            font-weight: 600;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid var(--border);
            color: var(--dark);
        }

        .chart-container {
            position: relative;
            height: 300px;
            margin: 20px 0;
        }

        .alert-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }

        .alert-table th,
        .alert-table td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid var(--border);
        }

        .alert-table th {
            background: var(--light);
            font-weight: 600;
            font-size: 14px;
            color: var(--dark);
        }

        .alert-table tr:hover {
            background: #f8f9fa;
        }

        .badge {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 600;
        }

        .badge-major { background: #dc3545; color: white; }
        .badge-minor { background: #ffc107; color: #000; }
        .badge-info { background: #17a2b8; color: white; }
        .badge-stale { background: #6c757d; color: white; }
        .badge-active { background: #28a745; color: white; }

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

        footer {
            text-align: center;
            padding: 30px 0;
            color: #666;
            font-size: 14px;
        }

        @media (max-width: 768px) {
            .summary-cards {
                grid-template-columns: 1fr;
            }

            .chart-container {
                height: 250px;
            }
        }
    </style>
</head>
<body>
    <header>
        <div class="container">
            <h1>🔍 PowerStore Service Data Analysis Report V2.0</h1>
            <div class="meta">
                <span>报告生成时间: {{timestamp}}</span>
                <span style="margin-left: 20px;">工具版本: V2.0.0 (P1)</span>
            </div>
        </div>
    </header>

    <div class="container">
        <!-- Summary Cards -->
        <div class="summary-cards">
            <div class="card">
                <div class="card-title">总告警数</div>
                <div class="card-value">{{total_alerts}}</div>
                <div class="card-label">历史+当前</div>
            </div>

            <div class="card danger">
                <div class="card-title">ACTIVE告警</div>
                <div class="card-value">{{active_count}}</div>
                <div class="card-label">需要关注</div>
            </div>

            <div class="card warning">
                <div class="card-title">长期ACTIVE</div>
                <div class="card-value">{{stale_count}}</div>
                <div class="card-label">>180天</div>
            </div>

            <div class="card success">
                <div class="card-title">采集质量</div>
                <div class="card-value">{{quality_percent}}%</div>
                <div class="card-label">数据完整性</div>
            </div>
        </div>

        <!-- Charts Section -->
        <div class="section">
            <h2 class="section-title">📊 告警分布</h2>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 30px;">
                <div>
                    <h3 style="font-size: 16px; margin-bottom: 15px; color: #666;">严重度分布</h3>
                    <div class="chart-container">
                        <canvas id="severityChart"></canvas>
                    </div>
                </div>
                <div>
                    <h3 style="font-size: 16px; margin-bottom: 15px; color: #666;">状态分布</h3>
                    <div class="chart-container">
                        <canvas id="stateChart"></canvas>
                    </div>
                </div>
            </div>
        </div>

        <!-- Active Alerts Table -->
        <div class="section">
            <h2 class="section-title">🔴 ACTIVE告警列表</h2>
            <table class="alert-table">
                <thead>
                    <tr>
                        <th>严重度</th>
                        <th>Alert ID</th>
                        <th>资源</th>
                        <th>触发时间</th>
                        <th>持续时间</th>
                        <th>状态</th>
                    </tr>
                </thead>
                <tbody id="activeAlertsTable">
                    <!-- 由JavaScript填充 -->
                </tbody>
            </table>
        </div>

        <!-- Collection Quality -->
        <div class="section">
            <h2 class="section-title">📈 采集质量</h2>
            <div class="quality-bar">
                <div class="quality-bar-fill" id="qualityBar">
                    <!-- 由JavaScript填充 -->
                </div>
            </div>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-top: 20px;">
                <div>
                    <strong>成功动作:</strong> <span id="successActions">0</span>
                </div>
                <div>
                    <strong>失败动作:</strong> <span id="failedActions">0</span>
                </div>
            </div>
        </div>

        <!-- Footer -->
        <footer>
            <p>PowerStore Log Analysis Tool V2.0 - P1</p>
            <p style="margin-top: 5px; font-size: 12px;">Powered by Claude & Dell PowerStore API</p>
        </footer>
    </div>

    <script>
        // 数据注入
        const reportData = {{data_json}};

        // 渲染图表
        function renderCharts() {
            const charts = reportData.charts;

            // 严重度分布饼图
            new Chart(document.getElementById('severityChart'), {
                type: 'doughnut',
                data: {
                    labels: charts.severity_distribution.labels,
                    datasets: [{
                        data: charts.severity_distribution.data,
                        backgroundColor: charts.severity_distribution.colors,
                        borderWidth: 2,
                        borderColor: '#fff'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            position: 'bottom'
                        }
                    }
                }
            });

            // 状态分布柱状图
            new Chart(document.getElementById('stateChart'), {
                type: 'bar',
                data: {
                    labels: charts.state_distribution.labels,
                    datasets: [{
                        label: '告警数量',
                        data: charts.state_distribution.data,
                        backgroundColor: charts.state_distribution.colors,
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

        // 渲染ACTIVE告警表格
        function renderActiveAlerts() {
            const tbody = document.getElementById('activeAlertsTable');
            const stale = reportData.state_analysis.stale_suspects || [];
            const active = reportData.state_analysis.active_details || [];
            const allActive = [...stale, ...active];

            allActive.forEach(alert => {
                const row = tbody.insertRow();
                const severityClass = alert.severity === 'MAJOR' ? 'badge-major' :
                                     alert.severity === 'MINOR' ? 'badge-minor' : 'badge-info';
                const stateClass = alert._analyzed_state === 'stale_suspect' ? 'badge-stale' : 'badge-active';
                const stateText = alert._analyzed_state === 'stale_suspect' ? '🔴 长期' : '✅ 近期';

                row.innerHTML = `
                    <td><span class="badge ${severityClass}">${alert.severity}</span></td>
                    <td>${alert.alert_id}</td>
                    <td>${alert.resource_name || alert.object_name || 'N/A'}</td>
                    <td>${alert.raised_timestamp ? alert.raised_timestamp.substring(0, 10) : 'N/A'}</td>
                    <td>${alert._duration_human || 'N/A'}</td>
                    <td><span class="badge ${stateClass}">${stateText}</span></td>
                `;
            });
        }

        // 渲染采集质量
        function renderQuality() {
            const quality = reportData.collection_quality;
            const total = quality.successful_actions + quality.failed_actions;
            const percent = total > 0 ? Math.round(quality.successful_actions / total * 100) : 0;

            document.getElementById('qualityBar').style.width = percent + '%';
            document.getElementById('qualityBar').textContent = percent + '%';
            document.getElementById('successActions').textContent = quality.successful_actions;
            document.getElementById('failedActions').textContent = quality.failed_actions;
        }

        // 初始化
        window.addEventListener('DOMContentLoaded', () => {
            renderCharts();
            renderActiveAlerts();
            renderQuality();
        });
    </script>
</body>
</html>
"""

    def _render_html(self, data: Dict) -> str:
        """渲染HTML模板"""
        html = self.template

        # 替换简单变量
        replacements = {
            '{{timestamp}}': data['timestamp'],
            '{{total_alerts}}': str(data['alert_summary']['total']),
            '{{active_count}}': str(data['alert_summary']['active_count']),
            '{{stale_count}}': str(len(data['state_analysis']['stale_suspects'])),
            '{{quality_percent}}': str(self._calc_quality_percent(data['collection_quality'])),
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


if __name__ == '__main__':
    print("HTML Report Generator - Ready")
    print("Use from report_generator.py")
