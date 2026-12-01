"""Standalone HTML report renderers (per-channel & cross-channel comparison) and portable base64 exporter."""

from __future__ import annotations

import base64
import html
import mimetypes
import re
import urllib.parse
from datetime import datetime
from pathlib import Path
from typing import Any

from .analytics import fmt_views, tr_label
from .config import norm_lang

REPORT_STRINGS: dict[str, dict[str, str]] = {
    "en": {
        "ch_title": "OpenYtAnalyzer — Channel Report",
        "cmp_title": "OpenYtAnalyzer — Cross-Channel Comparison",
        "analyzed": "Videos Analyzed", "median": "Median Views", "top_avg": "Outliers Avg", "low_avg": "Low Avg",
        "playbook": "1. Channel Strategy & Playbook", "do": "Double Down On", "avoid": "Avoid",
        "templates": "Packaging Templates", "checklist": "Pre-Publish Checklist",
        "when": "When", "visual": "Visual", "title_pair": "Title",
        "feat_impact": "2. Thumbnail Feature Impact", "breakdowns": "3. Performance Breakdowns",
        "hooks": "Psychological Hooks", "layouts": "Layout Patterns", "words": "Word Count", "duration": "Duration Sweet Spot",
        "top_gal": "4. Top Performing Videos (Outliers)", "low_gal": "5. Lowest Performing Videos",
        "cmp_summary": "1. Competitive Strategy Synthesis", "shared": "Shared Winners Across Channels",
        "diffs": "Key Channel Differences", "actions": "Action Plan",
        "cmp_table": "2. Side-by-Side Channel Metrics", "cmp_matrix": "3. Feature Lift Matrix (Delta vs Channel Median)",
        "views": "views",
    },
    "tr": {
        "ch_title": "OpenYtAnalyzer — Kanal Raporu",
        "cmp_title": "OpenYtAnalyzer — Çoklu Kanal Karşılaştırma",
        "analyzed": "Analiz Edilen Video", "median": "Medyan İzlenme", "top_avg": "Tutanlar Ort.", "low_avg": "Zayıflar Ort.",
        "playbook": "1. Kanal Stratejisi ve Yönerge", "do": "Devam Et / Büyüt", "avoid": "Kaçın",
        "templates": "Kapak Şablonları", "checklist": "Yayın Öncesi Kontrol Listesi",
        "when": "Ne zaman", "visual": "Görsel", "title_pair": "Başlık",
        "feat_impact": "2. Kapak Özelliklerinin Etkisi", "breakdowns": "3. Performans Kırılımları",
        "hooks": "Psikolojik Kancalar", "layouts": "Yerleşim Düzeni", "words": "Kelime Sayısı", "duration": "Video Süresi",
        "top_gal": "4. En Yüksek Performanslı Videolar (Outliers)", "low_gal": "5. En Düşük Performanslı Videolar",
        "cmp_summary": "1. Rekabetçi Strateji Sentezi", "shared": "Kanallar Arası Ortak Kazananlar",
        "diffs": "Kanal Farklılıkları", "actions": "Eylem Planı",
        "cmp_table": "2. Yan Yana Kanal Metrikleri", "cmp_matrix": "3. Özellik Etki Matrisi (Kanal Medyanına Göre Fark)",
        "views": "izlenme",
    },
    "es": {
        "ch_title": "OpenYtAnalyzer — Informe del Canal",
        "cmp_title": "OpenYtAnalyzer — Comparativa de Canales",
        "analyzed": "Vídeos Analizados", "median": "Mediana", "top_avg": "Prom. Mejores", "low_avg": "Prom. Bajos",
        "playbook": "1. Estrategia y Guía del Canal", "do": "Potenciar", "avoid": "Evitar",
        "templates": "Plantillas", "checklist": "Lista Pre-Publicación",
        "when": "Cuándo", "visual": "Visual", "title_pair": "Título",
        "feat_impact": "2. Impacto por Característica", "breakdowns": "3. Desglose de Rendimiento",
        "hooks": "Ganchos Psicológicos", "layouts": "Diseño", "words": "Palabras", "duration": "Duración Óptima",
        "top_gal": "4. Vídeos con Mayor Rendimiento", "low_gal": "5. Vídeos con Menor Rendimiento",
        "cmp_summary": "1. Síntesis Competitiva", "shared": "Patrones Ganadores Compartidos",
        "diffs": "Diferencias Clave", "actions": "Plan de Acción",
        "cmp_table": "2. Métricas Lado a Lado", "cmp_matrix": "3. Matriz de Impacto por Característica",
        "views": "vistas",
    },
}

