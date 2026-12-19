#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""样本探测工具：分析 PowerStore service data 包的数据边界与覆盖情况。

用于验证架构文档 §2.4 的假设，输出覆盖矩阵。
"""
import argparse
import json
import sqlite3
import tarfile
from collections import defaultdict
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import hashlib
import re


@dataclass
class FileInfo:
    """文件信息"""
    path: str
    size: int
    type: str  # json/db/csv/txt/log/binary
    exists: bool = True
    parse_ok: bool = False
    row_count: Optional[int] = None
    time_range: Optional[tuple] = None  # (earliest, latest)
    sample_interval: Optional[str] = None
    error: Optional[str] = None


@dataclass
class CoverageMatrix:
    """覆盖矩阵"""
    bundle_path: str
    bundle_sha256: str
    bundle_size: int
    member_count: int
    extract_time: str

    # 基础信息
    psos_version: Optional[str] = None
    profile: Optional[str] = None
    cluster_id: Optional[str] = None
    appliances: List[str] = None
    nodes: List[str] = None
    collection_time: Optional[str] = None

    # 数据源覆盖
    files: Dict[str, FileInfo] = None

    # 关键数据边界
    alerts_summary: Optional[Dict] = None
    health_check_summary: Optional[Dict] = None
    metrics_summary: Optional[Dict] = None
    capacity_summary: Optional[Dict] = None

    def __post_init__(self):
        if self.appliances is None:
            self.appliances = []
        if self.nodes is None:
            self.nodes = []
        if self.files is None:
            self.files = {}


def compute_sha256(filepath: Path, chunk_size: int = 8192) -> str:
    """计算文件SHA-256"""
    h = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()


def parse_time(s: str) -> Optional[datetime]:
    """尝试解析时间字符串"""
    patterns = [
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H:%M:%S.%fZ",
        "%Y-%m-%d %H:%M:%S",  # PowerStore metrics: "2026-10-13 01:15:00+00:00"
        "%Y-%m-%d",
    ]

    # 清理时区信息
    s_cleaned = s.replace('+00:00', '').replace('Z', '').strip()

    for pat in patterns:
        try:
            return datetime.strptime(s_cleaned, pat)
        except (ValueError, AttributeError):
            continue
    return None


def probe_json(data: Any, time_fields: List[str] = None) -> Dict:
    """探测JSON数据的结构"""
    if time_fields is None:
        time_fields = ['timestamp', 'raised_timestamp', 'generated_timestamp',
                       'cleared_timestamp', 'start_time', 'end_time']

    result = {
        'row_count': 0,
        'time_range': None,
        'keys': set(),
    }

    items = []
    if isinstance(data, list):
        items = data
    elif isinstance(data, dict) and 'data' in data:
        items = data['data'] if isinstance(data['data'], list) else [data['data']]
    elif isinstance(data, dict):
        items = [data]

    result['row_count'] = len(items)

    times = []
    for item in items:
        if isinstance(item, dict):
            result['keys'].update(item.keys())
            for tf in time_fields:
                if tf in item and item[tf]:
                    t = parse_time(str(item[tf]))
                    if t:
                        times.append(t)

    if times:
        result['time_range'] = (min(times).isoformat(), max(times).isoformat())

    result['keys'] = list(result['keys'])
    return result


def probe_sqlite(db_path: Path) -> Dict:
    """探测SQLite数据库"""
    result = {
        'tables': {},
        'total_rows': 0,
    }

    try:
        conn = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True)
        cursor = conn.cursor()

        # 获取所有表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]

        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            count = cursor.fetchone()[0]
            result['tables'][table] = count
            result['total_rows'] += count

        conn.close()
    except Exception as e:
        result['error'] = str(e)

    return result


def probe_tarball(tar_path: Path, extract_dir: Path, probe_limit: int = 10000) -> CoverageMatrix:
    """探测tar包内容"""
    print(f"[*] 计算 SHA-256: {tar_path.name}")
    sha256 = compute_sha256(tar_path)

    matrix = CoverageMatrix(
        bundle_path=str(tar_path),
        bundle_sha256=sha256,
        bundle_size=tar_path.stat().st_size,
        member_count=0,
        extract_time=datetime.utcnow().isoformat() + 'Z',
    )

    print(f"[*] SHA-256: {sha256}")
    print(f"[*] 大小: {matrix.bundle_size / (1024**3):.2f} GB")
    print(f"[*] 扫描归档成员...")

    # 第一遍：统计成员
    member_paths = []
    with tarfile.open(tar_path, 'r:*') as tf:
        for member in tf:
            if member.isfile():
                member_paths.append(member.name)
                matrix.member_count += 1

    print(f"[*] 成员数: {matrix.member_count}")

    # 识别关键文件模式
    patterns = {
        'inventory': '**/inventory.json',
        'version': '**/version.json',
        'alerts': '**/alert.json',
        'health_check': '**/health_check.db',
        'dc_log': '**/dc_log*.log',
        'svc_diag_basic': '**/svc_diag_list_--basic*.txt',
        'svc_diag_battery': '**/svc_diag_list_--battery*.txt',
        'node_metrics_5min': '**/performance_metrics_by_node_rollup_five_mins.json',
        'cluster_capacity': '**/space_metrics_by_cluster*.json',
        'appliance_capacity': '**/space_metrics_by_appliance*.json',
    }

    # 第二遍：提取并解析关键文件
    extract_dir.mkdir(parents=True, exist_ok=True)

    with tarfile.open(tar_path, 'r:*') as tf:
        for member in tf:
            if not member.isfile():
                continue

            # 检查是否是关键文件
            should_extract = False
            file_key = None
            for key, pattern in patterns.items():
                if _match_pattern(member.name, pattern):
                    should_extract = True
                    file_key = key
                    break

            if not should_extract:
                continue

            print(f"[*] 提取: {member.name}")

            # 提取文件
            tf.extract(member, extract_dir)
            extracted_path = extract_dir / member.name

            # 判断文件类型
            file_type = _guess_file_type(extracted_path)

            file_info = FileInfo(
                path=member.name,
                size=member.size,
                type=file_type,
            )

            # 解析文件内容
            try:
                if file_type == 'json':
                    with open(extracted_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)

                    probe_result = probe_json(data)
                    file_info.parse_ok = True
                    file_info.row_count = probe_result['row_count']
                    file_info.time_range = probe_result['time_range']

                    # 特殊处理
                    if 'inventory' in member.name:
                        _extract_inventory(data, matrix)
                    elif 'alert.json' in member.name:
                        matrix.alerts_summary = _summarize_alerts(data)
                    elif 'performance_metrics' in member.name:
                        if matrix.metrics_summary is None:
                            matrix.metrics_summary = {}
                        matrix.metrics_summary[file_key] = probe_result
                    elif 'space_metrics' in member.name:
                        if matrix.capacity_summary is None:
                            matrix.capacity_summary = {}
                        matrix.capacity_summary[file_key] = probe_result

                elif file_type == 'db':
                    probe_result = probe_sqlite(extracted_path)
                    file_info.parse_ok = True
                    file_info.row_count = probe_result.get('total_rows', 0)

                    if 'health_check' in member.name:
                        matrix.health_check_summary = probe_result

                elif file_type == 'txt':
                    with open(extracted_path, 'r', encoding='utf-8', errors='replace') as f:
                        lines = f.readlines()
                    file_info.parse_ok = True
                    file_info.row_count = len(lines)

            except Exception as e:
                file_info.error = str(e)
                print(f"[!] 解析失败: {e}")

            matrix.files[file_key] = file_info

    return matrix


def _match_pattern(path: str, pattern: str) -> bool:
    """简单的通配符匹配"""
    import fnmatch
    return fnmatch.fnmatch(path.lower(), pattern.lower())


def _guess_file_type(path: Path) -> str:
    """猜测文件类型"""
    suffix = path.suffix.lower()
    if suffix == '.json':
        return 'json'
    elif suffix == '.db':
        return 'db'
    elif suffix in ['.csv', '.tsv']:
        return 'csv'
    elif suffix in ['.txt', '.log']:
        return 'txt'
    else:
        return 'binary'


def _extract_inventory(data: Dict, matrix: CoverageMatrix):
    """从 inventory.json 提取关键信息"""
    try:
        if 'cluster' in data:
            matrix.cluster_id = data['cluster'].get('id', 'unknown')

        if 'appliances' in data:
            matrix.appliances = [a.get('id', f"appliance_{i}")
                                for i, a in enumerate(data['appliances'])]

        if 'nodes' in data:
            matrix.nodes = [n.get('name', f"node_{i}")
                           for i, n in enumerate(data['nodes'])]
    except Exception as e:
        print(f"[!] 解析 inventory 失败: {e}")


def _summarize_alerts(data: Any) -> Dict:
    """汇总告警信息"""
    # PowerStore alert.json 的结构是 {"data": [...]}
    if isinstance(data, dict) and 'data' in data:
        alerts = data['data']
    elif isinstance(data, list):
        alerts = data
    else:
        alerts = []

    summary = {
        'total': len(alerts),
        'by_state': defaultdict(int),
        'by_severity': defaultdict(int),
        'active_alerts': [],
        'acknowledged_count': 0,
    }

    for alert in alerts:
        # PowerStore 使用 alert_state 而不是 state
        state = alert.get('alert_state', alert.get('state', 'UNKNOWN'))
        severity = alert.get('acknowledged_severity', 'none')

        summary['by_state'][state] += 1
        summary['by_severity'][severity] += 1

        if alert.get('is_acknowledged', False):
            summary['acknowledged_count'] += 1

        if state == 'ACTIVE':
            summary['active_alerts'].append({
                'event_code': alert.get('base_event_code', 'N/A'),
                'object_name': alert.get('object_name', 'N/A'),
                'object_id': alert.get('object_id', 'N/A'),
                'raised_timestamp': alert.get('raised_timestamp', 'N/A'),
                'is_acknowledged': alert.get('is_acknowledged', False),
                'acknowledged_severity': severity,
            })

    # 转为普通dict（用于JSON序列化）
    summary['by_state'] = dict(summary['by_state'])
    summary['by_severity'] = dict(summary['by_severity'])

    return summary


def generate_report(matrix: CoverageMatrix, output_path: Path):
    """生成Markdown探测报告"""
    lines = [
        "# PowerStore Service Data 样本探测报告",
        "",
        f"**探测时间**: {matrix.extract_time}",
        f"**样本路径**: `{matrix.bundle_path}`",
        f"**SHA-256**: `{matrix.bundle_sha256}`",
        f"**包大小**: {matrix.bundle_size / (1024**3):.2f} GB",
        f"**归档成员数**: {matrix.member_count}",
        "",
        "## 1. 集群拓扑",
        "",
        f"- **Cluster ID**: {matrix.cluster_id or 'N/A'}",
        f"- **Appliances**: {', '.join(matrix.appliances) if matrix.appliances else 'N/A'}",
        f"- **Nodes**: {', '.join(matrix.nodes) if matrix.nodes else 'N/A'}",
        f"- **PSOS版本**: {matrix.psos_version or '待提取'}",
        f"- **Profile**: {matrix.profile or '待提取'}",
        "",
        "## 2. 告警概况",
        "",
    ]

    if matrix.alerts_summary:
        s = matrix.alerts_summary
        lines.extend([
            f"- **总告警数**: {s['total']}",
            f"- **ACTIVE**: {s['by_state'].get('ACTIVE', 0)}",
            f"- **CLEARED**: {s['by_state'].get('CLEARED', 0)}",
            f"- **已确认 (acknowledged)**: {s['acknowledged_count']}",
            "",
            "### ACTIVE 告警列表",
            "",
            "| Event Code | Object Name | Object ID | Raised Time | Acknowledged |",
            "|------------|-------------|-----------|-------------|--------------|",
        ])
        for alert in s['active_alerts'][:20]:  # 最多显示20条
            ack_mark = "✅" if alert['is_acknowledged'] else "❌"
            lines.append(f"| {alert['event_code']} | {alert['object_name']} | "
                        f"{alert['object_id']} | {alert['raised_timestamp'][:19]} | {ack_mark} |")
    else:
        lines.append("⚠️ **未找到 alert.json**")

    lines.extend([
        "",
        "## 3. System Check 历史",
        "",
    ])

    if matrix.health_check_summary:
        s = matrix.health_check_summary
        lines.extend([
            f"- **数据库表**: {list(s['tables'].keys())}",
            f"- **总记录数**: {s['total_rows']}",
            f"- **表行数**: {s['tables']}",
        ])
    else:
        lines.append("⚠️ **未找到 health_check.db**")

    lines.extend([
        "",
        "## 4. 性能指标覆盖",
        "",
    ])

    if matrix.metrics_summary:
        for key, info in matrix.metrics_summary.items():
            lines.extend([
                f"### {key}",
                "",
                f"- **行数**: {info['row_count']}",
                f"- **时间范围**: {info['time_range']}",
                "",
            ])
    else:
        lines.append("⚠️ **未找到性能指标 JSON**")

    lines.extend([
        "",
        "## 5. 容量指标覆盖",
        "",
    ])

    if matrix.capacity_summary:
        for key, info in matrix.capacity_summary.items():
            lines.extend([
                f"### {key}",
                "",
                f"- **行数**: {info['row_count']}",
                f"- **时间范围**: {info['time_range']}",
                "",
            ])
    else:
        lines.append("⚠️ **未找到容量指标 JSON**")

    lines.extend([
        "",
        "## 6. 文件清单",
        "",
        "| Key | Path | Type | Size | Rows | Time Range | Status |",
        "|-----|------|------|------|------|------------|--------|",
    ])

    for key, info in matrix.files.items():
        status = "✅" if info.parse_ok else "❌"
        time_range = info.time_range[0][:10] + " ~ " + info.time_range[1][:10] if info.time_range else "N/A"
        lines.append(
            f"| {key} | {info.path} | {info.type} | "
            f"{info.size / 1024:.1f} KB | {info.row_count or 'N/A'} | "
            f"{time_range} | {status} |"
        )

    lines.extend([
        "",
        "## 7. 架构文档验证",
        "",
        "与 §2.4 数据边界假设对照：",
        "",
    ])

    # 验证架构文档的假设
    active_count = matrix.alerts_summary['by_state'].get('ACTIVE', 0) if matrix.alerts_summary else 0
    cleared_count = matrix.alerts_summary['by_state'].get('CLEARED', 0) if matrix.alerts_summary else 0

    checks = [
        (f"alert.json 存在 (50条告警)", matrix.alerts_summary is not None and matrix.alerts_summary['total'] == 50),
        (f"包含 6 条 ACTIVE 告警", active_count == 6),
        (f"包含 44 条 CLEARED 告警", cleared_count == 44),
        ("节点 24h 性能指标 (578行)", 'node_metrics_5min' in matrix.files and matrix.files['node_metrics_5min'].row_count == 578),
        ("集群/Appliance 容量约30天 (719点)", 'cluster_capacity' in matrix.files and matrix.files['cluster_capacity'].row_count == 719),
        ("health_check.db 存在 (199记录)", matrix.health_check_summary is not None and matrix.health_check_summary['total_rows'] == 199),
    ]

    for check, passed in checks:
        status = "✅" if passed else "❌"
        lines.append(f"- {status} {check}")

    lines.extend([
        "",
        "## 8. 下一步建议",
        "",
    ])

    if not matrix.alerts_summary:
        lines.append("1. ⚠️ 未发现 alert.json，需确认采集配置或路径模式")
    elif matrix.alerts_summary['total'] == 0:
        lines.append("1. ℹ️ 该样本无告警，建议补充有故障的样本用于测试规则引擎")
    else:
        lines.append(f"1. ✅ 发现 {matrix.alerts_summary['by_state'].get('ACTIVE', 0)} 条 ACTIVE 告警，可用于测试")

    if not matrix.health_check_summary:
        lines.append("2. ⚠️ 未发现 health_check.db，需确认是否进包")

    if not matrix.metrics_summary:
        lines.append("3. ⚠️ 未发现性能指标，需确认 profile 或采集配置")

    lines.extend([
        "",
        "---",
        "",
        "**生成工具**: `tools/probe_sample.py`",
        "**数据模型**: V2.0.0-dev (P0)",
    ])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text('\n'.join(lines), encoding='utf-8')
    print(f"\n[✓] 报告已生成: {output_path}")


def main():
    parser = argparse.ArgumentParser(description='PowerStore样本探测工具')
    parser.add_argument('-i', '--input', required=True, type=Path,
                       help='service data 包路径 (.tgz)')
    parser.add_argument('-o', '--output', type=Path, default=Path('probe_report.md'),
                       help='输出报告路径')
    parser.add_argument('-e', '--extract-dir', type=Path, default=Path('tmp/probe_extract'),
                       help='临时提取目录')
    parser.add_argument('--json', action='store_true',
                       help='同时输出 JSON 格式')

    args = parser.parse_args()

    if not args.input.exists():
        print(f"[!] 文件不存在: {args.input}")
        return 1

    print(f"[*] 开始探测样本: {args.input.name}")
    print(f"[*] 临时目录: {args.extract_dir}")
    print()

    matrix = probe_tarball(args.input, args.extract_dir)

    # 生成报告
    generate_report(matrix, args.output)

    # 可选：输出JSON
    if args.json:
        json_path = args.output.with_suffix('.json')

        # 转换为可序列化的dict
        matrix_dict = asdict(matrix)

        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(matrix_dict, f, indent=2, ensure_ascii=False)
        print(f"[✓] JSON 已生成: {json_path}")

    print("\n[✓] 探测完成")
    return 0


if __name__ == '__main__':
    exit(main())
