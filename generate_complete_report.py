"""Complete Report Generator - HTML + Markdown

生成完整的分析报告（HTML + Markdown）
"""

from pathlib import Path
from datetime import datetime, timezone
import sys
import json

sys.path.insert(0, str(Path(__file__).parent.parent))

from powerstore_analyzer.parsers.alerts import AlertParser
from powerstore_analyzer.parsers.alert_state import AlertStateAnalyzer
from powerstore_analyzer.parsers.collection_quality import CollectionQualityAnalyzer
from powerstore_analyzer.parsers.inventory import InventoryParser
from powerstore_analyzer.html_report import HTMLReportGenerator
from powerstore_analyzer.event_codes import EVENT_CODE_REGISTRY


def generate_full_report(
    base_path: Path,
    collection_time: datetime,
    output_dir: Path
):
    """
    生成完整报告

    Args:
        base_path: service data解压路径
        collection_time: 采集时间
        output_dir: 输出目录
    """
    print("=" * 60)
    print("PowerStore Complete Report Generator V2.0")
    print("=" * 60)
    print()

    # 路径设置
    mgmt_alert_path = base_path / "node_a/config_capture_management_data/alert.json"
    inventory_path = base_path / "inventory.json"

    # 1. 解析告警
    print("[1/5] 解析告警...")
    parser = AlertParser()
    alert_summary = parser.parse_file(mgmt_alert_path)
    print(f"  ✓ 解析 {alert_summary['total']} 条告警")

    # 2. 分析状态
    print("[2/5] 分析告警状态...")
    analyzer = AlertStateAnalyzer(collection_time)
    active_alerts = [a for a in alert_summary['all_alerts'] if a['alert_state'] == 'ACTIVE']
    state_analysis = analyzer.analyze_alerts(active_alerts)
    print(f"  ✓ 长期ACTIVE: {len(state_analysis['stale_suspects'])} 条")
    print(f"  ✓ 近期ACTIVE: {len(state_analysis['active_details'])} 条")

    # 3. 分析采集质量
    print("[3/5] 分析采集质量...")
    quality_analyzer = CollectionQualityAnalyzer()
    collection_quality = quality_analyzer.analyze_collection(inventory_path)
    success_rate = collection_quality['successful_actions'] / (
        collection_quality['successful_actions'] + collection_quality['failed_actions']
    ) * 100 if (collection_quality['successful_actions'] + collection_quality['failed_actions']) > 0 else 0
    print(f"  ✓ 成功率: {success_rate:.1f}% ({collection_quality['successful_actions']}/{collection_quality['successful_actions'] + collection_quality['failed_actions']})")

    # 4. 解析配置信息
    print("[4/5] 解析系统配置...")
    inventory_parser = InventoryParser()
    inventory_data = inventory_parser.parse_file(inventory_path)
    print(f"  ✓ 集群: {inventory_data['cluster']['name']}")
    print(f"  ✓ 节点数: {inventory_data['cluster']['node_count']}")
    print(f"  ✓ 软件版本: {inventory_data['software']['release_version']}")

    # 5. 生成HTML报告
    print("[5/5] 生成HTML报告...")
    html_generator = HTMLReportGenerator()
    html_path = output_dir / "powerstore_analysis_report_v2_html.html"
    html_generator.generate_html_report(
        alert_summary,
        state_analysis,
        collection_quality,
        html_path,
        inventory_data=inventory_data,
        event_code_registry=EVENT_CODE_REGISTRY
    )
    print(f"  ✓ HTML报告: {html_path}")

    # 保存JSON数据（供调试）
    json_path = output_dir / "powerstore_analysis_data_v2.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump({
            'alert_summary': {
                'total': alert_summary['total'],
                'active_count': alert_summary['active_count'],
                'cleared_count': alert_summary['cleared_count'],
                'by_severity': alert_summary['by_severity'],
                'by_state': alert_summary['by_state'],
            },
            'state_analysis': {
                'stale_suspects_count': len(state_analysis['stale_suspects']),
                'active_details_count': len(state_analysis['active_details']),
            },
            'collection_quality': collection_quality,
        }, f, ensure_ascii=False, indent=2)
    print(f"  ✓ JSON数据: {json_path}")

    print()
    print("=" * 60)
    print("✅ 报告生成完成！")
    print("=" * 60)
    print()
    print(f"📄 HTML报告: {html_path}")
    print(f"📊 JSON数据: {json_path}")
    print()


if __name__ == '__main__':
    # Windows GBK编码问题修复
    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    # 配置
    base_path = Path(r"D:\AI\PowerStore_log_analysis\tmp\probe_extract\powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data")
    collection_time = datetime(2026, 10, 14, 1, 19, 40, tzinfo=timezone.utc)
    output_dir = Path("output")

    # 生成报告
    generate_full_report(base_path, collection_time, output_dir)