BASE_CSS = """
:root { --bg:#09090b; --surface:#111114; --surface-2:#18181c; --border:#27272a; --text:#f4f4f5; --muted:#a1a1aa; --good:#34d399; --mid:#fbbf24; --low:#f87171; }
* { box-sizing:border-box; }
body { margin:0; font-family:-apple-system,BlinkMacSystemFont,"Inter","Segoe UI",Roboto,sans-serif; background:var(--bg); color:var(--text); line-height:1.55; }
.wrap { max-width:1240px; margin:0 auto; padding:32px 24px 64px; }
header { border-bottom:1px solid var(--border); padding-bottom:18px; margin-bottom:24px; }
h1 { margin:0 0 6px; font-size:26px; letter-spacing:-0.02em; }
h2 { margin:32px 0 12px; font-size:18px; border-bottom:1px solid var(--border); padding-bottom:8px; }
h3 { margin:0 0 10px; font-size:14.5px; }
.meta { color:var(--muted); font-size:13.5px; }
.kpis { display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; margin-bottom:24px; }
.kpi { background:var(--surface); border:1px solid var(--border); border-radius:10px; padding:14px 16px; }
.kpi .k { font-size:11.5px; color:var(--muted); text-transform:uppercase; }
.kpi .v { font-size:24px; font-weight:700; margin-top:4px; font-variant-numeric:tabular-nums; }
.panel { background:var(--surface); border:1px solid var(--border); border-radius:10px; padding:18px 20px; margin-bottom:16px; }
.grid-2 { display:grid; grid-template-columns:repeat(auto-fit,minmax(340px,1fr)); gap:16px; }
.grid-3 { display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:14px; }
.tpl { background:var(--surface-2); border:1px solid var(--border); border-radius:8px; padding:14px; }
.tpl p { margin:5px 0; font-size:13px; color:var(--muted); }
.tpl strong { color:var(--text); }
ul { margin:0; padding-left:18px; }
li { margin-bottom:7px; color:var(--muted); font-size:13.5px; }
table { width:100%; border-collapse:collapse; font-size:13.5px; }
th,td { padding:8px 10px; border-bottom:1px solid var(--border); text-align:left; }
th { font-size:11px; color:var(--muted); text-transform:uppercase; }
.num { text-align:right; font-variant-numeric:tabular-nums; }
.pos { color:var(--good); }
.neg { color:var(--low); }
.bar-t { height:7px; background:var(--surface-2); border-radius:99px; overflow:hidden; min-width:80px; }
.bar-f { height:100%; border-radius:99px; }
.gallery { display:grid; grid-template-columns:repeat(auto-fill,minmax(270px,1fr)); gap:14px; }
.card { background:var(--surface); border:1px solid var(--border); border-radius:10px; overflow:hidden; display:flex; flex-direction:column; }
.thumb { position:relative; aspect-ratio:16/9; background:#000; display:block; }
.thumb img { width:100%; height:100%; object-fit:cover; display:block; }
.badge { position:absolute; top:8px; left:8px; padding:2px 7px; border-radius:5px; font-size:11.5px; font-weight:700; }
.b-good { background:rgba(52,211,153,0.9); color:#052e16; }
.b-low { background:rgba(248,113,113,0.9); color:#fff; }
.views { position:absolute; bottom:8px; right:8px; background:rgba(0,0,0,0.8); color:#fff; padding:2px 6px; border-radius:4px; font-size:11px; }
.cbody { padding:12px 13px; display:flex; flex-direction:column; gap:5px; }
.ctitle { margin:0; font-size:13.5px; }
.ctitle a { color:var(--text); text-decoration:none; }
.csum { margin:0; font-size:12px; color:var(--muted); }
.tags { display:flex; flex-wrap:wrap; gap:4px; margin-top:4px; }
.tag { font-size:11px; background:var(--surface-2); border:1px solid var(--border); padding:2px 6px; border-radius:4px; }
"""


