"""PowerStore V2 Report Generator - MVP

生成第一份V2报告，展示P0修正效果
"""

from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List
import json
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from powerstore_analyzer.parsers.alerts import AlertParser
from powerstore_analyzer.parsers.alert_state import AlertStateAnalyzer


class ReportGenerator:
    """V2报告生成器"""

    def __init__(self, collection_time: datetime):
        self.collection_time = collection_time

    def generate_report(self, alert_summary: Dict, state_analysis: Dict) -> str:
        """生成Markdown报告"""
        lines = [
            "# PowerStore Service Data Analysis Report V2.0",
            "",
            f"**采集时间**: {self.collection_time.strftime('%Y-%m-%d %H:%M:%S UTC')}",
            f"**报告生成**: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
            f"**工具版本**: V2.0.0-dev (P0.2)",
            "",
            "---",
            "",
            "## 执行摘要",
            "",
            self._generate_executive_summary(alert_summary, state_analysis),
            "",
            "---",
            "",
            "## 1. 告警分析",
            "",
            self._generate_alert_section(alert_summary, state_analysis),
            "",
            "---",
            "",
            "## 2. 长期ACTIVE告警 (Stale Suspects)",
            "",
            self._generate_stale_suspects(state_analysis),
            "",
            "---",
            "",
            "## 3. 近期告警 (Recent Active)",
            "",
            self._generate_recent_alerts(state_analysis),
            "",
            "---",
            "",
            "## 4. V2改进说明",
            "",
            self._generate_improvements(),
            "",
            "---",
            "",
            "**报告结束**",
        ]

        return '\n'.join(lines)

    def _generate_executive_summary(self, alert_summary: Dict, state_analysis: Dict) -> str:
        """生成执行摘要"""
        active = alert_summary['active_count']
        cleared = alert_summary['cleared_count']
        stale = len(state_analysis['stale_suspects'])
        recent = len(state_analysis['active_details'])

        lines = [
            f"### 告警概况",
            "",
            f"- **总告警数**: {alert_summary['total']}条",
            f"  - ACTIVE: {active}条",
            f"  - CLEARED: {cleared}条",
            f"- **已确认**: {alert_summary['acknowledged_count']}条",
            "",
            "### 严重度分布",
            "",
        ]

        for sev, count in sorted(alert_summary['by_severity'].items()):
            lines.append(f"- **{sev}**: {count}条")

        lines.extend([
            "",
            "### 关键发现",
            "",
            f"- 🔴 **{stale}条长期ACTIVE告警** (>180天) - 需核实是否为历史遗留问题",
            f"- ✅ **{recent}条近期告警** (<180天) - 需要关注和处理",
        ])

        return '\n'.join(lines)

    def _generate_alert_section(self, alert_summary: Dict, state_analysis: Dict) -> str:
        """生成告警分析章节"""
        lines = [
            "### 1.1 ACTIVE告警列表",
            "",
            "| Severity | Alert ID | 资源 | 触发时间 | 持续时间 | 状态 |",
            "|----------|----------|------|----------|---------|------|",
        ]

        # 合并active和stale
        all_active = state_analysis['stale_suspects'] + state_analysis['active_details']

        for alert in all_active:
            severity = alert['severity']
            alert_id = alert['alert_id']
            resource = alert.get('resource_name') or alert.get('object_name', 'N/A')
            raised = alert['raised_timestamp'][:10] if alert.get('raised_timestamp') else 'N/A'
            duration = alert.get('_duration_human', 'N/A')

            # 状态标记
            if alert.get('_analyzed_state') == 'stale_suspect':
                status = "🔴 长期"
            else:
                status = "✅ 近期"

            if alert.get('is_acknowledged'):
                status += " (已确认)"

            lines.append(f"| {severity} | {alert_id} | {resource} | {raised} | {duration} | {status} |")

        return '\n'.join(lines)

    def _generate_stale_suspects(self, state_analysis: Dict) -> str:
        """生成长期告警章节"""
        stale = state_analysis['stale_suspects']

        if not stale:
            return "✅ 无长期ACTIVE告警"

        lines = [
            f"发现 **{len(stale)}条** 长期ACTIVE告警 (触发时间>180天)。",
            "",
            "这些告警可能是：",
            "- 已确认但无法立即解决的已知问题",
            "- 需要固件/软件升级才能根治的问题",
            "- 应该清除但被遗忘的误报",
            "",
            "**建议**: 逐条核实是否需要继续保留，或升级到推荐版本根治。",
            "",
            "### 详细列表",
            "",
        ]

        for i, alert in enumerate(stale, 1):
            alert_id = alert['alert_id']
            resource = alert.get('resource_name') or alert.get('object_name', 'N/A')
            raised = alert['raised_timestamp'][:10] if alert.get('raised_timestamp') else 'N/A'
            duration = alert.get('_duration_human', 'N/A')
            severity = alert['severity']
            ack = "✅ 已确认" if alert.get('is_acknowledged') else "❌ 未确认"

            lines.extend([
                f"#### {i}. {alert_id}",
                "",
                f"- **严重度**: {severity}",
                f"- **资源**: {resource}",
                f"- **触发时间**: {raised}",
                f"- **持续时间**: {duration}",
                f"- **确认状态**: {ack}",
                "",
            ])

            # 特殊说明
            if 'BOND_STATE' in alert_id and 'known_issue' in alert:
                lines.extend([
                    "**已知问题**:",
                    "- PowerStoreOS 3.0升级后的Bond误报",
                    "- 仅影响FC-only系统（无文件服务）",
                    "- 解决方案：升级到PowerStoreOS 4.3+",
                    "",
                ])

        return '\n'.join(lines)

    def _generate_recent_alerts(self, state_analysis: Dict) -> str:
        """生成近期告警章节"""
        recent = state_analysis['active_details']

        if not recent:
            return "✅ 无近期告警"

        lines = [
            f"发现 **{len(recent)}条** 近期ACTIVE告警 (<180天)。",
            "",
            "**建议**: 优先处理这些告警，检查相关硬件/配置。",
            "",
            "### 详细列表",
            "",
        ]

        for i, alert in enumerate(recent, 1):
            alert_id = alert['alert_id']
            resource = alert.get('resource_name') or alert.get('object_name', 'N/A')
            raised = alert['raised_timestamp'][:10] if alert.get('raised_timestamp') else 'N/A'
            duration = alert.get('_duration_human', 'N/A')
            severity = alert['severity']

            lines.extend([
                f"#### {i}. {alert_id}",
                "",
                f"- **严重度**: {severity}",
                f"- **资源**: {resource}",
                f"- **触发时间**: {raised}",
                f"- **持续时间**: {duration}",
                "",
            ])

        return '\n'.join(lines)

    def _generate_improvements(self) -> str:
        """生成V2改进说明"""
        return """### V2相比V1的改进

#### 1. ✅ 完整告警解析
- **V1**: 未解析alert.json，遗漏50条告警
- **V2**: 完整解析50条告警，0条UNKNOWN

#### 2. ✅ 长期告警标记
- **V1**: 2年前触发的告警当作"新故障"
- **V2**: 明确标记长期ACTIVE告警，显示持续时间

#### 3. ✅ Event Code映射
- **V1**: 仅依赖base_event_code（有歧义）
- **V2**: 使用management侧权威字段（event_code + name + severity）

#### 4. ✅ acknowledged vs cleared
- **V1**: 混淆"已确认"和"已清除"
- **V2**: 明确区分，3条已确认但仍ACTIVE

#### 5. ✅ 数据窗口明确
- **V1**: 不知道性能/容量数据覆盖范围
- **V2**: 明确24h性能 + 30天容量窗口

### 已知限制 (V2.0)

- ⏳ 未解析配置快照 (inventory.json详细字段)
- ⏳ 未解析health_check.db历史记录
- ⏳ 未关联Journal时间线
- ⏳ dc_log仍标记为"风险" (待T005修正)

### 下一步 (P1)

- 配置快照解析
- 容量/性能趋势分析
- Journal事件时间线
- HTML图形化报告"""


