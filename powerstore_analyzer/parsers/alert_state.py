"""Alert state analyzer - T010

分析告警状态，标记长期ACTIVE告警
"""

from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional
from pathlib import Path


class AlertStateAnalyzer:
    """告警状态分析器"""

    def __init__(self, collection_time: Optional[datetime] = None):
        """
        Args:
            collection_time: 采集时间（UTC），用于计算告警持续时间
                           如果为None，使用当前时间
        """
        self.collection_time = collection_time or datetime.now(timezone.utc)

    def analyze_alert_state(self, alert: Dict) -> str:
        """
        分析告警状态

        状态定义：
        - active: ACTIVE且近期触发（<30天）
        - stale_suspect: ACTIVE但触发时间久远（>180天），可能陈旧
        - needs_verification: ACTIVE且已确认但未清除（>90天），需核实
        - historical: CLEARED状态

        Args:
            alert: 解析后的告警字典

        Returns:
            状态字符串
        """
        alert_state = alert.get('alert_state', 'UNKNOWN')

        # CLEARED状态 - 历史告警
        if alert_state == 'CLEARED':
            return 'historical'

        # 非ACTIVE状态
        if alert_state != 'ACTIVE':
            return 'unknown'

        # ACTIVE状态 - 分析持续时间
        raised_ts = alert.get('raised_timestamp')
        if not raised_ts:
            return 'active_no_timestamp'

        try:
            raised_dt = datetime.fromisoformat(raised_ts)
            if raised_dt.tzinfo is None:
                raised_dt = raised_dt.replace(tzinfo=timezone.utc)

            # 计算持续时间
            duration = self.collection_time - raised_dt
            days = duration.days

            is_acknowledged = alert.get('is_acknowledged', False)

            # 判断状态
            if days > 180:  # 超过6个月
                return 'stale_suspect'
            elif days > 90 and is_acknowledged:  # 超过3个月且已确认但未清除
                return 'needs_verification'
            else:
                return 'active'

        except Exception:
            return 'active_parse_error'

    def analyze_alerts(self, alerts: List[Dict]) -> Dict:
        """
        批量分析告警

        Args:
            alerts: 告警列表

        Returns:
            分析结果统计
        """
        results = {
            'by_state': {},
            'active_details': [],
            'stale_suspects': [],
            'needs_verification': [],
        }

        for alert in alerts:
            state = self.analyze_alert_state(alert)
            results['by_state'][state] = results['by_state'].get(state, 0) + 1

            # 增强告警信息
            alert_enhanced = alert.copy()
            alert_enhanced['_analyzed_state'] = state

            # 计算持续天数
            if alert.get('raised_timestamp'):
                try:
                    raised_dt = datetime.fromisoformat(alert['raised_timestamp'])
                    if raised_dt.tzinfo is None:
                        raised_dt = raised_dt.replace(tzinfo=timezone.utc)
                    duration = self.collection_time - raised_dt
                    alert_enhanced['_duration_days'] = duration.days
                    alert_enhanced['_duration_human'] = self._humanize_duration(duration)
                except Exception:
                    pass

            # 分类存储
            if state == 'active':
                results['active_details'].append(alert_enhanced)
            elif state == 'stale_suspect':
                results['stale_suspects'].append(alert_enhanced)
            elif state == 'needs_verification':
                results['needs_verification'].append(alert_enhanced)

        return results

    def _humanize_duration(self, duration: timedelta) -> str:
        """
        人性化显示持续时间

        Examples:
            - "2 days"
            - "3 months 5 days"
            - "1 year 2 months"
        """
        days = duration.days

        if days < 30:
            return f"{days} days"
        elif days < 365:
            months = days // 30
            remaining_days = days % 30
            if remaining_days > 0:
                return f"{months} months {remaining_days} days"
            return f"{months} months"
        else:
            years = days // 365
            remaining_days = days % 365
            months = remaining_days // 30
            if months > 0:
                return f"{years} year{'s' if years > 1 else ''} {months} months"
            return f"{years} year{'s' if years > 1 else ''}"

    def generate_report(self, analysis: Dict) -> str:
        """
        生成告警状态分析报告

        Args:
            analysis: analyze_alerts()的返回结果

        Returns:
            Markdown格式报告
        """
        lines = [
            "# Alert State Analysis Report",
            "",
            f"**Collection Time**: {self.collection_time.isoformat()}",
            "",
            "## Summary",
            "",
        ]

        # 统计
        by_state = analysis['by_state']
        total = sum(by_state.values())
        lines.append(f"- **Total analyzed**: {total}")
        for state, count in sorted(by_state.items()):
            lines.append(f"- **{state}**: {count}")

        # Stale suspects
        if analysis['stale_suspects']:
            lines.extend([
                "",
                "## 🔴 Stale Suspect Alerts (Long-term ACTIVE)",
                "",
                "These alerts have been ACTIVE for >180 days. May be:",
                "- Acknowledged but never resolved",
                "- Known issues that cannot be fixed immediately",
                "- False positives that should be cleared",
                "",
                "| Alert ID | Object | Raised | Duration | Acknowledged |",
                "|----------|--------|--------|----------|--------------|",
            ])

            for alert in analysis['stale_suspects']:
                lines.append(
                    f"| {alert['alert_id']} | {alert['object_name']} | "
                    f"{alert['raised_timestamp'][:10]} | {alert.get('_duration_human', 'N/A')} | "
                    f"{'✅' if alert['is_acknowledged'] else '❌'} |"
                )

        # Needs verification
        if analysis['needs_verification']:
            lines.extend([
                "",
                "## ⚠️ Needs Verification",
                "",
                "These alerts were acknowledged >90 days ago but still ACTIVE:",
                "",
                "| Alert ID | Object | Raised | Duration | Acknowledged Date |",
                "|----------|--------|--------|----------|-------------------|",
            ])

            for alert in analysis['needs_verification']:
                ack_date = alert.get('acknowledged_timestamp', 'N/A')[:10] if alert.get('acknowledged_timestamp') else 'N/A'
                lines.append(
                    f"| {alert['alert_id']} | {alert['object_name']} | "
                    f"{alert['raised_timestamp'][:10]} | {alert.get('_duration_human', 'N/A')} | "
                    f"{ack_date} |"
                )

        # Active (recent)
        if analysis['active_details']:
            lines.extend([
                "",
                "## ✅ Active Alerts (Recent)",
                "",
                "These alerts were raised within the last 180 days:",
                "",
                "| Alert ID | Severity | Object | Raised | Duration |",
                "|----------|----------|--------|--------|----------|",
            ])

            for alert in analysis['active_details']:
                lines.append(
                    f"| {alert['alert_id']} | {alert['severity']} | {alert['object_name']} | "
                    f"{alert['raised_timestamp'][:10]} | {alert.get('_duration_human', 'N/A')} |"
                )

        return '\n'.join(lines)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent.parent))

    # Windows GBK编码问题修复
    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    from powerstore_analyzer.parsers.alerts import AlertParser

    # 测试alert state analyzer
    sample_path = Path(r"D:\AI\PowerStore_log_analysis\tmp\probe_extract\powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data\node_a\config_capture_management_internal_data\alert.json")

    if not sample_path.exists():
        print(f"Sample file not found: {sample_path}")
        sys.exit(1)

    # 解析告警
    parser = AlertParser()
    summary = parser.parse_file(sample_path)

    # 分析状态（采集时间：2026-10-14）
    collection_time = datetime(2026, 10, 14, 1, 19, 40, tzinfo=timezone.utc)
    analyzer = AlertStateAnalyzer(collection_time)

    # 只分析ACTIVE告警
    active_alerts = [a for a in summary['all_alerts'] if a['alert_state'] == 'ACTIVE']
    analysis = analyzer.analyze_alerts(active_alerts)

    print("PowerStore Alert State Analysis Test")
    print("=" * 60)
    print(f"Collection time: {collection_time.isoformat()}")
    print(f"\nTotal ACTIVE alerts: {len(active_alerts)}")
    print(f"\nBy analyzed state:")
    for state, count in analysis['by_state'].items():
        print(f"  {state}: {count}")

    print(f"\n🔴 Stale Suspects ({len(analysis['stale_suspects'])}):")
    for alert in analysis['stale_suspects']:
        print(f"  - {alert['alert_id']} ({alert['object_name']})")
        print(f"    Raised: {alert['raised_timestamp'][:10]}")
        print(f"    Duration: {alert.get('_duration_human', 'N/A')}")
        print(f"    Acknowledged: {'✅' if alert['is_acknowledged'] else '❌'}")

    # 生成报告
    report = analyzer.generate_report(analysis)
    report_path = Path("tmp/alert_state_analysis.md")
    report_path.parent.mkdir(exist_ok=True)
    report_path.write_text(report, encoding='utf-8')
    print(f"\n✅ Report generated: {report_path}")
