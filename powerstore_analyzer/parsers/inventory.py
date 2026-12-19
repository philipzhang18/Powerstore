"""Inventory Parser - T313

解析 inventory.json 获取系统配置信息
"""

from pathlib import Path
from typing import Dict, List
import json


class InventoryParser:
    """Inventory 解析器"""

    def parse_file(self, file_path: Path) -> Dict:
        """
        解析 inventory.json

        Args:
            file_path: inventory.json 路径

        Returns:
            配置信息字典
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        return {
            'cluster': self._parse_cluster(data),
            'appliances': self._parse_appliances(data),
            'nodes': self._parse_nodes(data),
            'networks': self._parse_networks(data),
            'software': self._parse_software(data),
        }

    def _parse_cluster(self, data: Dict) -> Dict:
        """解析集群信息"""
        cluster = data.get('cluster', [{}])[0]

        return {
            'id': cluster.get('id', 'N/A'),
            'name': cluster.get('name', 'N/A'),
            'appliance_count': cluster.get('appliance_count', 0),
            'node_count': len(data.get('node', [])),
            'state': cluster.get('state', 'N/A'),
            'is_encryption_enabled': cluster.get('is_encryption_enabled', False),
            'compatibility_level': cluster.get('compatibility_level', 'N/A'),
            'service_tag': cluster.get('service_tag', 'N/A'),
        }

    def _parse_appliances(self, data: Dict) -> List[Dict]:
        """解析 Appliance 列表"""
        appliances = []

        for app in data.get('appliance', []):
            appliances.append({
                'id': app.get('id', 'N/A'),
                'name': app.get('name', 'N/A'),
                'service_tag': app.get('service_tag', 'N/A'),
                'model': app.get('model', 'N/A'),
                'express_service_code': app.get('express_service_code', 'N/A'),
                'node_count': app.get('node_count', 0),
                'drive_failure_tolerance_level': app.get('drive_failure_tolerance_level', 'N/A'),
            })

        return appliances

    def _parse_nodes(self, data: Dict) -> List[Dict]:
        """解析 Node 列表"""
        nodes = []

        for node in data.get('node', []):
            nodes.append({
                'id': node.get('id', 'N/A'),
                'name': node.get('name', 'N/A'),
                'appliance_id': node.get('appliance_id', 'N/A'),
                'is_witness': node.get('is_witness', False),
                'slot': node.get('slot', 'N/A'),
                'hardware_id': node.get('hardware_id', 'N/A'),
                'service_tag': node.get('service_tag', 'N/A'),
            })

        return nodes

    def _parse_networks(self, data: Dict) -> Dict:
        """解析网络配置"""
        networks = {
            'management': [],
            'storage': [],
        }

        for net in data.get('network', []):
            net_type = net.get('type', 'Unknown')
            net_info = {
                'id': net.get('id', 'N/A'),
                'name': net.get('name', 'N/A'),
                'type': net_type,
                'vlan_id': net.get('vlan_id', 'N/A'),
                'mtu': net.get('mtu', 'N/A'),
                'prefix_length': net.get('prefix_length', 'N/A'),
            }

            if 'Management' in net_type:
                networks['management'].append(net_info)
            elif 'Storage' in net_type:
                networks['storage'].append(net_info)

        return networks

    def _parse_software(self, data: Dict) -> Dict:
        """解析软件版本信息"""
        software = data.get('software_installed', [{}])[0] if data.get('software_installed') else {}

        return {
            'release_version': software.get('release_version', 'N/A'),
            'build_version': software.get('build_version', 'N/A'),
            'build_id': software.get('build_id', 'N/A'),
        }


if __name__ == '__main__':
    print("Inventory Parser - Ready")
