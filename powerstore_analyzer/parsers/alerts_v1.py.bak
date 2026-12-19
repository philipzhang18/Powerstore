"""Alert parser for PowerStore

解析 alert.json，输出规范化的 Evidence 和 Finding
"""

from datetime import datetime, timezone
from typing import Dict, List, Optional, Any
from pathlib import Path
import json
import sys

# 添加父目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from powerstore_analyzer.event_codes import lookup_event_code


class AlertParser:
    """PowerStore alert.json 解析器"""

    def __init__(self):
        self.alerts_raw = []
        self.alerts_parsed = []

    def parse_file(self, alert_json_path: Path) -> Dict:
        """
        解析 alert.json 文件

        Args:
            alert_json_path: alert.json 文件路径

        Returns:
            解析结果字典，包含统计和详细告警列表
        """
        with open(alert_json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # PowerStore的结构是 {"data": [...]}
        if isinstance(data, dict) and 'data' in data:
            self.alerts_raw = data['data']
        elif isinstance(data, list):
            self.alerts_raw = data
        else:
            self.alerts_raw = []

        # 解析每条告警
        self.alerts_parsed = [self._parse_alert(alert) for alert in self.alerts_raw]

        # 生成统计
        return self._generate_summary()

    def _parse_alert(self, alert: Dict) -> Dict:
        """
        解析单条告警

        PowerStore字段映射：
        - alert_state: ACTIVE / CLEARED
        - base_event_code: 整数Event Code
        - is_acknowledged: bool
        - raised_timestamp / cleared_timestamp
        """
        base_event_code = alert.get('base_event_code', 0)

        # 尝试提取完整 event_code（management 侧 alert.json 含 'event_code' 字段，如 '0x01807A03'）
        event_code = None
        ec_raw = alert.get('event_code')
        if ec_raw:
            try:
                event_code = int(str(ec_raw), 16) if isinstance(ec_raw, str) else int(ec_raw)
            except (ValueError, TypeError):
                event_code = None

        # 查询Event Code信息
        # 优先用完整 event_code 精确匹配；仅有 base_event_code 时回退族匹配
        event_info = lookup_event_code(base_event_code, event_code)

        # 若 management 侧直接提供权威字段（name / description_l10n / severity），优先采用（最准确）
        if alert.get('name') and alert.get('description_l10n'):
            event_info = dict(event_info)
            event_info['alert_id'] = alert.get('name')
            event_info['message'] = alert.get('description_l10n')
            if alert.get('title_l10n'):
                event_info['title'] = alert.get('title_l10n')
            if alert.get('severity'):
                event_info['severity'] = str(alert.get('severity')).upper()
            event_info['_match_note'] = "Used authoritative fields from alert.json (management side)"

        # 解析时间戳
        raised_ts = self._parse_timestamp(alert.get('raised_timestamp'))
        cleared_ts = self._parse_timestamp(alert.get('cleared_timestamp'))
        generated_ts = self._parse_timestamp(alert.get('generated_timestamp'))
        ack_ts = self._parse_timestamp(alert.get('acknowledged_timestamp'))

        # 判断告警状态（internal 侧用 'alert_state'，management 侧用 'state'）
        alert_state = alert.get('alert_state') or alert.get('state', 'UNKNOWN')
        is_acknowledged = alert.get('is_acknowledged', False)

        # 合并PowerStore原始字段和Event Code信息
        parsed = {
            # 核心标识
            'id': alert.get('id'),
            'sequence_number': alert.get('sequence_number'),

            # Event Code信息（官方）
            'base_event_code': base_event_code,
            'base_event_code_hex': f"0x{base_event_code:08X}",
            'alert_id': event_info['alert_id'],
            'severity': event_info['severity'],  # 使用官方severity
            'message': event_info['message'],
            'system_impact': event_info.get('system_impact'),
            'kb': event_info.get('kb'),
            'resolution': event_info.get('resolution'),
            'known_issue': event_info.get('known_issue'),

            # 状态
            'alert_state': alert_state,
            'is_acknowledged': is_acknowledged,
            'acknowledged_severity': alert.get('acknowledged_severity'),  # 保留作为对照

            # 时间
            'raised_timestamp': raised_ts,
            'cleared_timestamp': cleared_ts,
            'generated_timestamp': generated_ts,
            'acknowledged_timestamp': ack_ts,

            # 资源
            'appliance_id': alert.get('appliance_id'),
            'node_id': alert.get('node_id'),
            'object_id': alert.get('object_id'),
            'object_name': alert.get('object_name'),

            # 元数据
            '_event_code_match': event_info.get('_match_note'),
            '_original_code': event_info.get('_original_code'),
            '_registry_status': event_info.get('_registry_status', 'documented'),
        }

        return parsed

    def _parse_timestamp(self, ts_str: Optional[str]) -> Optional[str]:
        """
        解析时间戳

        PowerStore格式: "2024-04-10 03:22:11.946154+00:00"
        """
        if not ts_str:
            return None

        try:
            # 尝试解析ISO格式
            if 'T' in ts_str:
                dt = datetime.fromisoformat(ts_str.replace('Z', '+00:00'))
            else:
                # 空格分隔的格式
                dt = datetime.fromisoformat(ts_str)

            # 统一为UTC ISO格式
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=timezone.utc)

            return dt.isoformat()
        except Exception:
            return ts_str  # 保留原始字符串

    def _generate_summary(self) -> Dict:
        """
        生成告警汇总统计
        """
        total = len(self.alerts_parsed)

        by_state = {}
        by_severity = {}
        active_alerts = []
        acknowledged_count = 0

        for alert in self.alerts_parsed:
            state = alert['alert_state']
            severity = alert['severity']

            by_state[state] = by_state.get(state, 0) + 1
            by_severity[severity] = by_severity.get(severity, 0) + 1

            if alert['is_acknowledged']:
                acknowledged_count += 1

            if state == 'ACTIVE':
                active_alerts.append({
                    'id': alert['id'],
                    'alert_id': alert['alert_id'],
                    'severity': severity,
                    'object_name': alert['object_name'],
                    'raised_timestamp': alert['raised_timestamp'],
                    'is_acknowledged': alert['is_acknowledged'],
                })

        return {
            'total': total,
            'by_state': by_state,
            'by_severity': by_severity,
            'active_count': by_state.get('ACTIVE', 0),
            'cleared_count': by_state.get('CLEARED', 0),
            'acknowledged_count': acknowledged_count,
            'active_alerts': active_alerts,
            'all_alerts': self.alerts_parsed,
        }


if __name__ == '__main__':
    import sys
    # Windows GBK编码问题修复
    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    # 测试alert parser
    sample_path = Path(r"D:\AI\PowerStore_log_analysis\tmp\probe_extract\powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data\node_a\config_capture_management_internal_data\alert.json")

    if not sample_path.exists():
        print(f"Sample file not found: {sample_path}")
        sys.exit(1)

    parser = AlertParser()
    summary = parser.parse_file(sample_path)

    print("PowerStore Alert Parser Test")
    print("=" * 60)
    print(f"Total alerts: {summary['total']}")
    print(f"ACTIVE: {summary['active_count']}")
    print(f"CLEARED: {summary['cleared_count']}")
    print(f"Acknowledged: {summary['acknowledged_count']}")
    print(f"\nBy severity: {summary['by_severity']}")

    print(f"\nACTIVE Alerts ({summary['active_count']}):")
    print("-" * 60)
    for alert in summary['active_alerts']:
        print(f"\n[{alert['severity']}] {alert['alert_id']}")
        print(f"  Object: {alert['object_name']}")
        print(f"  Raised: {alert['raised_timestamp'][:19]}")
        print(f"  Acknowledged: {'✅' if alert['is_acknowledged'] else '❌'}")
