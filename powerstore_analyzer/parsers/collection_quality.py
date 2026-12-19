"""Collection Quality Analyzer - T005

分析dc_log采集质量，不作为设备风险指标
"""

from pathlib import Path
from typing import Dict, List
import re


class CollectionQualityAnalyzer:
    """采集质量分析器"""

    def __init__(self):
        self.quality_issues = []
        self.collection_stats = {}

    def analyze_collection(self, inventory_path: Path, dc_log_path: Path = None) -> Dict:
        """
        分析采集质量（优先使用inventory.json的准确统计）

        Args:
            inventory_path: inventory.json路径
            dc_log_path: dc_log.log路径（可选，用于补充信息）

        Returns:
            质量报告字典
        """
        result = {
            'status': 'unknown',
            'successful_actions': 0,
            'failed_actions': 0,
            'quality_level': 'unknown',
        }

        # 1. 优先从inventory.json读取准确统计
        if inventory_path and inventory_path.exists():
            try:
                import json
                with open(inventory_path, 'r', encoding='utf-8') as f:
                    inventory = json.load(f)

                if 'data_collection_info' in inventory:
                    info = inventory['data_collection_info']
                    result['successful_actions'] = info.get('successful_actions', 0)
                    result['failed_actions'] = info.get('failed_actions', 0)
                    result['collection_time'] = sum(info.get('state_times', {}).values())
                    result['status'] = 'analyzed'
                    result['quality_level'] = self._assess_quality(result)
                    result['source'] = 'inventory.json'
            except Exception as e:
                result['error'] = str(e)

        # 2. Fallback: 从dc_log估算（如果inventory失败）
        if result['status'] == 'unknown' and dc_log_path and dc_log_path.exists():
            dc_analysis = self.analyze_dc_log(dc_log_path)
            result.update(dc_analysis)
            result['source'] = 'dc_log.log (estimated)'

        return result
        """
        分析dc_log采集质量

        Args:
            dc_log_path: dc_log.log文件路径

        Returns:
            质量报告字典
        """
        if not dc_log_path.exists():
            return {
                'status': 'missing',
                'message': 'dc_log.log not found',
                'failed_actions': 0,
                'total_actions': 0,
            }

        # 读取dc_log
        with open(dc_log_path, 'r', encoding='utf-8', errors='replace') as f:
            lines = f.readlines()

        # 统计
        total_lines = len(lines)
        error_count = 0
        critical_count = 0
        failed_actions = []
        successful_actions = 0

        # 解析关键信息
        for line in lines:
            line_upper = line.upper()

            # 统计日志级别（但不作为设备故障）
            if 'ERROR' in line_upper:
                error_count += 1
                # 提取失败的action
                if 'FAILED' in line_upper or 'ERROR' in line_upper:
                    failed_actions.append(line.strip()[:100])

            if 'CRITICAL' in line_upper:
                critical_count += 1

            # 统计成功的action
            if 'SUCCESS' in line_upper or 'COMPLETED' in line_upper:
                successful_actions += 1

        # 分析采集完成度
        collection_summary = self._extract_summary(lines)

        return {
            'status': 'analyzed',
            'total_lines': total_lines,
            'error_count': error_count,
            'critical_count': critical_count,
            'successful_actions': collection_summary.get('successful_actions', successful_actions),
            'failed_actions': collection_summary.get('failed_actions', len(failed_actions)),
            'collection_time': collection_summary.get('collection_time'),
            'failed_action_samples': failed_actions[:10],  # 前10个失败样本
            'quality_level': self._assess_quality(collection_summary),
        }

    def _extract_summary(self, lines: List[str]) -> Dict:
        """
        从dc_log提取采集摘要

        查找类似这样的行:
        "successful_actions": 440,
        "failed_actions": 53,
        """
        summary = {}

        # 查找JSON格式的摘要（通常在文件开头）
        for i, line in enumerate(lines[:100]):  # 只查前100行
            if 'successful_actions' in line:
                match = re.search(r'successful_actions["\s:]*(\d+)', line)
                if match:
                    summary['successful_actions'] = int(match.group(1))

            if 'failed_actions' in line:
                match = re.search(r'failed_actions["\s:]*(\d+)', line)
                if match:
                    summary['failed_actions'] = int(match.group(1))

            if 'collection_time' in line or 'total_time' in line:
                match = re.search(r'(\d+\.?\d*)\s*sec', line)
                if match:
                    summary['collection_time'] = float(match.group(1))

        return summary

    def _assess_quality(self, summary: Dict) -> str:
        """
        评估采集质量

        Returns:
            'excellent' / 'good' / 'degraded' / 'poor'
        """
        failed = summary.get('failed_actions', 0)
        successful = summary.get('successful_actions', 0)
        total = failed + successful

        if total == 0:
            return 'unknown'

        success_rate = successful / total

        if success_rate >= 0.95:
            return 'excellent'
        elif success_rate >= 0.85:
            return 'good'
        elif success_rate >= 0.70:
            return 'degraded'
        else:
            return 'poor'

    def generate_quality_report(self, analysis: Dict) -> str:
        """生成质量报告章节"""
        if analysis['status'] == 'missing':
            return "⚠️ dc_log.log not found - 无法评估采集质量"

        lines = [
            "## 采集质量评估",
            "",
            f"**数据采集完成度**: {analysis['quality_level'].upper()}",
            "",
            f"- **成功动作**: {analysis['successful_actions']}",
            f"- **失败动作**: {analysis['failed_actions']}",
        ]

        if analysis.get('collection_time'):
            lines.append(f"- **采集耗时**: {analysis['collection_time']:.1f} 秒")

        lines.extend([
            "",
            "### 质量说明",
            "",
        ])

        # 根据质量等级给出说明
        quality = analysis['quality_level']
        if quality == 'excellent':
            lines.append("✅ 采集质量优秀，所有关键数据已完整收集。")
        elif quality == 'good':
            lines.append("✅ 采集质量良好，少量非关键动作失败。")
        elif quality == 'degraded':
            lines.append("⚠️ 采集质量降级，部分数据可能缺失，建议核实失败项。")
        else:
            lines.append("🔴 采集质量较差，多项数据采集失败，可能影响分析完整性。")

        lines.extend([
            "",
            "**重要**: dc_log中的ERROR/CRITICAL日志是**采集过程**的状态记录，",
            "**不代表设备本身存在故障**。设备健康状态请参考告警分析和System Check结果。",
            "",
        ])

        # 显示失败样本
        if analysis['failed_actions'] > 0 and analysis.get('failed_action_samples'):
            lines.extend([
                "### 失败动作示例 (前10条)",
                "",
                "```",
            ])
            for sample in analysis['failed_action_samples']:
                lines.append(sample)
            lines.append("```")

        return '\n'.join(lines)


if __name__ == '__main__':
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent))

    # Windows GBK编码问题修复
    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    # 测试
    dc_log_path = Path(r"D:\AI\PowerStore_log_analysis\tmp\probe_extract\powerstore_9L8NG24_PS9159b4b74aa3_DE400241205570_2026-10-14_01-19-40_service-data\dc_log.log")

    analyzer = CollectionQualityAnalyzer()
    analysis = analyzer.analyze_dc_log(dc_log_path)

    print("Collection Quality Analysis")
    print("=" * 60)
    print(f"Status: {analysis['status']}")
    print(f"Total lines: {analysis.get('total_lines', 'N/A')}")
    print(f"Successful actions: {analysis['successful_actions']}")
    print(f"Failed actions: {analysis['failed_actions']}")
    print(f"Quality level: {analysis['quality_level']}")

    print("\n" + analyzer.generate_quality_report(analysis))