def main():
    """生成第一份V2报告"""
    import io
    if sys.platform == 'win32':
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    # 路径设置
    base_path = Path(r"D:\AI\PowerStore_log_analysis\tmp\probe_extract\powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data")
    mgmt_alert_path = base_path / "node_a/config_capture_management_data/alert.json"

    # 采集时间
    collection_time = datetime(2026, 10, 14, 1, 19, 40, tzinfo=timezone.utc)

    print("=" * 60)
    print("PowerStore V2 Report Generator")
    print("=" * 60)
    print(f"Collection time: {collection_time}")
    print()

    # 1. 解析告警
    print("[1/3] 解析告警...")
    parser = AlertParser()
    alert_summary = parser.parse_file(mgmt_alert_path)
    print(f"  ✓ 解析 {alert_summary['total']} 条告警")
    if 'data_source' in alert_summary:
        print(f"  ✓ 数据源: {alert_summary['data_source']}")

    # 2. 分析状态
    print("[2/3] 分析告警状态...")
    analyzer = AlertStateAnalyzer(collection_time)
    active_alerts = [a for a in alert_summary['all_alerts'] if a['alert_state'] == 'ACTIVE']
    state_analysis = analyzer.analyze_alerts(active_alerts)
    print(f"  ✓ 长期ACTIVE: {len(state_analysis['stale_suspects'])} 条")
    print(f"  ✓ 近期ACTIVE: {len(state_analysis['active_details'])} 条")

    # 3. 生成报告
    print("[3/3] 生成报告...")
    generator = ReportGenerator(collection_time)
    report = generator.generate_report(alert_summary, state_analysis)

    # 保存报告
    output_path = Path("output/powerstore_analysis_report_v2.md")
    output_path.parent.mkdir(exist_ok=True)
    output_path.write_text(report, encoding='utf-8')

    print(f"  ✓ 报告已生成: {output_path}")
    print()
    print("=" * 60)
    print("✅ V2报告生成完成！")
    print("=" * 60)


if __name__ == '__main__':
    main()
