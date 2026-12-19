"""PowerStore Event Code注册表

将 base_event_code (整数) 映射到 Alert ID / Severity / Message / System Impact

参考文档: docs/REFERENCE_BOND_ALERTS_EXTRACT.md
Dell PowerStore Events and Alerts Reference Guide Rev A08 (Feb 2025)
"""

from typing import Dict, Optional


# Event Code注册表
EVENT_CODE_REGISTRY: Dict[int, dict] = {
    # ========== Bond端口状态族 (0x01807A) ==========
    0x01807A01: {
        "alert_id": "ONV_BOND_STATE_UP",
        "severity": "INFO",
        "message": "All ports of the bond are in link up state and Link Aggregation Control Protocol (LACP) configuration is correct.",
        "system_impact": None,
        "kb": None,
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807A02: {
        "alert_id": "ONV_BOND_STATE_DEGRADED",
        "severity": "MAJOR",
        "message": "One or more bond ports are in link down state or Link Aggregation Control Protocol (LACP) is in degraded state.",
        "system_impact": "Network performance may be degraded.",
        "kb": "000197305",
        "resolution": "Ensure that bond ports are properly cabled to the data switches and Link Aggregation Control Protocol (LACP) is properly configured.",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807A03: {
        "alert_id": "ONV_BOND_STATE_FAILED",
        "severity": "MAJOR",
        "message": "All of the bond ports are down.",
        "system_impact": "Network connectivity is limited.",
        "kb": "000197305",
        "resolution": "Ensure bond ports are properly cabled and data switch ports are up.",
        "known_issue": {
            "affected_versions": "PowerStoreOS 3.0",
            "description": "FC-only systems may see false positives after upgrade to PSOS 3.0",
            "workaround": "Can acknowledge alert (temporary); upgrade to PowerStoreOS 4.3+ resolves",
        },
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08 + KB 000197305",
    },

    # ========== Fail-Safe Network (FSN) 状态族 (0x01807B) ==========
    0x01807B01: {
        "alert_id": "ONV_FSN_STATE_UP",
        "severity": "INFO",
        "message": "All ports of the Fail-Safe Network (FSN) are up.",
        "system_impact": None,
        "kb": None,
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807B02: {
        "alert_id": "ONV_FSN_STATE_SECONDARY_FAILED",
        "severity": "MINOR",
        "message": "Secondary port of the Fail-Safe Network (FSN) is in link down state.",
        "system_impact": "Network high availability is limited.",
        "kb": "000197305",
        "resolution": "Ensure Fail-Safe Network (FSN) ports are properly cabled and data switch ports are up.",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807B03: {
        "alert_id": "ONV_FSN_STATE_PRIMARY_FAILED",
        "severity": "MAJOR",
        "message": "Primary port of the Fail-Safe Network (FSN) is in link down state.",
        "system_impact": "The network performance and high availability may be degraded.",
        "kb": "000197305",
        "resolution": "Ensure Fail-Safe Network (FSN) ports are properly cabled and data switch ports are up.",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807B04: {
        "alert_id": "ONV_FSN_FAILBACK_TO_PRIMARY",
        "severity": "INFO",
        "message": "Fail-Safe Network (FSN) is failing back to the primary port.",
        "system_impact": None,
        "kb": None,
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807B05: {
        "alert_id": "ONV_FSN_STATE_FAILED",
        "severity": "MAJOR",
        "message": "All ports of the Fail-Safe Network (FSN) are in link down state.",
        "system_impact": "Network connectivity is limited.",
        "kb": "000197305",
        "resolution": "Ensure Fail-Safe Network (FSN) ports are properly cabled and data switch ports are up.",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807B06: {
        "alert_id": "ONV_FSN_ACTIVE_PORT_CHANGED",
        "severity": "INFO",
        "message": "Active port of Fail-Safe Network (FSN) has changed.",
        "system_impact": None,
        "kb": None,
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
}


def lookup_event_code(base_event_code: int) -> dict:
    """
    查询Event Code信息

    PowerStore的base_event_code是32位整数，可能包含变体信息在低字节。
    匹配策略：
    1. 先精确匹配
    2. 族匹配（忽略低字节），优先返回高严重度事件（MAJOR > MINOR > INFO）

    Args:
        base_event_code: 整数Event Code (如 25197056)

    Returns:
        事件信息字典，包含alert_id/severity/message等字段
        如果未找到返回 UNKNOWN 占位符

    Examples:
        >>> lookup_event_code(25197056)  # 0x01807A00
        {'alert_id': 'ONV_BOND_STATE_FAILED', 'severity': 'MAJOR', ...}

        >>> lookup_event_code(0x01807A03)  # 精确匹配
        {'alert_id': 'ONV_BOND_STATE_FAILED', 'severity': 'MAJOR', ...}
    """
    # 1. 精确匹配
    if base_event_code in EVENT_CODE_REGISTRY:
        return EVENT_CODE_REGISTRY[base_event_code].copy()

    # 2. 族匹配（忽略低字节，优先匹配高严重度）
    family_code = base_event_code & 0xFFFFFF00

    # 收集该族的所有候选项
    candidates = []
    for offset in range(0x01, 0x10):
        candidate_code = family_code | offset
        if candidate_code in EVENT_CODE_REGISTRY:
            candidates.append((candidate_code, EVENT_CODE_REGISTRY[candidate_code]))

    if candidates:
        # 按严重度排序（MAJOR > MINOR > INFO）
        severity_order = {'CRITICAL': 0, 'MAJOR': 1, 'MINOR': 2, 'INFO': 3}
        candidates.sort(key=lambda x: (severity_order.get(x[1]['severity'], 99), -x[0]))

        # 返回最高严重度的事件
        matched_code, matched_info = candidates[0]
        result = matched_info.copy()
        result['_match_note'] = (f"Matched via family 0x{family_code:08X} to 0x{matched_code:08X} "
                                f"(highest severity in family)")
        result['_original_code'] = f"0x{base_event_code:08X}"
        return result

    # 3. 未找到 - 返回UNKNOWN占位符
    return {
        "alert_id": f"UNKNOWN_0x{base_event_code:08X}",
        "severity": "UNKNOWN",
        "message": f"Event code {base_event_code} (0x{base_event_code:08X}) is not documented in registry",
        "system_impact": "Unknown - requires manual review",
        "kb": None,
        "source": "Not documented",
        "_registry_status": "missing",
        "_match_note": f"⚠️ Event code 0x{base_event_code:08X} needs to be added to registry",
    }


def get_registry_coverage() -> dict:
    """
    获取注册表覆盖统计

    Returns:
        统计信息字典
    """
    total = len(EVENT_CODE_REGISTRY)
    by_severity = {}
    by_family = {}

    for code, info in EVENT_CODE_REGISTRY.items():
        severity = info['severity']
        by_severity[severity] = by_severity.get(severity, 0) + 1

        family = (code & 0xFFFFFF00)
        family_name = f"0x{family:08X}"
        by_family[family_name] = by_family.get(family_name, 0) + 1

    return {
        'total_codes': total,
        'by_severity': by_severity,
        'by_family': by_family,
        'families': list(by_family.keys()),
    }


if __name__ == '__main__':
    import sys
    # Windows GBK编码问题修复
    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

    # 测试样本中的Event Code
    print("PowerStore Event Code Registry Test")
    print("=" * 60)

    # 样本中的6条ACTIVE告警
    sample_codes = [
        (25197056, "BaseEnclosure-NodeB-bond0"),
        (25197056, "BaseEnclosure-NodeA-bond0"),
        (13632512, "HK-Cloud"),
        (3175424, "BaseEnclosure-NodeB-EmbeddedModule-MgmtPort"),
        (25192448, "HK-Cloud-appliance-1"),
        (25196544, "Default Management Network"),
    ]

    for code, obj in sample_codes:
        result = lookup_event_code(code)
        print(f"\nEvent Code: {code} (0x{code:08X})")
        print(f"Object: {obj}")
        print(f"Alert ID: {result['alert_id']}")
        print(f"Severity: {result['severity']}")
        print(f"Message: {result['message'][:80]}...")
        if '_match_note' in result:
            print(f"Note: {result['_match_note']}")

    print("\n" + "=" * 60)
    print("Registry Coverage:")
    coverage = get_registry_coverage()
    print(f"Total codes: {coverage['total_codes']}")
    print(f"By severity: {coverage['by_severity']}")
    print(f"Families: {coverage['families']}")
