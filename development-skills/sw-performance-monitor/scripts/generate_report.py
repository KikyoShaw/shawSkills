from __future__ import annotations

import argparse
import csv
import html
import json
import math
import os
import statistics
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

METRICS = {
    "cpu": {
        "source": "CpuPercentWholeMachineNormalized",
        "label": "CPU 使用率",
        "unit": "%",
        "color": "#2a78d6",
        "formatter": "percent",
    },
    "workingSet": {
        "source": "ActivePrivateWorkingSetBytes",
        "label": "活动的专用工作集",
        "unit": "bytes",
        "color": "#1baf7a",
        "formatter": "bytes",
    },
    "commit": {
        "source": "CommitSizeBytes",
        "label": "提交大小",
        "unit": "bytes",
        "color": "#eda100",
        "formatter": "bytes",
    },
    "gpu": {
        "source": "GpuEngineUtilizationSumPercent",
        "label": "GPU Engine 利用率合计",
        "unit": "% (GPU Engine sum)",
        "color": "#e34948",
        "formatter": "percent",
    },
    "dedicated": {
        "source": "DedicatedGpuMemoryBytes",
        "label": "专用显存",
        "unit": "bytes",
        "color": "#4a3aa7",
        "formatter": "bytes",
    },
    "shared": {
        "source": "SharedGpuMemoryBytes",
        "label": "共享显存",
        "unit": "bytes",
        "color": "#008300",
        "formatter": "bytes",
    },
    "ioReadBytes": {
        "source": "IoReadBytesPerSecond",
        "label": "I/O 读取吞吐",
        "unit": "bytes/s",
        "color": "#8e44ad",
        "formatter": "rate",
    },
    "ioWriteBytes": {
        "source": "IoWriteBytesPerSecond",
        "label": "I/O 写入吞吐",
        "unit": "bytes/s",
        "color": "#c0392b",
        "formatter": "rate",
    },
    "ioReadOps": {
        "source": "IoReadOperationsPerSecond",
        "label": "I/O 读取操作率",
        "unit": "ops/s",
        "color": "#2980b9",
        "formatter": "ops",
    },
    "ioWriteOps": {
        "source": "IoWriteOperationsPerSecond",
        "label": "I/O 写入操作率",
        "unit": "ops/s",
        "color": "#d35400",
        "formatter": "ops",
    },
}
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="从冻结的性能监控运行目录生成自包含 HTML 曲线和 JSON 摘要。"
    )
    parser.add_argument(
        "--run-dir",
        type=Path,
        required=True,
        help="包含 samples.csv、config.json 和 summary.json 的运行目录。",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="报告输出目录，默认写回 --run-dir。",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="允许覆盖已有的 report.html 和 report-summary.json。",
    )
    return parser.parse_args()


def read_json(path: Path) -> dict[str, Any]:
    try:
        with path.open("r", encoding="utf-8-sig") as handle:
            value = json.load(handle)
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"无法读取 JSON：{path}：{error}") from error
    if not isinstance(value, dict):
        raise ValueError(f"JSON 根值必须是对象：{path}")
    return value


