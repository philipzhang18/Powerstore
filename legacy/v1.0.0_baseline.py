#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Dell PowerStore service data 离线巡检分析工具（对标 Unity 日志分析工具）。

七步分析法（见 技术文档/DellEMC/PowerStore/PowerStore-ServiceData日志分析方法-20261202.md）：
1. 安全解包（单遍流式抽取分析所需文件，路径穿越防护，不全量解包 3GB+ 大包）
2. 集群与节点健康（svc_diag_list --basic/--info）
3. 硬件面（BBU / 盘 / IPMI 传感器 / 布线检查 / enclosure 固件）
4. core dump 与风险关键字（svc_coredump_check.json + dmesg）
5. 容量面（cyc_get_free_space df 输出 + 盘容量）
6. 服务日志窗口统计（dc_log / dc_log_peer，按 1/7/30 天 severity）
7. 报告与风险分级（OK / 观察 / 建议 / 风险）

本工具只读日志包，不连接阵列，不修改系统时间；结论不能替代 Dell 官方 Support。
"""
from __future__ import annotations
import argparse, collections, datetime as dt, json, re, sys, tarfile, traceback
from fnmatch import fnmatch
from pathlib import Path

VERSION = "1.0.0"

# ---------------- 基础工具（沿用 Unity 工具风格） ----------------

def safe_name(s: str) -> str:
    s = re.sub(r"[^\w\-.\u4e00-\u9fff]+", "_", s, flags=re.UNICODE).strip("._ ")
    return s[:120] or "powerstore_analysis"

def read_text(p: Path, limit: int | None = None) -> str:
    try:
        with open(p, "r", encoding="utf-8", errors="replace") as f:
            return f.read(limit) if limit else f.read()
    except Exception:
        return ""

def write_text(p: Path, s: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(s, encoding="utf-8", newline="\n")

def to_int(x, default=0):
    try:
        if x in (None, "", "N/A", "na"): return default
        return int(float(str(x).strip().split()[0]))
    except Exception:
        return default

def md(x): return str(x).replace("|", "\\|").replace("\n", "<br>")

def table(head, rows):
    rows = list(rows)
    if not rows: return "（无数据）"
    out = ["| " + " | ".join(head) + " |", "| " + " | ".join(["---"] * len(head)) + " |"]
    for r in rows: out.append("| " + " | ".join(md(c) for c in r) + " |")
    return "\n".join(out)

def inside(base: Path, target: Path) -> bool:
    try:
        target.resolve().relative_to(base.resolve()); return True
    except ValueError:
        return False

# ---------------- 选择式安全解包（单遍流式） ----------------

NEED_PATTERNS = [
    "*/inventory.json", "*/version.json", "*/version.txt",
    "*/journal_file_info_*.json", "*/dc_log*.log",
    "*/node_*/command_output/svc_diag_list_*.txt",
    "*/node_*/command_output/svc_coredump_check.json",
    "*/node_*/command_output/svc_remote_support_list.txt",
    "*/node_*/command_output/cyc_get_free_space.sh.txt",
    "*/node_*/command_output/dmesg_-t.txt",
    "*/node_*/command_output/dmesg_-T.txt",
    "*/node_*/command_output/cyc_ipmitool_sensor_list.txt",
    "*/node_*/command_output/cyc_ipmitool_sel_elist.txt",
    "*/node_*/command_output/pmcli/nodeinfo.txt",
    "*/node_*/command_output/pmcli/diskinfo.txt",
    "*/node_*/command_output/pmcli/enclfwinfo.txt",
    "*/node_*/cyc_var/cyc-hostname-node-*.txt",
]

def need_member(name: str) -> bool:
    low = name.lower()
    return any(fnmatch(low, p) for p in NEED_PATTERNS)

def safe_extract(tar_path: Path, dest: Path, predicate=need_member) -> int:
    """单遍流式解包：只落盘 predicate 命中的常规文件，防路径穿越。"""
    dest.mkdir(parents=True, exist_ok=True)
    count = 0
    with tarfile.open(tar_path, "r:*") as tf:
        for m in tf:
            if not inside(dest, dest / m.name):
                raise RuntimeError("tar 内含可疑路径: " + m.name)
            if not m.isfile():
                continue
            if predicate and not predicate(m.name):
                continue
            src = tf.extractfile(m)
            if src is None:
                continue
            out = dest / m.name
            out.parent.mkdir(parents=True, exist_ok=True)
            with open(out, "wb") as f:
                while True:
                    chunk = src.read(1024 * 1024)
                    if not chunk: break
                    f.write(chunk)
            count += 1
    return count

def find_root(base: Path) -> Path:
    for p in sorted(base.rglob("inventory.json")):
        return p.parent
    for p in sorted(base.rglob("dc_log.log")):
        return p.parent
    hits = [p.parent for p in base.rglob("version.json")]
    if hits: return sorted(hits)[0]
    raise RuntimeError("无法识别 service data 根目录（未找到 inventory.json / dc_log.log）。")

# ---------------- 解析器 ----------------

KV_RE = re.compile(r"^\s*([A-Za-z0-9 ()_/.&'-]+?)\s*:\s*(.*?)\s*$")

def parse_kv(path: Path) -> dict:
    d = {}
    for line in read_text(path).splitlines():
        m = KV_RE.match(line)
        if m and len(m.group(1)) < 60:
            d.setdefault(m.group(1), m.group(2))
    return d

def parse_basic(path: Path) -> dict:
    """svc_diag_list --basic：首行健康状态 + 集群拓扑 + appliance 清单。"""
    txt = read_text(path)
    if not txt: return {}
    health = next((l.strip() for l in txt.splitlines() if l.strip()), "未知")
    out = {"health": health, "appliances": [], "topology": {}}
    cur = None
    for line in txt.splitlines():
        if line.strip().startswith("="):
            cur = None
            continue
        m = re.match(r"^(\w[\w ()/.&'-]*?)\s*:\s*(.*)$", line)
        if not m: continue
        k, v = m.group(1).strip(), m.group(2).strip()
        if k in ("type", "name", "state", "global_id", "physical_mtu", "release_version",
                 "release_timestamp", "installed_date", "appliance count", "is_encryption_enabled"):
            out["topology"].setdefault(k, v)
        if k == "type" and v == "APPLIANCE":
            cur = {}; out["appliances"].append(cur)
        if cur is not None and k in ("id", "path", "serial_number", "appliance_type", "appliance_mode",
                                     "name", "storage_class", "service_tag"):
            cur[k] = v
    return out

def parse_drives(path: Path) -> list:
    """svc_diag_list --show_drives：盘位 / 设备 / SN / PN / 容量 / FW / 类型。"""
    drives = []
    for line in read_text(path).splitlines():
        m = re.match(r"^(\d+)\s*-\s*([\w-]+):\s*(\S+),\s*SN\s+([^,]+),\s*PN\s+([^,]+),\s*Size\s*\(([^)]*)\),\s*FW\s+([^,]+),\s*TYPE\s+(\S+)", line.strip())
        if m:
            drives.append({"slot": m.group(1), "bay": m.group(2), "dev": m.group(3),
                           "sn": m.group(4).strip(), "pn": m.group(5).strip(),
                           "size": m.group(6).strip(), "fw": m.group(7).strip(), "type": m.group(8)})
    return drives

def parse_battery(path: Path) -> dict:
    """svc_diag_list --battery：按 Node A/B 块解析 BBU 字段。"""
    txt = read_text(path)
    out = {}
    for block in re.split(r"(?=Node [AB] BATTERY SUMMARY)", txt):
        hm = re.match(r"Node ([AB]) BATTERY SUMMARY", block)
        if not hm: continue
        node = hm.group(1)
        out[node] = parse_kv_text(block)
    return out

def parse_kv_text(txt: str) -> dict:
    d = {}
    for line in txt.splitlines():
        m = re.match(r"^\s{2}([A-Za-z0-9 ()_/.&'-]+?)\s*:\s*(.*?)\s*$", line)
        if m and len(m.group(1)) < 60:
            d.setdefault(m.group(1), m.group(2))
    return d

def parse_network(path: Path) -> dict:
    """svc_diag_list --network：布线检查 [ERROR] 行与总错误数。"""
    lines = read_text(path).splitlines()
    errs = [l.strip() for l in lines if "[ERROR]" in l]
    total = 0
    for l in lines:
        m = re.search(r"Overall errors:\s*(\d+)", l)
        if m: total = max(total, int(m.group(1)))
    return {"errors": errs, "total": total}

def parse_coredump(path: Path) -> dict:
    try:
        data = json.loads(read_text(path) or "{}")
        return {node: {k: len(v or []) for k, v in states.items()}
                for node, states in (data.get("cores") or {}).items()}
    except Exception:
        return {}

def parse_remote_support(path: Path) -> dict:
    d = {}
    for line in read_text(path).splitlines():
        m = re.match(r"^(\w[\w ]*?)\s*:\s*(.*)$", line) or re.match(r"^(\w[\w ]*?)\s{2,}(\S.*)$", line)
        if m and len(m.group(1)) < 40:
            d.setdefault(m.group(1), m.group(2))
    return {"type": d.get("type", ""), "observability": d.get("is_observability_enabled", ""),
            "rsc": d.get("is_rsc_enabled", "")}

def parse_ipmi_sensors(path: Path) -> list:
    bad = []
    for line in read_text(path).splitlines():
        parts = [x.strip() for x in line.split("|")]
        if len(parts) >= 6 and len(parts[0]) > 2 and parts[0][0].isalpha():
            status = parts[4].lower()
            if status not in ("ok", "na", ""):
                bad.append({"sensor": parts[0], "reading": parts[1], "status": parts[4]})
    return bad

def parse_sel(path: Path) -> dict:
    """IPMI SEL：统计 System on Battery 掉电事件与故障类事件。"""
    on_battery, others = [], []
    for line in read_text(path).splitlines():
        parts = [x.strip() for x in line.split("|")]
        if len(parts) < 6: continue
        dm = re.match(r"^(\d{2})/(\d{2})/(\d{4})$", parts[1])
        if not dm: continue
        try:
            ts = dt.datetime(int(dm.group(3)), int(dm.group(1)), int(dm.group(2)))
        except ValueError:
            continue
        event = parts[3]
        desc = parts[5] if len(parts) > 5 else ""
        if "System on Battery" in line and "Asserted" in line:
            on_battery.append(ts.isoformat() + " " + (parts[4] or ""))
        elif not re.search(r"Event Logging Disabled|OEM record|log area|Battery Status Over GPIO", event, re.I):
            others.append(f"{ts:%Y-%m-%d} {event} | {desc}"[:160])
    return {"on_battery": on_battery, "others": others[-30:]}

def parse_df(path: Path) -> list:
    rows = []
    for line in read_text(path).splitlines():
        parts = line.split()
        if len(parts) == 6 and parts[4].endswith("%") and not line.startswith("Filesystem"):
            rows.append({"fs": parts[0], "kb": to_int(parts[1]), "used": to_int(parts[2]),
                         "avail": to_int(parts[3]), "pct": to_int(parts[4].rstrip("%")), "mount": parts[5]})
    return rows

def parse_journal_info(path: Path) -> dict:
    try:
        return json.loads(read_text(path) or "{}")
    except Exception:
        return {}

def parse_inventory(path: Path) -> dict:
    try:
        return json.loads(read_text(path) or "{}").get("data_collection_info", {})
    except Exception:
        return {}

MONTHS = {m: i + 1 for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}
TS_RE = re.compile(r"^([A-Z][a-z]{2})\s+(\d{1,2})\s+(\d{2}):(\d{2}):(\d{2})\s+")
SEV_RE = re.compile(r":(DEBUG|INFO|NOTICE|WARNING|WARN|ERROR|ERR|CRITICAL|FATAL):\s*(.*)$")
END_RE = re.compile(r"end at \w{3}\s+(\d{4})-(\d{2})-(\d{2})\s+(\d{2}):(\d{2}):(\d{2})")

SEV_RANK = {"DEBUG": 0, "INFO": 1, "NOTICE": 2, "WARNING": 5, "WARN": 5, "ERROR": 8, "ERR": 8,
            "CRITICAL": 9, "FATAL": 10}

def parse_dc_log(path: Path) -> dict:
    txt = read_text(path)
    if not txt: return {"total": 0}
    end = None
    em = END_RE.search(txt[:500])
    if em:
        end = dt.datetime(int(em.group(1)), int(em.group(2)), int(em.group(3)),
                          int(em.group(4)), int(em.group(5)), int(em.group(6)))
    evs = []
    for line in txt.splitlines():
        tm = TS_RE.match(line)
        sm = SEV_RE.search(line)
        if not tm: continue
        mon = MONTHS.get(tm.group(1))
        if not mon: continue
        sev = (sm.group(1).upper() if sm else "UNKNOWN")
        if sev in ("WARN", "ERR"): sev = {"WARN": "WARNING", "ERR": "ERROR"}[sev]
        msg = sm.group(2).strip() if sm else line[tm.end():].strip()
        evs.append((mon, int(tm.group(2)), int(tm.group(3)), int(tm.group(4)), int(tm.group(5)), sev, msg[:300]))
    if not evs: return {"total": 0, "end": str(end)}
    year = end.year if end else None
    parsed = []
    for mon, day, hh, mm, ss, sev, msg in evs:
        try:
            y = year if year else 2000
            ts = dt.datetime(y, mon, day, hh, mm, ss)
            if end and ts > end + dt.timedelta(days=1):  # 跨年日志
                ts = ts.replace(year=y - 1)
            parsed.append((ts, sev, msg))
        except ValueError:
            continue
    if end is None and parsed:
        end = max(t for t, _, _ in parsed)
    if end is None: return {"total": 0}
    sev_cnt = collections.Counter()
    wins = {1: collections.Counter(), 7: collections.Counter(), 30: collections.Counter()}
    top = collections.Counter()
    for ts, sev, msg in parsed:
        age = (end - ts).total_seconds() / 86400.0
        sev_cnt[sev] += 1
        for w in (1, 7, 30):
            if age <= w: wins[w][sev] += 1
        if SEV_RANK.get(sev, 0) >= 5:
            key = re.sub(r"[0-9a-fA-F]{8,}", "X", msg)
            key = re.sub(r"\d+", "N", key)[:140]
            top[(sev, key)] += 1
    return {
        "total": len(parsed), "earliest": str(min(t for t, _, _ in parsed)),
        "end": str(end), "by_severity": dict(sev_cnt),
        "windows": {str(w): dict(c) for w, c in wins.items()},
        "top": [{"count": n, "severity": sev, "message": key} for (sev, key), n in
                top.most_common(12)],
        "err_lines": [f"{t:%Y-%m-%d %H:%M:%S} {sev} {m[:160]}" for t, sev, m in parsed
                      if SEV_RANK.get(sev, 0) >= 8][-40:],
    }

DMESG_KEYS = [
    ("内核崩溃 panic", r"\bpanic\b|\boops\b"), ("I/O 错误", r"I/O error|blk_update_request|critical target error"),
    ("NVMe/磁盘错误", r"nvme\d+.*error|ata\d+.*error|SCSI error|medium error"),
    ("调用栈", r"Call Trace|call trace:"), ("OOM", r"oom-killer|Out of memory"),
    ("硬件故障", r"hardware error|Machine check"),
]

def parse_dmesg(path: Path) -> list:
    txt = read_text(path)
    out = []
    if not txt: return out
    for name, pat in DMESG_KEYS:
        lines = [l for l in txt.splitlines() if re.search(pat, l, re.I)]
        if lines:
            devs = sorted(set(d for l in lines for d in re.findall(r"nvme\d+|sd[a-z]+", l)))
            st = sorted(set(s for l in lines for s in re.findall(r"status=0x[0-9a-f]+", l)))
            out.append({"name": name, "count": len(lines), "devices": devs, "status": st})
    return out

# ---------------- 节点与集群分析 ----------------

def node_data(root: Path, node_dir: Path) -> dict:
    co = node_dir / "command_output"
    n = node_dir.name
    return {
        "node": n,
        "basic": parse_basic(co / "svc_diag_list_--basic.txt"),
        "info": parse_kv(co / "svc_diag_list_--info.txt"),
        "network": parse_network(co / "svc_diag_list_--network.txt"),
        "drives": parse_drives(co / "svc_diag_list_--show_drives.txt"),
        "battery": parse_battery(co / "svc_diag_list_--battery.txt"),
        "coredump": parse_coredump(co / "svc_coredump_check.json"),
        "remote_support": parse_remote_support(co / "svc_remote_support_list.txt"),
        "ipmi_bad": parse_ipmi_sensors(co / "cyc_ipmitool_sensor_list.txt"),
        "sel": parse_sel(co / "cyc_ipmitool_sel_elist.txt"),
        "df": parse_df(co / "cyc_get_free_space.sh.txt"),
        "dmesg": parse_dmesg(co / "dmesg_-T.txt") or parse_dmesg(co / "dmesg_-t.txt"),
    }

def analyze(inp: Path, out: Path) -> dict:
    extracted = out / "extracted"
    print("[1/5] 单遍流式解包（仅抽取分析所需文件）", inp.name)
    n = safe_extract(inp, extracted)
    print(f"      抽取 {n} 个分析文件")
    if n == 0:
        raise RuntimeError("包内未找到任何分析所需文件（inventory/svc_diag/dc_log 等），请确认是 PowerStore service data 包。")
    root = find_root(extracted)
    print("      根目录：", root.name)
    nodes = sorted([d for d in root.iterdir() if d.is_dir() and d.name.startswith("node_")])
    print(f"[2/5] 解析 {len(nodes)} 个节点")
    a = {
        "input": str(inp), "extracted": str(extracted), "root": str(root),
        "inventory": parse_inventory(root / "inventory.json"),
        "journal": {p.name: parse_journal_info(p) for p in sorted(root.glob("journal_file_info_*.json"))},
        "dc_log": parse_dc_log(root / "dc_log.log"),
        "dc_log_peer": parse_dc_log(root / "dc_log_peer.log"),
        "nodes": [node_data(root, d) for d in nodes],
    }
    print("[3/5] 硬件/健康解析完成")
    print("[4/5] 日志窗口统计完成")
    return a

# ---------------- 风险判定与报告 ----------------

def findings(a: dict) -> list:
    f = []
    inv = a["inventory"]
    if inv.get("found_core"):
        f.append(["风险", "发现 core dump", f"inventory.json found_core=true", "立即收包联系 Dell Support 分析"])
    if inv.get("failed_actions"):
        f.append(["观察", "数据采集有失败动作", f"failed_actions={inv.get('failed_actions')}/successful={inv.get('successful_actions')}",
                  "失败动作多为权限/超时类，核对采集完整性"])
    for nd in a["nodes"]:
        tag = nd["node"]
        health = (nd["basic"].get("health") or "").strip()
        if health and health.lower() != "normal":
            f.append(["风险", f"{tag} 节点健康状态异常", f"svc_diag --basic 首行 = {health}", "逐项核对 svc_diag 输出并开 SR"])
        for node, bb in nd["battery"].items():
            if str(bb.get("INTERNAL FAULT")).lower() == "true" or str(bb.get("EXTERNAL FAULT")).lower() == "true" \
               or str(bb.get("PAGE FAULT")).lower() == "true":
                f.append(["风险", f"{tag}/{node} BBU 故障位触发", "INTERNAL/EXTERNAL/PAGE FAULT = True", "安排 BBU 更换"])
            if str(bb.get("CAP DEGRADATION THRESHOLD EXCEEDED")).lower() == "true" or \
               str(bb.get("END OF CELL LIFE (from Ext Status)")).lower() == "true":
                f.append(["风险", f"{tag}/{node} BBU 达更换阈值", "CAP DEGRADATION EXCEEDED / END OF CELL LIFE = True", "安排 BBU 更换"])
            life = to_int(str(bb.get("SERVICE LIFE", "0")).split()[0]) if bb.get("SERVICE LIFE") else 0
            if life and life > 730:
                f.append(["观察", f"{tag}/{node} BBU 使用超 2 年", f"SERVICE LIFE = {life} 天", "关注容量衰减趋势，预备备件"])
        for node, states in (nd["coredump"] or {}).items():
            total = sum(states.values())
            if total:
                f.append(["风险", f"{tag}/{node} 存在 core dump", f"svc_coredump_check: {states}", "立即收包联系 Dell Support"])
        if nd["network"].get("total"):
            f.append(["观察", f"{tag} 布线检查有 down 端口", f"{nd['network']['total']} 个 [ERROR]，如 {nd['network']['errors'][:1]}",
                      "down 端口若为未使用的网卡属正常，核对实际接线"])
        if nd["ipmi_bad"]:
            f.append(["观察", f"{tag} IPMI 传感器有非 ok 项", ", ".join(f"{x['sensor']}({x['status']})" for x in nd["ipmi_bad"][:6]),
                      "核对传感器读数，必要时开 SR"])
        if nd["sel"].get("on_battery"):
            f.append(["观察", f"{tag} SEL 记录到电池供电事件", f"System on Battery Asserted 共 {len(nd['sel']['on_battery'])} 次",
                      "核对供电质量/计划断电记录"])
        for r in nd["df"]:
            if r["mount"] in ("/", "/cyc_var") or r["pct"] >= 80:
                if r["pct"] >= 90:
                    f.append(["风险", f"{tag} 分区 {r['mount']} 使用率 {r['pct']}%", f"{r['fs']} {r['pct']}%", "立即清理/扩容，防服务异常"])
                elif r["pct"] >= 80:
                    f.append(["建议", f"{tag} 分区 {r['mount']} 使用率 {r['pct']}%", f"{r['fs']} {r['pct']}%", "规划清理"])
        nvram = {re.sub(r"^/dev/|n\d+$", "", d["dev"]): d["type"] for d in nd["drives"]}
        for d in nd["dmesg"]:
            devs = d.get("devices") or []
            dev_note = ", ".join(f"{x}({'NVRAM' if nvram.get(x) == 'NVMe_NVRAM' else nvram.get(x, '?')})" for x in devs[:6]) or "—"
            lvl = "风险" if (d["name"] in ("内核崩溃 panic", "I/O 错误") and d["count"] >= 10) else "观察"
            extra = f" · 状态 {', '.join(d['status'][:3])}" if d.get("status") else ""
            f.append([lvl, f"{tag} dmesg {d['name']}", f"{d['count']} 处 · 设备: {dev_note}{extra}",
                      "NVRAM/盘管理通道持续报错需结合 SMART 与 svc_diag 定位，必要时开 SR" if devs else "结合时间点定位，必要时开 SR"])
    revs = {nd["node"]: nd["info"].get("Software Revision", "") for nd in a["nodes"]}
    revs = {k: v.split()[0] if v else "" for k, v in revs.items()}
    if len(set(revs.values())) > 1:
        f.append(["风险", "节点间软件版本不一致", str(revs), "双节点必须同版本，规划修复升级"])
    for name, lg in (("dc_log", a["dc_log"]), ("dc_log_peer", a["dc_log_peer"])):
        if not lg or not lg.get("total"): continue
        w = lg.get("windows", {})
        if w.get("1", {}).get("ERROR", 0) or w.get("1", {}).get("CRITICAL", 0) or w.get("1", {}).get("FATAL", 0):
            f.append(["风险", f"{name} 最近 24h 有 ERROR/CRITICAL",
                      str({k: w.get('1', {}).get(k, 0) for k in ('ERROR', 'CRITICAL', 'FATAL')}), "按 err_lines 定位，必要时开 SR"])
        elif w.get("7", {}).get("ERROR", 0) or w.get("7", {}).get("CRITICAL", 0):
            f.append(["观察", f"{name} 最近 7 天有 ERROR/CRITICAL",
                      str({k: w.get('7', {}).get(k, 0) for k in ('ERROR', 'CRITICAL')}), "核对 top 重复事件"])
    rs = a["nodes"][0]["remote_support"] if a["nodes"] else {}
    if rs.get("type", "").lower() == "disabled":
        f.append(["建议", "远程支持未启用", f"svc_remote_support type={rs.get('type')}", "建议启用 SCG 网关模式远程支持"])
    if a["nodes"] and str(a["nodes"][0]["info"].get("DARE", "")).lower() == "disabled":
        f.append(["观察", "静态数据加密（DARE）未启用", "svc_diag --info DARE=Disabled", "按安全合规要求评估启用"])
    ok = f"集群 {a['nodes'][0]['basic'].get('topology', {}).get('name', '')} 健康状态 {a['nodes'][0]['basic'].get('health', '未知')}" if a["nodes"] else ""
    if ok: f.insert(0, ["OK", "节点 --basic 健康结论", ok, "—"])
    if not f: f = [["OK", "未发现明显异常", "基础检查全部通过", "—"]]
    return f

def report(a: dict) -> str:
    inv = a["inventory"]
    topo = a["nodes"][0]["basic"].get("topology", {}) if a["nodes"] else {}
    info0 = a["nodes"][0]["info"] if a["nodes"] else {}
    model = (info0.get("Model Number", "") or "").split(" 900-")[0].strip() or "PowerStore"
    serial = topo.get("name") and next((ap.get("serial_number") for ap in a["nodes"][0]["basic"].get("appliances", [])), "") or inv.get("cluster_id", "")
    parts = []
    add = parts.append
    add(f"# Dell {model} 巡检分析报告\n")
    add(f"> 生成：{dt.datetime.now().strftime('%Y-%m-%d %H:%M')} · 工具 v{VERSION} · 只读离线分析，结论不替代 Dell 官方 Support\n")
    add("## 1. 概览\n\n" + table(["项目", "结果"], [
        ["集群名", topo.get("name", "N/A")], ["Global ID", topo.get("global_id", "N/A")],
        ["型号", info0.get("Model Number", "N/A")], ["Service Tag", info0.get("Service Tag", "N/A")],
        ["节点序列号", next((ap.get("serial_number") for ap in (a["nodes"][0]["basic"].get("appliances") or [])), info0.get("System psnt", "N/A"))],
        ["PowerStoreOS 版本", info0.get("Software Revision", topo.get("release_version", "N/A"))],
        ["节点数", f"{len(a['nodes'])}（{', '.join(n['node'] for n in a['nodes'])}）"],
        ["采集 Profile", ", ".join(inv.get("profiles", []) or [])],
        ["采集开始时间", inv.get("cluster_start_time", "N/A")],
        ["采集动作", f"成功 {inv.get('successful_actions', 'N/A')} / 失败 {inv.get('failed_actions', 'N/A')}"],
        ["系统模式", inv.get("local_system_mode", "N/A")],
        ["Data Path Primary", info0.get("Data Path Primary", "N/A")],
        ["存储类别", info0.get("Storage class", "N/A")],
    ]) + "\n")
    add("## 2. 集群拓扑\n\n" + table(["属性", "值"], [[k, v] for k, v in topo.items()]) + "\n")
    nd_rows = []
    for nd in a["nodes"]:
        i = nd["info"]
        nd_rows.append([nd["node"], nd["basic"].get("health", "N/A"), i.get("Software Revision", "N/A"),
                        i.get("Boot Mode", "N/A"), i.get("Bootcount", "N/A"),
                        i.get("SSH Enabled", "N/A"), i.get("DARE", "N/A"),
                        i.get("Management IP Address", "N/A")])
    add("## 3. 节点健康\n\n" + table(["节点", "--basic 结论", "软件版本", "Boot Mode", "Bootcount", "SSH", "DARE", "管理 IP"], nd_rows) + "\n> 注：``--basic/--battery/--network`` 等检查仅在主节点执行，peer 节点缺失属正常；battery 输出同时覆盖 Node A/B。\n")
    bb_rows = []
    for nd in a["nodes"]:
        for node, bb in nd["battery"].items():
            bb_rows.append([nd["node"] + "/" + node, bb.get("SERIAL NUMBER", "N/A"), bb.get("STATE OF CHARGE", "N/A") + "%",
                            bb.get("CAP DEGRADATION (Percent)", "N/A") + "%",
                            bb.get("CAP DEGRADATION THRESHOLD (Percent)", "N/A") + "%",
                            bb.get("SERVICE LIFE", "N/A"),
                            bb.get("CAP DEGRADATION THRESHOLD EXCEEDED", "N/A")])
    add("## 4. BBU 状态\n\n" + (table(["节点", "BBU SN", "SoC", "容量衰减", "更换阈值", "使用时长", "超阈值"], bb_rows) if bb_rows else "（无 battery 数据）") + "\n")
    dr_rows = []
    type_cnt = collections.Counter()
    total_tb = 0.0
    seen_devs = set()
    for nd in a["nodes"]:
        for d in nd["drives"]:
            key = (d["dev"], d["sn"])
            if key in seen_devs: continue
            seen_devs.add(key)
            type_cnt[d["type"]] += 1
            m = re.match(r"([\d.]+)\s*TB", d["size"])
            if m:
                total_tb += float(m.group(1))
            dr_rows.append([nd["node"], d["bay"], d["dev"], d["sn"], d["size"], d["fw"], d["type"]])
    add("## 5. 磁盘清单\n\n" + table(["节点", "盘位", "设备", "SN", "容量", "FW", "类型"], dr_rows) +
        f"\n\n盘型统计：{dict(type_cnt)} · 总裸容量约 {total_tb:.2f} TB\n")
    hw_rows = []
    for nd in a["nodes"]:
        hw_rows.append([nd["node"], nd["network"].get("total", 0), len(nd["ipmi_bad"]),
                        len(nd["sel"].get("on_battery", [])),
                        sum(sum(s.values()) for s in (nd["coredump"] or {}).values())])
    add("## 6. 硬件健康汇总\n\n" + table(["节点", "布线 [ERROR]", "IPMI 非 ok", "电池供电事件", "core dump"], hw_rows) + "\n")
    if a["nodes"] and a["nodes"][0]["network"].get("errors"):
        add("### 布线检查 [ERROR] 明细\n\n" + table(["错误"], [[e] for e in a["nodes"][0]["network"]["errors"][:20]]) + "\n")
    if a["nodes"] and a["nodes"][0]["ipmi_bad"]:
        add("### IPMI 非 ok 传感器\n\n" + table(["传感器", "读数", "状态"], [[x["sensor"], x["reading"], x["status"]] for x in a["nodes"][0]["ipmi_bad"][:20]]) + "\n")
    cap_rows = []
    for nd in a["nodes"]:
        for r in nd["df"]:
            if r["mount"] in ("/", "/cyc_var", "/cyc_node") or r["pct"] >= 80:
                cap_rows.append([nd["node"], r["mount"], f"{r['used']/1048576:.1f} GiB", f"{r['avail']/1048576:.1f} GiB", f"{r['pct']}%"])
    add("## 7. 容量（节点分区）\n\n" + (table(["节点", "挂载点", "已用", "可用", "使用率"], cap_rows) if cap_rows else "（无 df 数据）") + "\n")
    log_rows = []
    for name, lg in (("dc_log", a["dc_log"]), ("dc_log_peer", a["dc_log_peer"])):
        if lg and lg.get("total"):
            log_rows.append([name, lg.get("earliest", "")[:19], lg.get("end", "")[:19], lg.get("total", 0),
                             lg.get("windows", {}).get("1", {}), lg.get("windows", {}).get("7", {}),
                             lg.get("windows", {}).get("30", {})])
    add("## 8. 服务日志分析\n\n" + table(["日志", "最早", "最晚", "事件数", "最近 1 天", "最近 7 天", "最近 30 天"], log_rows) + "\n")
    if a["dc_log"].get("top"):
        add("### WARNING+ 高频重复事件（全部窗口）\n\n" +
            table(["数量", "Severity", "消息"], [[t["count"], t["severity"], t["message"]] for t in a["dc_log"]["top"][:10]]) + "\n")
    if a["dc_log"].get("err_lines"):
        add("### 最近 ERROR+ 样本（最多 40 条）\n\n```\n" + "\n".join(a["dc_log"]["err_lines"][:40]) + "\n```\n")
    dm_rows = [[nd["node"], ", ".join(f"{d['name']}×{d['count']}" for d in nd["dmesg"]) or "无风险关键字"]
               for nd in a["nodes"]]
    add("## 9. 内核日志风险关键字（dmesg）\n\n" + table(["节点", "命中"], dm_rows) + "\n")
    add("## 10. 远程支持\n\n" + table(["节点", "type", "Observability", "RSC"],
        [[nd["node"], nd["remote_support"].get("type", "N/A"), nd["remote_support"].get("observability", "N/A"),
          nd["remote_support"].get("rsc", "N/A")] for nd in a["nodes"]]) + "\n")
    add("## 11. 风险与建议\n\n" + table(["级别", "项目", "证据", "建议"], findings(a)) + "\n")
    add("## 12. 附录\n\n- 日志包：`" + str(a["input"]) + "`\n- 解包目录：`" + str(a["extracted"]) + "`\n- Journal 覆盖："
        + table(["文件", "最旧活跃", "最旧归档"], [[k, v.get("oldest_active_journal_file", "N/A"), v.get("oldest_archive_journal_file", "N/A")]
                                             for k, v in a["journal"].items()])
        + "\n- JSON 摘要：powerstore_analysis_summary.json\n")
    return "\n".join(parts)

# ---------------- GUI / CLI ----------------

def pick_file():
    try:
        import tkinter as tk
        from tkinter import filedialog
        r = tk.Tk(); r.withdraw()
        p = filedialog.askopenfilename(title="选择 Dell PowerStore service data 日志包",
                                       filetypes=[("PowerStore service data", "*.tar *.tgz *.tar.gz *.tar.xz"), ("All files", "*.*")])
        r.destroy(); return Path(p) if p else None
    except Exception:
        return None

def pick_dir():
    try:
        import tkinter as tk
        from tkinter import filedialog
        r = tk.Tk(); r.withdraw()
        p = filedialog.askdirectory(title="选择报告输出目录（取消则自动创建）")
        r.destroy(); return Path(p) if p else None
    except Exception:
        return None

def main(argv=None):
    ap = argparse.ArgumentParser(description="Dell PowerStore service data 离线巡检报告生成工具")
    ap.add_argument("-i", "--input", help="日志包 .tar/.tgz/.tar.gz/.tar.xz；不填则弹出选择框")
    ap.add_argument("-o", "--output-dir", help="输出目录；不填则弹出选择框，取消则自动创建")
    ap.add_argument("--no-gui", action="store_true", help="禁用 GUI")
    args = ap.parse_args(argv)
    inp = Path(args.input).expanduser() if args.input else (None if args.no_gui else pick_file())
    if inp is None:
        s = input("请输入日志包路径：").strip().strip('"')
        inp = Path(s) if s else None
    if not inp or not inp.exists():
        print("错误：日志包不存在", file=sys.stderr); return 2
    out = Path(args.output_dir).expanduser() if args.output_dir else (None if args.no_gui else pick_dir())
    if out is None:
        out = inp.parent / ("powerstore_analysis_" + safe_name(inp.stem) + "_" + dt.datetime.now().strftime("%Y%m%d_%H%M%S"))
    out = out.resolve(); out.mkdir(parents=True, exist_ok=True)
    try:
        print(f"PowerStore Service Data Analyzer v{VERSION}")
        print("输入：", inp.resolve()); print("输出：", out)
        a = analyze(inp.resolve(), out)
        print("[5/5] 生成报告")
        write_text(out / "powerstore_analysis_summary.json", json.dumps(a, ensure_ascii=False, indent=2, default=str))
        info0 = a["nodes"][0]["info"] if a["nodes"] else {}
        topo = a["nodes"][0]["basic"].get("topology", {}) if a["nodes"] else {}
        model = (info0.get("Model Number", "") or "").split(" 900-")[0].strip() or "PowerStore"
        serial = next((ap_.get("serial_number") for ap_ in (a["nodes"][0]["basic"].get("appliances") or [])), "") if a["nodes"] else ""
        serial = serial or topo.get("global_id", "UNKNOWN")
        rpt = out / (safe_name(f"Dell {model} {serial} 巡检报告 {dt.datetime.now().strftime('%Y-%m-%d')}") + ".md")
        write_text(rpt, report(a))
        print("完成。\n报告：", rpt, "\nJSON：", out / "powerstore_analysis_summary.json")
        return 0
    except Exception as e:
        write_text(out / "powerstore_analysis_error.log", traceback.format_exc())
        print("分析失败：", e, file=sys.stderr)
        print("错误日志：", out / "powerstore_analysis_error.log", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())