def _bar_table(rows: list[dict[str, Any]]) -> str:
    if not rows:
        return "<p class='meta'>—</p>"
    mx = max((r.get("avg_outlier", 0) for r in rows), default=1.0) or 1.0
    trs = []
    for r in rows:
        val = r.get("avg_outlier", 0)
        w = min(100, int((val / mx) * 100))
        col = "var(--good)" if val >= 1.3 else ("var(--mid)" if val >= 0.9 else "var(--low)")
        trs.append(
            f"<tr><td>{html.escape(str(r['label']))}</td><td class='num'>{r['count']} ({r['pct']}%)</td>"
            f"<td><div class='bar-t'><div class='bar-f' style='width:{w}%;background:{col}'></div></div></td>"
            f"<td class='num'><strong>{val:.2f}x</strong></td></tr>"
        )
    return f"<table><tbody>{''.join(trs)}</tbody></table>"


def _gallery(rows: list[dict[str, Any]], lang: str, views_label: str) -> str:
    cards = []
    for r in rows[:16]:
        sc = r["outlier_score"]
        bcls = "b-good" if sc >= 1.2 else "b-low"
        yt = f"https://www.youtube.com/watch?v={urllib.parse.quote(r['video_id'])}"
        tags = [tr_label(str(r.get("hook_type") or "none"), lang), tr_label(str(r.get("layout_type") or "single_focus"), lang)]
        cards.append(
            f"<article class='card'><a class='thumb' href='{yt}' target='_blank'>"
            f"<img src='{html.escape(r['thumb_rel_path'])}' loading='lazy'>"
            f"<span class='badge {bcls}'>{sc:.2f}x</span>"
            f"<span class='views'>{fmt_views(r['view_count'])} {html.escape(views_label)}</span></a>"
            f"<div class='cbody'><h4 class='ctitle'><a href='{yt}' target='_blank'>{html.escape(r['title'])}</a></h4>"
            f"<p class='csum'>{html.escape(str(r.get('one_line_summary') or ''))}</p>"
            f"<div class='tags'>{''.join(f'<span class=tag>{html.escape(t)}</span>' for t in tags)}</div></div></article>"
        )
    return f"<div class='gallery'>{''.join(cards)}</div>"


def render_channel_report(
    channel_name: str,
    median_views: float,
    stats: dict[str, Any],
    playbook: dict[str, Any],
    model_label: str,
    lang: str = "en",
) -> str:
    lang = norm_lang(lang)
    s = REPORT_STRINGS[lang]
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    merged = stats["merged"]
    top_group = sorted([r for r in merged if r.get("group") == "top"], key=lambda x: x["outlier_score"], reverse=True)
    bot_group = sorted([r for r in merged if r.get("group") == "bottom"], key=lambda x: x["outlier_score"])
    if not top_group or not bot_group:
        ordered = sorted(merged, key=lambda x: x["outlier_score"], reverse=True)
        mid = max(1, len(ordered) // 2)
        top_group, bot_group = ordered[:mid], list(reversed(ordered[mid:]))
    top_ids = {r["video_id"] for r in top_group}
    bot_group = [r for r in bot_group if r["video_id"] not in top_ids]

    feat_rows = "".join(
        f"<tr><td>{html.escape(f['label'])}</td><td class='num'>{f['pct_all']}%</td><td class='num'>{f['pct_top']}%</td>"
        f"<td class='num'>{f['pct_low']}%</td><td class='num'>{f['avg_with']:.2f}x</td><td class='num'>{f['avg_without']:.2f}x</td>"
        f"<td class='num {'pos' if f['delta'] > 0.05 else ('neg' if f['delta'] < -0.05 else '')}'><strong>{f['delta']:+.2f}x</strong></td></tr>"
        for f in stats["feature_impact"]
    )
    tpls = "".join(
        f"<div class='tpl'><h4>{html.escape(str(tp.get('name', '')))}</h4>"
        f"<p><strong>{s['when']}:</strong> {html.escape(str(tp.get('when_to_use', '')))}</p>"
        f"<p><strong>{s['visual']}:</strong> {html.escape(str(tp.get('visual_formula', '')))}</p>"
        f"<p><strong>{s['title_pair']}:</strong> {html.escape(str(tp.get('title_pairing', '')))}</p></div>"
        for tp in (playbook.get("templates") or [])
    )

    return f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(channel_name)} — {s['ch_title']}</title><style>{BASE_CSS}</style></head>
