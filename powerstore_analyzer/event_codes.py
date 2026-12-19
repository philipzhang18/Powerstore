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

    # ========== Support Connectivity 提醒族 (0x00D004) ==========
    0x00D00401: {
        "alert_id": "REMOTE_SUPPORT_ENABLE_REMINDER_NUDGE",
        "severity": "INFO",
        "message": "Support Connectivity is not enabled for the cluster.",
        "system_impact": None,
        "kb": None,
        "resolution": "Navigate to Settings -> Support -> Support Connectivity to enable the connectivity status for the cluster. Enabling Support Connectivity allows for more rapid and effective Service Provider assistance.",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x00D00402: {
        "alert_id": "REMOTE_SUPPORT_ENABLE_REMINDER_CLEARED",
        "severity": "INFO",
        "message": "Reminder to enable Support Connectivity was cleared.",
        "system_impact": None,
        "kb": None,
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },

    # ========== 前端端口状态族 (0x003074) ==========
    0x00307401: {
        "alert_id": "XMS_FEPORT_PORT_STATE_UP",
        "severity": "INFO",
        "message": "Port state has changed from %(old_value) to %(port_state).",
        "system_impact": None,
        "kb": None,
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x00307402: {
        "alert_id": "XMS_FEPORT_PORT_LINK_DOWN_NOT_IN_USE",
        "severity": "INFO",
        "message": "Port link is down but not in use.",
        "system_impact": None,
        "kb": None,
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x00307403: {
        "alert_id": "XMS_FEPORT_PORT_LINK_UNKNOWN",
        "severity": "INFO",
        "message": "Port link status is unknown.",
        "system_impact": None,
        "kb": None,
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x00307404: {
        "alert_id": "XMS_FEPORT_PORT_STATE_DOWN_IN_USE",
        "severity": "MAJOR",
        "message": "Port link is down.",
        "system_impact": "Data availability and performance may be degraded.",
        "kb": "000129881",
        "resolution": "Check cabling, your SFP connectors, and connectivity to the port. Check for other hardware-related alerts and take appropriate action. If the issue persists, contact your service provider.",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x00307405: {
        "alert_id": "XMS_FEPORT_PORT_SPEED_MISMATCH",
        "severity": "MINOR",
        "message": "Port link speed in each node of the appliance do not match.",
        "system_impact": "Performance may be degraded.",
        "kb": "000129881",
        "resolution": "Install identical components on each node of the appliance to ensure that port link speeds match. It is recommended that you always install components in pairs.",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },

    # ========== 管理端口冗余/布线族 (0x018068) ==========
    0x01806801: {
        "alert_id": "ONV_APPLIANCE_CABLING_MGMT_PORTS_REDUNDANCY_STATE_OK",
        "severity": "INFO",
        "message": "Management ports are properly connected to different management switches.",
        "system_impact": None,
        "kb": None,
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01806802: {
        "alert_id": "ONV_APPLIANCE_CABLING_MGMT_PORTS_REDUNDANCY_STATE_SAME_TOR_SWITCHES_FOR_PORTS",
        "severity": "MINOR",
        "message": "Management ports are connected to the same management switch %(physical_switch_id).",
        "system_impact": "Management availability may be impacted in case of a management switch failure.",
        "kb": None,
        "resolution": "For high availability, connect the management ports to two management switches. Cable both nodes to the same management switch only if two switches are not available.",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },

    # ========== 网络 ICMP/MTU 连通性族 (0x018078) ==========
    0x01807801: {
        "alert_id": "ONV_ICC_NETWORK_PING_STATUS_OK",
        "severity": "INFO",
        "message": "Network ICMP connectivity and MTU sizes are consistent.",
        "system_impact": None,
        "kb": None,
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807802: {
        "alert_id": "ONV_ICC_NETWORK_PING_STATUS_UNREACHABLE",
        "severity": "MAJOR",
        "message": "Network ICMP connectivity issues with %(count) addresses.",
        "system_impact": "Network connectivity may be limited.",
        "kb": "000182008",
        "resolution": "Check cabling and VLAN configuration within the nodes and switches. For more detailed diagnostics check events for particular network addresses using timestamp filtering.",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807803: {
        "alert_id": "ONV_ICC_NETWORK_MTU_ISSUES_MISMATCH_DETECTED",
        "severity": "MAJOR",
        "message": "Network MTU size issues with %(count) addresses.",
        "system_impact": "Network connectivity may be limited.",
        "kb": "000182008",
        "resolution": "Check the port MTU sizes of switches and ensure that they correspond to the network MTU %(required_mtu). For more detailed diagnostics check events for particular network addresses using timestamp filtering.",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807804: {
        "alert_id": "ONV_ICC_NETWORK_PING_MTU_ISSUES",
        "severity": "MAJOR",
        "message": "Network ICMP connectivity and MTU size issues with %(count) addresses.",
        "system_impact": "Network connectivity may be limited.",
        "kb": None,
        "resolution": "Check cabling, VLAN and MTU configuration within cluster nodes and switches. Check the port MTU sizes of switches and ensure that they correspond to the network MTU %(required_mtu).",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807805: {
        "alert_id": "ONV_ICC_INTRACLUSTER_PING_UNREACHABLE",
        "severity": "MAJOR",
        "message": "Intra-cluster data network addresses are not reachable via ICMP from %(count) addresses.",
        "system_impact": "Software upgrade on NAS-enabled appliances may fail.",
        "kb": None,
        "resolution": "Check cabling and VLAN configuration within the nodes and switches. For more detailed diagnostics, check PowerStore events for specific network addresses.",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807806: {
        "alert_id": "ONV_ICC_NETWORK_MTU_CONSISTENCY_ISSUES",
        "severity": "MAJOR",
        "message": "Network MTU sizes are not consistent for %(count) addresses.",
        "system_impact": "Network connectivity and performance may be impacted.",
        "kb": None,
        "resolution": "Check the port MTU sizes of switches and ensure that they correspond to the network MTU %(required_mtu).",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
    0x01807807: {
        "alert_id": "ONV_ICC_INTRACLUSTER_PING_MTU_ISSUES",
        "severity": "MAJOR",
        "message": "Intra-cluster data network addresses are not reachable via ICMP and network MTU sizes are not consistent for %(count) addresses.",
        "system_impact": "Network connectivity and performance may be impacted.",
        "kb": None,
        "resolution": "Check cabling, VLAN and MTU configuration within cluster nodes and switches. Ensure that the switch port MTU sizes correspond to the network MTU %(required_mtu).",
        "source": "Dell PowerStore Events and Alerts Reference Guide Rev A08",
    },
}


def lookup_event_code(base_event_code: int, event_code: Optional[int] = None) -> dict:
    """
    查询Event Code信息

    PowerStore的base_event_code是32位整数，可能包含变体信息在低字节。
    匹配策略：
    1. 若提供完整 event_code（含低字节变体）且精确命中，直接返回（最准确）
    2. base_event_code 精确匹配
    3. 族匹配（忽略低字节），优先返回高严重度事件（MAJOR > MINOR > INFO）
       ⚠️ 族匹配无法区分同族内子事件，可能选到非实际发生的子事件；
       结果中 _match_note 会标注 "family match" 以识别不确定性。

    Args:
        base_event_code: 整数Event Code (如 25197056)
        event_code: 可选，完整Event Code（含低字节变体，如 0x01807A03）。
                    优先于base_event_code做精确匹配，能区分同族内子事件。

    Returns:
        事件信息字典，包含alert_id/severity/message等字段
        如果未找到返回 UNKNOWN 占位符

    Examples:
        >>> lookup_event_code(25197056)  # 0x01807A00, 族匹配
        {'alert_id': 'ONV_BOND_STATE_FAILED', 'severity': 'MAJOR', ...}

        >>> lookup_event_code(25197056, 0x01807A03)  # 完整event_code精确匹配
        {'alert_id': 'ONV_BOND_STATE_FAILED', 'severity': 'MAJOR', ...}
    """
    # 0. 完整 event_code 精确匹配（最准确，能区分同族子事件）
    if event_code is not None:
        if event_code in EVENT_CODE_REGISTRY:
            result = EVENT_CODE_REGISTRY[event_code].copy()
            result['_match_note'] = f"Exact match via event_code 0x{event_code:08X}"
            return result
        # event_code 提供但未命中：回退 base_event_code 逻辑（base_event_code 可能仍能族匹配）

    # 1. base_event_code 精确匹配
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