def parse_timestamp(value: str) -> datetime:
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    if "+00:00" in text and text.count("+") == 1:
        base, zone = text.rsplit("+", 1)
        fraction = ""
        if "." in base:
            prefix, fraction = base.split(".", 1)
            fraction = "." + fraction[:6]
            base = prefix
        text = f"{base}{fraction}+{zone}"
    parsed = datetime.fromisoformat(text)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def parse_number(value: str | None) -> float | None:
    if value is None or not value.strip():
        return None
    try:
        number = float(value)
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def atomic_write(path: Path, content: str, force: bool) -> None:
    if path.exists() and not force:
        raise FileExistsError(f"输出文件已存在，使用 --force 才能覆盖：{path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    finally:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass


def load_rows(samples_path: Path) -> list[dict[str, Any]]:
    try:
        handle = samples_path.open("r", encoding="utf-8-sig", newline="")
    except OSError as error:
        raise ValueError(f"无法读取采样文件：{samples_path}：{error}") from error

    with handle:
        reader = csv.DictReader(handle)
        required = {"TimestampUtc", "ProcessCount"}
        missing = sorted(required - set(reader.fieldnames or []))
        if missing:
            raise ValueError(f"samples.csv 缺少字段：{', '.join(missing)}")

        rows: list[dict[str, Any]] = []
        for index, raw in enumerate(reader, start=2):
            try:
                timestamp = parse_timestamp(raw["TimestampUtc"])
                process_count = int(raw["ProcessCount"])
            except (KeyError, ValueError) as error:
                raise ValueError(f"第 {index} 行的时间或进程数无效：{error}") from error
            row: dict[str, Any] = {
                "timestamp": timestamp.isoformat().replace("+00:00", "Z"),
                "timestampMs": timestamp.timestamp() * 1000,
                "processCount": process_count,
            }
            for key, metric in METRICS.items():
                row[key] = parse_number(raw.get(metric["source"]))
            rows.append(row)

    rows.sort(key=lambda row: (row["timestampMs"], row["processCount"]))
    return rows


def metric_summary(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    values = [row[key] for row in rows if row[key] is not None]
    metric = METRICS[key]
    if not values:
        return {
            "label": metric["label"],
            "source": metric["source"],
            "unit": metric["unit"],
            "validCount": 0,
            "missingCount": len(rows),
        }
    maximum = max(values)
    peak_index = next(index for index, row in enumerate(rows) if row[key] == maximum)
    first = next(row[key] for row in rows if row[key] is not None)
    last = next(row[key] for row in reversed(rows) if row[key] is not None)
    return {
        "label": metric["label"],
        "source": metric["source"],
        "unit": metric["unit"],
        "validCount": len(values),
        "missingCount": len(rows) - len(values),
        "min": min(values),
        "max": maximum,
        "average": statistics.fmean(values),
        "first": first,
        "last": last,
        "peakTimestampUtc": rows[peak_index]["timestamp"],
    }


def build_analysis(run_dir: Path, rows: list[dict[str, Any]]) -> dict[str, Any]:
    config = read_json(run_dir / "config.json")
    summary = read_json(run_dir / "summary.json")
    status_path = run_dir / "status.json"
    status = read_json(status_path) if status_path.exists() else None

    requested_duration = float(config.get("durationSeconds") or 0)
    interval = float(config.get("intervalSeconds") or 0)
    observed_seconds = 0.0
    if len(rows) > 1:
        observed_seconds = (rows[-1]["timestampMs"] - rows[0]["timestampMs"]) / 1000
    expected_by_config = (
        math.floor(requested_duration / interval) + 1 if interval > 0 and requested_duration > 0 else None
    )
    gaps: list[dict[str, Any]] = []
    if interval > 0:
        for previous, current in zip(rows, rows[1:]):
            gap_seconds = (current["timestampMs"] - previous["timestampMs"]) / 1000
            if gap_seconds > interval * 1.5:
                gaps.append(
                    {
                        "fromTimestampUtc": previous["timestamp"],
                        "toTimestampUtc": current["timestamp"],
                        "gapSeconds": round(gap_seconds, 3),
                    }
                )

    limitations = [
        "报告按冻结的 samples.csv 生成，不会重新读取进程或 Windows 性能计数器。",
        "活动的专用工作集和提交大小是采集器提供的进程范围值；若 scope 为 tree，则是进程树指标求和。",
        "GPU 作用域和聚合方式沿用采集器元数据，不能由报告脚本推断为进程级归属。",
    ]
    if summary.get("lastError"):
        limitations.append(f"采集器记录了错误：{summary['lastError']}")
    if gaps:
        limitations.append(f"检测到 {len(gaps)} 个超过采样间隔 1.5 倍的时间间隔，未做插值填补。")

    return {
        "schemaVersion": 1,
        "run": summary,
        "status": status,
        "config": config,
        "sampleCount": len(rows),
        "timeRange": {
            "firstTimestampUtc": rows[0]["timestamp"] if rows else None,
            "lastTimestampUtc": rows[-1]["timestamp"] if rows else None,
            "observedSeconds": observed_seconds,
        },
        "sampling": {
            "requestedDurationSeconds": requested_duration,
            "configuredIntervalSeconds": interval,
            "expectedSamplesByConfiguredDuration": expected_by_config,
            "actualRows": len(rows),
            "coverageEstimatePercent": (
                min(100.0, len(rows) / expected_by_config * 100)
                if expected_by_config
                else None
            ),
            "longGaps": gaps,
        },
        "metrics": {key: metric_summary(rows, key) for key in METRICS},
        "limitations": limitations,
    }


def js_json(value: Any) -> str:
    return (
        json.dumps(value, ensure_ascii=False, separators=(",", ":"))
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
        .replace(" ", "\\u2028")
        .replace(" ", "\\u2029")
    )


def build_html(rows: list[dict[str, Any]], analysis: dict[str, Any]) -> str:
    config = analysis["config"]
    run = analysis["run"]
    process_name = html.escape(str(config.get("rootProcessName") or "目标进程"))
    pid = html.escape(str(config.get("rootPid") or "未知"))
    state = str(run.get("state") or "unknown")
    state_label = {
        "completed": "采集完成",
        "running": "采集中",
        "stopped": "已停止",
        "target_exited": "目标已退出",
        "failed": "采集失败",
        "target_not_found": "未找到目标",
    }.get(state, state)
    requested_duration = run.get("requestedDurationSeconds", config.get("durationSeconds", 0))
    actual_duration = run.get("actualDurationSeconds", 0)
    interval = config.get("intervalSeconds", "未知")
    rows_json = js_json(rows)
    analysis_json = js_json(analysis)
    specs = [
        ("cpu", "CPU 使用率", "整机逻辑处理器归一化", "%"),
        ("memory", "内存", "活动的专用工作集与提交大小", "bytes"),
        ("gpu", "GPU Engine 利用率", "采集器提供的 GPU Engine 聚合口径", "%"),
        ("vram", "显存", "专用显存与共享显存", "bytes"),
        ("ioBytes", "I/O 吞吐", "进程树读写吞吐", "rate"),
        ("ioOps", "I/O 操作率", "进程树读写操作率", "ops"),
    ]
    specs_json = js_json(specs)
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{process_name} 性能监控报告</title>
<style>
:root{{--surface:#fcfcfb;--raised:#fff;--ink:#18212b;--muted:#66717e;--grid:#e6e9ed;--border:#d8dde3;--warn:#8b5b00;--ok:#147d4f}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--surface);color:var(--ink);font:14px/1.5 "Segoe UI","Microsoft YaHei",sans-serif}}main{{max-width:1240px;margin:auto;padding:34px 28px 52px}}header{{display:flex;justify-content:space-between;gap:24px;align-items:flex-start;margin-bottom:24px}}h1{{margin:0;font-size:28px}}h2{{margin:0;font-size:17px}}p{{margin:6px 0 0;color:var(--muted)}}.badge{{padding:7px 11px;border-radius:999px;background:#e6f5ed;color:var(--ok);font-weight:700;white-space:nowrap}}.meta,.notice,.card,details{{background:var(--raised);border:1px solid var(--border);border-radius:14px;box-shadow:0 10px 32px rgba(24,33,43,.08)}}.meta{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:1px;overflow:hidden;margin-bottom:18px}}.meta-item{{padding:15px 16px}}.meta-label,.sub{{color:var(--muted);font-size:12px}}.meta-value{{margin-top:4px;font-weight:700;word-break:break-word}}.notice{{padding:14px 16px;margin-bottom:18px;border-left:4px solid var(--warn)}}.charts{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}}.card{{padding:16px;min-width:0}}.legend{{display:flex;gap:10px;flex-wrap:wrap;margin:10px 0 2px;color:var(--muted);font-size:12px}}.legend span{{display:inline-flex;align-items:center;gap:5px}}.legend i{{width:18px;height:3px;border-radius:3px;display:inline-block}}svg{{display:block;width:100%;height:260px;overflow:visible}}.grid{{stroke:var(--grid);stroke-width:1}}.axis{{stroke:#c5cbd2;stroke-width:1}}.axis-text{{fill:var(--muted);font-size:11px}}.line{{fill:none;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}}.hit{{fill:transparent;cursor:crosshair}}.cross{{stroke:#596675;stroke-width:1;stroke-dasharray:3 4;opacity:0}}.plot{{position:relative}}.tooltip{{position:absolute;z-index:3;min-width:185px;padding:9px 10px;background:#18212b;color:white;border-radius:8px;pointer-events:none;opacity:0;transform:translate(10px,-50%);font-size:12px}}.tooltip strong{{display:block;margin-bottom:3px}}.tooltip-row{{display:flex;justify-content:space-between;gap:12px}}.tooltip-key{{color:#c9d2dc}}.kpis{{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px;margin-bottom:18px}}.kpi{{padding:14px;border:1px solid var(--border);border-radius:12px;background:var(--raised)}}.kpi-value{{margin-top:5px;font-size:19px;font-weight:750;font-variant-numeric:tabular-nums}}.kpi-delta{{color:var(--muted);font-size:12px}}details{{margin-top:18px;padding:13px 16px;box-shadow:none}}summary{{cursor:pointer;font-weight:700}}.table-wrap{{overflow:auto;max-height:420px;margin-top:12px}}table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}th,td{{padding:8px 10px;border-bottom:1px solid var(--grid);text-align:right;white-space:nowrap}}th:first-child,td:first-child{{text-align:left}}th{{position:sticky;top:0;background:#f4f6f8;color:var(--muted);font-size:12px}}footer{{margin-top:18px;color:var(--muted);font-size:12px}}@media(max-width:920px){{.meta,.kpis,.charts{{grid-template-columns:1fr 1fr}}.charts{{grid-template-columns:1fr}}header{{display:block}}}}@media(max-width:620px){{main{{padding:24px 14px 40px}}.meta,.kpis{{grid-template-columns:1fr 1fr}}}}
</style></head><body><main>
<header><div><h1>{process_name} 性能监控报告</h1><p>通用进程树 CPU、内存、GPU 与显存曲线</p></div><div class="badge">{html.escape(state_label)}</div></header>
<section class="meta"><div class="meta-item"><div class="meta-label">目标程序</div><div class="meta-value">{process_name} · PID {pid}</div></div><div class="meta-item"><div class="meta-label">实际时长</div><div class="meta-value">{float(actual_duration):.1f} 秒</div></div><div class="meta-item"><div class="meta-label">采样间隔配置</div><div class="meta-value">{html.escape(str(interval))} 秒</div></div><div class="meta-item"><div class="meta-label">样本数量</div><div class="meta-value">{len(rows)} 条</div></div></section>
<section class="notice"><strong>口径与限制：</strong>报告只读取已保存结果。活动的专用工作集、提交大小和 GPU 的作用域、来源与聚合方式沿用采集器元数据；缺失样本不插值。请求时长 {float(requested_duration):.1f} 秒，采样覆盖估算为 {analysis['sampling'].get('coverageEstimatePercent') if analysis['sampling'].get('coverageEstimatePercent') is not None else '未知'}%。</section>
<section class="kpis" id="kpis"></section><section class="charts" id="charts"></section>
<details><summary>查看样本表</summary><div class="table-wrap"><table id="data-table"></table></div></details>
<footer>原始数据：samples.csv · 统计摘要：report-summary.json · 本报告由 Skill 内离线脚本生成。</footer>
</main><script>
const DATA={rows_json};const ANALYSIS={analysis_json};const SPECS={specs_json};
const COLORS={{cpu:'#2a78d6',workingSet:'#1baf7a',commit:'#eda100',gpu:'#e34948',dedicated:'#4a3aa7',shared:'#008300',ioReadBytes:'#8e44ad',ioWriteBytes:'#c0392b',ioReadOps:'#2980b9',ioWriteOps:'#d35400'}};
function bytes(v){{if(v==null||!Number.isFinite(v))return'-';const u=['B','KiB','MiB','GiB','TiB'];let n=v,i=0;while(Math.abs(n)>=1024&&i<u.length-1){{n/=1024;i++}}return`${{n.toFixed(i?2:0)}} ${{u[i]}}`}}
function rate(v){{if(v==null||!Number.isFinite(v))return'-';const u=['B/s','KiB/s','MiB/s','GiB/s'];let n=v,i=0;while(Math.abs(n)>=1024&&i<u.length-1){{n/=1024;i++}}return`${{n.toFixed(i?2:0)}} ${{u[i]}}`}}
function ops(v){{return v==null||!Number.isFinite(v)?'-':`${{v.toFixed(2)}} ops/s`}}
function pct(v){{return v==null||v===0?'-':`${{v.toFixed(2)}}%`}}function date(ms){{return new Date(ms).toLocaleString('zh-CN',{{hour12:false}})}}function esc(v){{return String(v).replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]))}}function stats(k){{return ANALYSIS.metrics[k]||{{}}}}function formatMetric(key,v){{if(key==='cpu'||key==='gpu')return pct(v);if(key==='ioReadBytes'||key==='ioWriteBytes')return rate(v);if(key==='ioReadOps'||key==='ioWriteOps')return ops(v);return bytes(v)}}
const entries=[['workingSet','活动专用工作集',bytes],['commit','提交大小',bytes],['cpu','CPU',pct],['gpu','GPU Engine',pct],['dedicated','专用显存',bytes],['shared','共享显存',bytes],['ioReadBytes','I/O 读取吞吐',rate],['ioWriteBytes','I/O 写入吞吐',rate],['ioReadOps','I/O 读取操作率',ops],['ioWriteOps','I/O 写入操作率',ops]];
document.getElementById('kpis').innerHTML=entries.map(([k,l,f])=>{{const s=stats(k);return`<div class="kpi"><div class="sub">${{l}}</div><div class="kpi-value">${{s.average==null?'无数据':f(s.average)}}</div><div class="kpi-delta">峰值 ${{s.max==null?'无数据':f(s.max)}}</div></div>`}}).join('');
const chartDefs=[{{title:'CPU 使用率',sub:'整机逻辑处理器归一化',series:[['cpu','CPU 使用率',COLORS.cpu],]}},{{title:'内存',sub:'活动的专用工作集与提交大小',series:[['workingSet','活动的专用工作集',COLORS.workingSet],['commit','提交大小',COLORS.commit],]}},{{title:'GPU Engine 利用率',sub:'采集器提供的 GPU Engine 聚合口径',series:[['gpu','GPU Engine 利用率合计',COLORS.gpu],]}},{{title:'显存',sub:'专用显存与共享显存',series:[['dedicated','专用显存',COLORS.dedicated],['shared','共享显存',COLORS.shared],]}},{{title:'I/O 吞吐',sub:'进程树读写吞吐',series:[['ioReadBytes','读取吞吐',COLORS.ioReadBytes],['ioWriteBytes','写入吞吐',COLORS.ioWriteBytes],]}},{{title:'I/O 操作率',sub:'进程树读写操作率',series:[['ioReadOps','读取操作率',COLORS.ioReadOps],['ioWriteOps','写入操作率',COLORS.ioWriteOps],]}}];
function renderChart(def){{const w=1000,h=260,m={{l:58,r:18,t:16,b:34}},pw=w-m.l-m.r,ph=h-m.t-m.b;const vals=def.series.flatMap(s=>DATA.map(r=>r[s[0]]).filter(v=>v!=null&&Number.isFinite(v)));let max=Math.max(...vals,1),min=Math.min(...vals,0);if(min>0)min=0;if(max===min)max=min+1;const x=i=>m.l+(DATA.length<=1?0:i/(DATA.length-1)*pw),y=v=>m.t+(1-(v-min)/(max-min))*ph;const fmt=def.title==='CPU 使用率'||def.title.startsWith('GPU')?pct:def.title==='I/O 吞吐'?rate:def.title==='I/O 操作率'?ops:bytes;const ticks=Array.from({{length:5}},(_,i)=>min+(max-min)*i/4);const yt=ticks.map(v=>`<line class="grid" x1="${{m.l}}" x2="${{w-m.r}}" y1="${{y(v)}}" y2="${{y(v)}}"></line><text class="axis-text" x="${{m.l-9}}" y="${{y(v)+4}}" text-anchor="end">${{esc(fmt(v))}}</text>`).join('');const xt=[0,Math.floor((DATA.length-1)/2),Math.max(DATA.length-1,0)].filter((v,i,a)=>a.indexOf(v)===i).map(i=>`<text class="axis-text" x="${{x(i)}}" y="${{h-9}}" text-anchor="${{i===0?'start':i===DATA.length-1?'end':'middle'}}">${{esc(date(DATA[i]?.timestampMs||0))}}</text>`).join('');const paths=def.series.map(s=>{{let d='',open=false;DATA.forEach((r,i)=>{{if(r[s[0]]==null||!Number.isFinite(r[s[0]])){{open=false;return}}d+=`${{open?'L':'M'}} ${{x(i)}} ${{y(r[s[0]])}} `;open=true}});return`<path class="line" stroke="${{s[2]}}" d="${{d}}"></path>`}}).join('');const card=document.createElement('article');card.className='card';card.innerHTML=`<h2>${{def.title}}</h2><div class="sub">${{def.sub}}</div><div class="legend">${{def.series.map(s=>`<span><i style="background:${{s[2]}}"></i>${{s[1]}}</span>`).join('')}}</div><div class="plot"><svg viewBox="0 0 ${{w}} ${{h}}" role="img" aria-label="${{def.title}} 曲线"><g>${{yt}}<line class="axis" x1="${{m.l}}" x2="${{w-m.r}}" y1="${{h-m.b}}" y2="${{h-m.b}}"></line>${{xt}}${{paths}}<line class="cross" x1="0" x2="0" y1="${{m.t}}" y2="${{h-m.b}}"></line><rect class="hit" x="${{m.l}}" y="${{m.t}}" width="${{pw}}" height="${{ph}}"></rect></g></svg><div class="tooltip"></div></div>`;const svg=card.querySelector('svg'),hit=card.querySelector('.hit'),cross=card.querySelector('.cross'),tip=card.querySelector('.tooltip');hit.addEventListener('mousemove',e=>{{const rect=svg.getBoundingClientRect(),lx=(e.clientX-rect.left)/rect.width*w,i=Math.max(0,Math.min(DATA.length-1,Math.round((lx-m.l)/pw*(DATA.length-1)))),r=DATA[i],xx=x(i);cross.setAttribute('x1',xx);cross.setAttribute('x2',xx);cross.style.opacity='1';tip.innerHTML=`<strong>${{esc(date(r.timestampMs))}}</strong>`+def.series.map(s=>`<div class="tooltip-row"><span class="tooltip-key">${{esc(s[1])}}</span><span>${{esc(formatMetric(s[0],r[s[0]]))}}</span></div>`).join('');tip.style.opacity='1';tip.style.left=`${{Math.min(78,Math.max(4,xx/w*100))}}%`;tip.style.top='35%'}});hit.addEventListener('mouseleave',()=>{{cross.style.opacity='0';tip.style.opacity='0'}});document.getElementById('charts').appendChild(card)}}
chartDefs.forEach(renderChart);const cols=[['timestamp','时间'],['processCount','进程数'],['cpu','CPU %'],['workingSet','活动专用工作集'],['commit','提交大小'],['gpu','GPU Engine %'],['dedicated','专用显存'],['shared','共享显存'],['ioReadBytes','I/O 读吞吐'],['ioWriteBytes','I/O 写吞吐'],['ioReadOps','I/O 读操作率'],['ioWriteOps','I/O 写操作率']];document.getElementById('data-table').innerHTML='<thead><tr>'+cols.map(c=>`<th>${{c[1]}}</th>`).join('')+'</tr></thead><tbody>'+DATA.map(r=>'<tr>'+cols.map(([k])=>`<td>${{k==='timestamp'?esc(date(r.timestampMs)):k==='processCount'?r[k]:formatMetric(k,r[k])}}</td>`).join('')+'</tr>').join('')+'</tbody>';
</script></body></html>'''


def main() -> int:
    args = parse_args()
    run_dir = args.run_dir.resolve()
    output_dir = (args.output_dir or run_dir).resolve()
    if not run_dir.is_dir():
        print(f"运行目录不存在：{run_dir}", file=sys.stderr)
        return 2
    try:
        rows = load_rows(run_dir / "samples.csv")
        analysis = build_analysis(run_dir, rows)
        atomic_write(output_dir / "report-summary.json", json.dumps(analysis, ensure_ascii=False, indent=2), args.force)
        atomic_write(output_dir / "report.html", build_html(rows, analysis), args.force)
    except (FileNotFoundError, FileExistsError, ValueError, OSError) as error:
        print(f"报告生成失败：{error}", file=sys.stderr)
        return 2
    print(json.dumps({
        "report": str(output_dir / "report.html"),
        "summary": str(output_dir / "report-summary.json"),
        "sampleCount": len(rows),
        "state": analysis["run"].get("state"),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