<body><div class="wrap">
  <header><h1>{html.escape(channel_name)}</h1><div class="meta">{s['ch_title']} &bull; {html.escape(model_label)} &bull; {now}</div></header>
  <section class="kpis">
    <div class="kpi"><div class="k">{s['median']}</div><div class="v">{fmt_views(int(median_views))}</div></div>
    <div class="kpi"><div class="k">{s['analyzed']}</div><div class="v">{stats['total']}</div></div>
    <div class="kpi"><div class="k">{s['top_avg']}</div><div class="v pos">{stats['top_avg_outlier']:.2f}x</div></div>
    <div class="kpi"><div class="k">{s['low_avg']}</div><div class="v neg">{stats['low_avg_outlier']:.2f}x</div></div>
  </section>
  <h2>{s['playbook']}</h2>
  <div class="panel">
    <p style="margin-top:0;">{html.escape(str(playbook.get('executive_summary', '')))}</p>
    <div class="grid-2" style="margin-top:16px;">
      <div><h3 class="pos">{s['do']}</h3><ul>{''.join(f'<li>{html.escape(x)}</li>' for x in playbook.get('do_rules') or [])}</ul></div>
      <div><h3 class="neg">{s['avoid']}</h3><ul>{''.join(f'<li>{html.escape(x)}</li>' for x in playbook.get('dont_rules') or [])}</ul></div>
    </div>
  </div>
  {f'<div class="panel"><h3>{s["templates"]}</h3><div class="grid-3">{tpls}</div></div>' if tpls else ''}
  <h2>{s['feat_impact']}</h2>
  <div class="panel" style="overflow-x:auto;"><table><thead><tr><th>Feature</th><th class="num">All</th><th class="num">Top</th><th class="num">Low</th><th class="num">With</th><th class="num">Without</th><th class="num">Delta</th></tr></thead><tbody>{feat_rows}</tbody></table></div>
  <h2>{s['breakdowns']}</h2>
  <div class="grid-2">
    <div class="panel"><h3>{s['hooks']}</h3>{_bar_table(stats['hook_stats'])}</div>
    <div class="panel"><h3>{s['layouts']}</h3>{_bar_table(stats['layout_stats'])}</div>
    <div class="panel"><h3>{s['words']}</h3>{_bar_table(stats['word_stats'])}</div>
    <div class="panel"><h3>{s['duration']}</h3>{_bar_table(stats.get('duration_stats', []))}</div>
  </div>
  <h2>{s['top_gal']}</h2>{_gallery(top_group, lang, s['views'])}
  <h2>{s['low_gal']}</h2>{_gallery(bot_group, lang, s['views'])}
</div></body></html>"""


def render_comparison_report(
    comparison: dict[str, Any],
    playbook: dict[str, Any],
    model_label: str,
    lang: str = "en",
) -> str:
    lang = norm_lang(lang)
    s = REPORT_STRINGS[lang]
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    channels = comparison["channels"]
    ch_names = [c["channel_name"] for c in channels]

    ch_rows = "".join(
        f"<tr><td><strong>{html.escape(c['channel_name'])}</strong></td>"
        f"<td class='num'>{fmt_views(c['median_views'])}</td><td class='num'>{c['analyzed']}</td>"
        f"<td class='num pos'><strong>{c['top_outlier']:.2f}x</strong></td><td class='num'>{c['avg_words']}</td>"
        f"<td class='num'>{c['face_pct']}%</td><td class='num'>{c['dark_pct']}%</td>"
        f"<td>{html.escape(c['dominant_hook'])}</td><td>{html.escape(c['best_feature'])}</td></tr>"
        for c in channels
    )
    mat_head = "".join(f"<th class='num'>{html.escape(n)}</th>" for n in ch_names)
    mat_rows = ""
    for row in comparison["feature_matrix"]:
        cells = "".join(
            f"<td class='num {'pos' if row['deltas'].get(n, 0) > 0.05 else ('neg' if row['deltas'].get(n, 0) < -0.05 else '')}'>"
            f"<strong>{row['deltas'].get(n, 0):+.2f}x</strong></td>"
            for n in ch_names
        )
        badge = " <span class='pos'>★</span>" if row["consistent_winner"] else ""
        mat_rows += f"<tr><td>{html.escape(row['label'])}{badge}</td>{cells}</tr>"

    return f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{s['cmp_title']}</title><style>{BASE_CSS}</style></head>
<body><div class="wrap">
  <header><h1>{s['cmp_title']}</h1><div class="meta">{' vs '.join(html.escape(n) for n in ch_names)} &bull; {html.escape(model_label)} &bull; {now}</div></header>
  <h2>{s['cmp_summary']}</h2>
  <div class="panel">
    <p style="margin-top:0;">{html.escape(str(playbook.get('executive_summary', '')))}</p>
    <div class="grid-3" style="margin-top:16px;">
      <div><h3 class="pos">{s['shared']}</h3><ul>{''.join(f'<li>{html.escape(x)}</li>' for x in playbook.get('shared_winners') or [])}</ul></div>
      <div><h3>{s['diffs']}</h3><ul>{''.join(f'<li>{html.escape(x)}</li>' for x in playbook.get('channel_differences') or [])}</ul></div>
      <div><h3 class="pos">{s['actions']}</h3><ul>{''.join(f'<li>{html.escape(x)}</li>' for x in playbook.get('action_plan') or [])}</ul></div>
    </div>
  </div>
  <h2>{s['cmp_table']}</h2>
  <div class="panel" style="overflow-x:auto;"><table><thead><tr><th>Channel</th><th class="num">Median</th><th class="num">Videos</th><th class="num">Peak</th><th class="num">Avg Words</th><th class="num">Face</th><th class="num">Dark</th><th>Top Hook</th><th>Strongest Feature</th></tr></thead><tbody>{ch_rows}</tbody></table></div>
  <h2>{s['cmp_matrix']}</h2>
  <div class="panel" style="overflow-x:auto;"><table><thead><tr><th>Feature</th>{mat_head}</tr></thead><tbody>{mat_rows}</tbody></table></div>
</div></body></html>"""


def build_portable_html(workspace: Path, filename: str) -> bytes | None:
    """Inlines local thumbnail paths as base64 data URIs for standalone file downloads."""
    target = (workspace / filename).resolve()
    try:
        target.relative_to(workspace.resolve())
    except ValueError:
        return None
    if not target.is_file():
        return None
    text = target.read_text(encoding="utf-8")

    def _embed(match: re.Match[str]) -> str:
        rel = match.group(2)
        if rel.startswith(("http://", "https://", "data:")):
            return match.group(0)
        img = (workspace / rel).resolve()
        try:
            img.relative_to(workspace.resolve())
        except ValueError:
            return match.group(0)
        if not img.is_file():
            return match.group(0)
        ctype, _ = mimetypes.guess_type(str(img))
        b64 = base64.b64encode(img.read_bytes()).decode("ascii")
        return f'src="data:{ctype or "image/jpeg"};base64,{b64}"'

    return re.sub(r"""src=(['"])([^'"]+)\1""", _embed, text).encode("utf-8")
