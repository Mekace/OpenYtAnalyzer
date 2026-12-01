"""Per-channel statistics, cross-channel comparison engine, YouTube Studio CSV analytics, and localized labels."""

from __future__ import annotations

import csv
import io
import json
import re
import statistics
from dataclasses import asdict
from pathlib import Path
from typing import Any

from .config import LANG_NAMES, norm_lang
from .providers import PLAYBOOK_SCHEMA, call_llm, normalize_vision_dict
from .youtube import CancelToken, VideoRecord

LABELS_BY_LANG: dict[str, dict[str, str]] = {
    "en": {
        "curiosity_gap": "Curiosity gap", "proof_or_result": "Proof / Result", "benchmark_or_proof": "Proof / Result",
        "comparison_vs": "Comparison (VS)", "warning_or_shock": "Warning / Shock", "challenge_or_story": "Challenge / Story",
        "tutorial_or_guide": "Tutorial / Guide", "build_or_tutorial": "Tutorial / Guide", "news_or_reaction": "News / Reaction",
        "news_or_release": "News / Release", "list_or_ranking": "List / Ranking", "tier_or_list": "List / Ranking", "none": "No clear hook",
        "single_focus": "Single focal point", "split_comparison": "Split / Comparison", "face_plus_object": "Face + Subject",
        "face_plus_visual": "Face + Subject", "before_after": "Before / After", "action_scene": "Action / Scene",
        "text_heavy": "Text heavy", "diagram_or_architecture": "Diagram / Visual", "collage_cluttered": "Collage / Cluttered",
        "shocked": "Shocked", "excited": "Excited", "happy": "Happy", "serious": "Serious", "confused": "Confused", "skeptical": "Skeptical", "neutral": "Neutral",
        "no_text": "No text", "repeats_title": "Repeats title", "complements_title": "Complements title", "contradicts_or_teases": "Teases / Tension",
        "clean": "Clean", "medium": "Medium", "cluttered": "Cluttered", "high": "High", "low": "Low",
    },
    "tr": {
        "curiosity_gap": "Merak boşluğu", "proof_or_result": "Kanıt / Sonuç", "benchmark_or_proof": "Kanıt / Sonuç",
        "comparison_vs": "Karşılaştırma (VS)", "warning_or_shock": "Uyarı / Şok", "challenge_or_story": "Meydan Okuma / Hikaye",
        "tutorial_or_guide": "Rehber / Nasıl Yapılır", "build_or_tutorial": "Rehber / Nasıl Yapılır", "news_or_reaction": "Haber / Tepki",
        "news_or_release": "Haber / Yeni Sürüm", "list_or_ranking": "Liste / Sıralama", "tier_or_list": "Liste / Sıralama", "none": "Belirgin kanca yok",
        "single_focus": "Tek ana odak", "split_comparison": "Bölünmüş / Karşılaştırma", "face_plus_object": "Yüz + Ana Obje",
        "face_plus_visual": "Yüz + Ana Obje", "before_after": "Önce / Sonra", "action_scene": "Aksiyon / Sahne",
        "text_heavy": "Metin ağırlıklı", "diagram_or_architecture": "Diyagram / Görsel", "collage_cluttered": "Kolaj / Kalabalık",
        "shocked": "Şaşkın", "excited": "Heyecanlı", "happy": "Mutlu", "serious": "Ciddi", "confused": "Kafası karışık", "skeptical": "Şüpheci", "neutral": "Nötr",
        "no_text": "Metinsiz", "repeats_title": "Başlığı tekrar ediyor", "complements_title": "Başlığı tamamlıyor", "contradicts_or_teases": "Gerilim kuruyor",
        "clean": "Sade", "medium": "Orta", "cluttered": "Kalabalık", "high": "Yüksek", "low": "Düşük",
    },
    "es": {
        "curiosity_gap": "Brecha de curiosidad", "proof_or_result": "Prueba / Resultado", "benchmark_or_proof": "Prueba / Resultado",
        "comparison_vs": "Comparación (VS)", "warning_or_shock": "Alerta / Impacto", "challenge_or_story": "Reto / Historia",
        "tutorial_or_guide": "Tutorial / Guía", "build_or_tutorial": "Tutorial / Guía", "news_or_reaction": "Noticia / Reacción",
        "news_or_release": "Noticia / Lanzamiento", "list_or_ranking": "Lista / Ranking", "tier_or_list": "Lista / Ranking", "none": "Sin gancho claro",
        "single_focus": "Un solo foco", "split_comparison": "Dividido / Comparación", "face_plus_object": "Rostro + Objeto",
        "face_plus_visual": "Rostro + Objeto", "before_after": "Antes / Después", "action_scene": "Acción / Escena",
        "text_heavy": "Mucho texto", "diagram_or_architecture": "Diagrama / Visual", "collage_cluttered": "Collage / Recargado",
        "shocked": "Sorprendido", "excited": "Emocionado", "happy": "Feliz", "serious": "Serio", "confused": "Confundido", "skeptical": "Escéptico", "neutral": "Neutral",
        "no_text": "Sin texto", "repeats_title": "Repite el título", "complements_title": "Complementa el título", "contradicts_or_teases": "Genera intriga",
        "clean": "Limpio", "medium": "Medio", "cluttered": "Recargado", "high": "Alto", "low": "Bajo",
    },
}

FEATURES_BY_LANG: dict[str, list[tuple[str, str]]] = {
    "en": [
        ("has_face", "Human face / character"), ("face_closeup", "Close-up expression"),
        ("has_text", "Text on thumbnail"), ("has_number_or_metric", "Numbers / Price / Metric"),
        ("has_brand_or_logo", "Brand / Logo / Icon"), ("has_object_or_product", "Featured object / product"),
        ("has_arrow_or_highlight", "Arrow / Circle / Highlight"), ("is_dark_theme", "Dark / moody palette"),
    ],
    "tr": [
        ("has_face", "Yüz / Karakter"), ("face_closeup", "Yakın çekim ifade"),
        ("has_text", "Kapakta metin"), ("has_number_or_metric", "Sayı / Fiyat / Metrik"),
        ("has_brand_or_logo", "Marka / Logo / İkon"), ("has_object_or_product", "Öne çıkan obje / ürün"),
        ("has_arrow_or_highlight", "Ok / Daire / Vurgu"), ("is_dark_theme", "Koyu / karanlık palet"),
    ],
    "es": [
        ("has_face", "Rostro / Personaje"), ("face_closeup", "Primer plano expresivo"),
        ("has_text", "Texto en miniatura"), ("has_number_or_metric", "Números / Precio / Dato"),
        ("has_brand_or_logo", "Marca / Logo / Ícono"), ("has_object_or_product", "Objeto / Producto"),
        ("has_arrow_or_highlight", "Flecha / Círculo / Resaltado"), ("is_dark_theme", "Paleta oscura"),
    ],
}

WORD_BUCKETS_BY_LANG = {
    "en": ["No text (0)", "Short (1-3)", "Medium (4-6)", "Long (7+)"],
    "tr": ["Metinsiz (0)", "Kısa (1-3)", "Orta (4-6)", "Uzun (7+)"],
    "es": ["Sin texto (0)", "Corto (1-3)", "Medio (4-6)", "Largo (7+)"],
}

DURATION_BUCKETS_BY_LANG = {
    "en": ["Short (<5m)", "Mid (5-12m)", "Long (12-22m)", "Deep Dive (22m+)"],
    "tr": ["Kısa (<5dk)", "Orta (5-12dk)", "Uzun (12-22dk)", "Derin (22dk+)"],
    "es": ["Corto (<5m)", "Medio (5-12m)", "Largo (12-22m)", "Extenso (22m+)"],
}


def get_labels(lang: str = "en") -> dict[str, str]:
    return LABELS_BY_LANG[norm_lang(lang)]


def tr_label(key: str, lang: str = "en") -> str:
    return get_labels(lang).get(key, key)


def fmt_views(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return str(n)


def load_existing_analyses(jsonl_path: Path) -> dict[str, dict[str, Any]]:
    cache: dict[str, dict[str, Any]] = {}
    if not jsonl_path.exists():
        return cache
    for line in jsonl_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
            if row.get("video_id"):
                cache[row["video_id"]] = row
        except json.JSONDecodeError:
            continue
    return cache


def compute_channel_stats(
    records: list[VideoRecord],
    analyses: dict[str, dict[str, Any]],
    lang: str = "en",
) -> dict[str, Any]:
    """Computes complete visual and performance breakdowns for a set of video records."""
    lang = norm_lang(lang)
    merged = [{**asdict(rec), **normalize_vision_dict(analyses[rec.video_id])} for rec in records if rec.video_id in analyses]
    if not merged:
        return {"total": 0, "merged": []}

    top_rows = [r for r in merged if r.get("group") == "top"] or [r for r in merged if r["outlier_score"] >= 1.3]
    low_rows = [r for r in merged if r.get("group") == "bottom"] or [r for r in merged if r["outlier_score"] < 0.9]

    def avg_out(rows: list[dict[str, Any]]) -> float:
        return round(statistics.mean(r["outlier_score"] for r in rows), 2) if rows else 0.0

    def rate(rows: list[dict[str, Any]], key: str) -> float:
        return round(100.0 * sum(1 for r in rows if r.get(key)) / len(rows), 1) if rows else 0.0

    feature_impact = []
    for key, label in FEATURES_BY_LANG[lang]:
        w = [r for r in merged if r.get(key) is True]
        wo = [r for r in merged if r.get(key) is False]
        aw, awo = avg_out(w), avg_out(wo)
        feature_impact.append({
            "key": key, "label": label, "count_true": len(w),
            "pct_all": round(100.0 * len(w) / len(merged), 1),
            "pct_top": rate(top_rows, key), "pct_low": rate(low_rows, key),
            "avg_with": aw, "avg_without": awo, "delta": round(aw - awo, 2) if (w and wo) else 0.0,
        })
    feature_impact.sort(key=lambda x: x["delta"], reverse=True)

    wb = WORD_BUCKETS_BY_LANG[lang]
    word_stats = []
    for label, pred in ((wb[0], lambda w: w == 0), (wb[1], lambda w: 1 <= w <= 3), (wb[2], lambda w: 4 <= w <= 6), (wb[3], lambda w: w >= 7)):
        sub = [r for r in merged if pred(int(r.get("word_count") or 0))]
        if sub:
            word_stats.append({"label": label, "count": len(sub), "pct": round(100.0 * len(sub) / len(merged), 1), "avg_outlier": avg_out(sub)})

    db = DURATION_BUCKETS_BY_LANG[lang]
    dur_rows = [r for r in merged if r.get("duration") and int(r["duration"]) > 0]
    duration_stats = []
    if dur_rows:
        for label, pred in ((db[0], lambda s: s < 300), (db[1], lambda s: 300 <= s < 720), (db[2], lambda s: 720 <= s < 1320), (db[3], lambda s: s >= 1320)):
            sub = [r for r in dur_rows if pred(int(r["duration"]))]
            if sub:
                duration_stats.append({"label": label, "count": len(sub), "pct": round(100.0 * len(sub) / len(dur_rows), 1), "avg_outlier": avg_out(sub)})

    def cat_breakdown(field: str) -> list[dict[str, Any]]:
        groups: dict[str, list[dict[str, Any]]] = {}
        for r in merged:
            groups.setdefault(str(r.get(field) or "none"), []).append(r)
        res = [
            {"raw": val, "label": tr_label(val, lang), "count": len(items), "pct": round(100.0 * len(items) / len(merged), 1), "avg_outlier": avg_out(items)}
            for val, items in groups.items()
        ]
        res.sort(key=lambda x: (x["avg_outlier"], x["count"]), reverse=True)
        return res

    color_counts: dict[str, int] = {}
    for r in top_rows:
        for col in r.get("dominant_colors") or []:
            c = str(col).strip().lower()
            if c:
                color_counts[c] = color_counts.get(c, 0) + 1

    return {
        "total": len(merged),
        "overall_avg_outlier": avg_out(merged),
        "top_avg_outlier": avg_out(top_rows),
        "low_avg_outlier": avg_out(low_rows),
        "avg_words": round(statistics.mean(int(r.get("word_count") or 0) for r in merged), 1),
        "top_outlier": max(r["outlier_score"] for r in merged),
        "face_pct": rate(merged, "has_face"),
        "dark_pct": rate(merged, "is_dark_theme"),
        "logo_pct": rate(merged, "has_brand_or_logo"),
        "metric_pct": rate(merged, "has_number_or_metric"),
        "feature_impact": feature_impact,
        "word_stats": word_stats,
        "duration_stats": duration_stats,
        "hook_stats": cat_breakdown("hook_type"),
        "layout_stats": cat_breakdown("layout_type"),
        "title_rel_stats": cat_breakdown("text_repeats_title"),
        "contrast_stats": cat_breakdown("contrast_level"),
        "top_colors": sorted(color_counts.items(), key=lambda x: x[1], reverse=True)[:8],
        "merged": merged,
    }


def compute_comparison_stats(
    per_channel: dict[str, dict[str, Any]],
    channel_medians: dict[str, float],
    lang: str = "en",
) -> dict[str, Any]:
    """Builds a true side-by-side cross-channel comparison without conflating separate channels."""
    rows = []
    for slug, cdata in per_channel.items():
        st = cdata["stats"]
        cname = cdata["channel_name"]
        top_hook = st["hook_stats"][0]["label"] if st.get("hook_stats") else "—"
        top_layout = st["layout_stats"][0]["label"] if st.get("layout_stats") else "—"
        best_feat = st["feature_impact"][0] if st.get("feature_impact") else None
        rows.append({
            "slug": slug,
            "channel_name": cname,
            "median_views": int(channel_medians.get(cname, 0)),
            "analyzed": st["total"],
            "top_outlier": st["top_outlier"],
            "top_avg": st["top_avg_outlier"],
            "low_avg": st["low_avg_outlier"],
            "avg_words": st["avg_words"],
            "face_pct": st["face_pct"],
            "dark_pct": st["dark_pct"],
            "logo_pct": st["logo_pct"],
            "metric_pct": st["metric_pct"],
            "dominant_hook": top_hook,
            "dominant_layout": top_layout,
            "best_feature": f"{best_feat['label']} ({best_feat['delta']:+.2f}x)" if best_feat else "—",
        })

    # Feature lift matrix across channels
    feature_matrix = []
    for key, label in FEATURES_BY_LANG[norm_lang(lang)]:
        per_ch_deltas: dict[str, float] = {}
        pos_count = 0
        for slug, cdata in per_channel.items():
            match = next((f for f in cdata["stats"]["feature_impact"] if f["key"] == key), None)
            d = match["delta"] if match else 0.0
            per_ch_deltas[cdata["channel_name"]] = d
            if d > 0.1:
                pos_count += 1
        feature_matrix.append({
            "key": key,
            "label": label,
            "deltas": per_ch_deltas,
            "consistent_winner": pos_count == len(per_channel) and len(per_channel) >= 2,
        })

    return {"channels": rows, "feature_matrix": feature_matrix}


def synthesize_channel_playbook(
    channel_name: str,
    stats: dict[str, Any],
    provider: str,
    model: str,
    api_key: str,
    ollama_url: str,
    disable_thinking: bool,
    lang: str,
    cancel_token: CancelToken | None = None,
    studio_summary: dict[str, Any] | None = None,
) -> dict[str, Any]:
    target_lang = LANG_NAMES[norm_lang(lang)]
    compact: dict[str, Any] = {
        "channel": channel_name,
        "total_analyzed": stats["total"],
        "top_avg_outlier": stats["top_avg_outlier"],
        "low_avg_outlier": stats["low_avg_outlier"],
        "feature_impact": stats["feature_impact"],
        "word_stats": stats["word_stats"],
        "duration_stats": stats["duration_stats"],
        "hook_stats": stats["hook_stats"],
        "layout_stats": stats["layout_stats"],
        "title_rel_stats": stats["title_rel_stats"],
    }
    if studio_summary and studio_summary.get("has_studio"):
        compact["studio"] = {
            "reach": studio_summary["reach"],
            "engagement": studio_summary["engagement"],
            "ctr_by_feature": studio_summary.get("ctr_by_feature", []),
        }

    prompt = (
        f'You are a senior YouTube strategist analyzing channel "{channel_name}". '
        "Adapt recommendations and 3 templates strictly to this channel's niche and data.\n\n"
        f"DATA:\n{json.dumps(compact, ensure_ascii=False)}\n\n"
        f"Write ALL text strictly in {target_lang}. Return ONLY one valid JSON object:\n"
        '{"executive_summary": "3-4 concrete sentences", "do_rules": ["5-6 rules with numbers"], '
        '"dont_rules": ["4-5 pitfalls"], "templates": [{"name": "...", "when_to_use": "...", "visual_formula": "...", "title_pairing": "..."}], '
        '"pre_publish_checklist": ["6 concise checks"]}'
    )
    try:
        return call_llm(provider, model, prompt, PLAYBOOK_SCHEMA, api_key=api_key, ollama_url=ollama_url, disable_thinking=disable_thinking, cancel_token=cancel_token)
    except Exception as exc:
        return {"executive_summary": f"Playbook synthesis skipped: {exc}", "do_rules": [], "dont_rules": [], "templates": [], "pre_publish_checklist": []}


def synthesize_comparison_playbook(
    comparison: dict[str, Any],
    provider: str,
    model: str,
    api_key: str,
    ollama_url: str,
    disable_thinking: bool,
    lang: str,
    cancel_token: CancelToken | None = None,
) -> dict[str, Any]:
    target_lang = LANG_NAMES[norm_lang(lang)]
    prompt = (
        "You are a senior YouTube competitive analyst comparing multiple channels side by side. "
        "Do NOT treat them as one channel — explicitly contrast what differentiates each channel, "
        "identify universal patterns that win across all channels, and recommend how a creator should position against them.\n\n"
        f"COMPARISON DATA:\n{json.dumps(comparison, ensure_ascii=False)}\n\n"
        f"Write ALL text strictly in {target_lang}. Return ONLY one valid JSON object:\n"
        '{"executive_summary": "3-4 comparative sentences", "shared_winners": ["3-5 patterns that work across channels"], '
        '"channel_differences": ["3-5 concrete contrasts naming each channel"], "action_plan": ["4-5 steps to outperform these channels"]}'
    )
    try:
        return call_llm(provider, model, prompt, PLAYBOOK_SCHEMA, api_key=api_key, ollama_url=ollama_url, disable_thinking=disable_thinking, cancel_token=cancel_token)
    except Exception as exc:
        return {"executive_summary": f"Comparison synthesis skipped: {exc}", "shared_winners": [], "channel_differences": [], "action_plan": []}


# ---------------------------------------------------------------------------
# YouTube Studio CSV Parser & 5-Pillar Diagnostics
# ---------------------------------------------------------------------------

STUDIO_COLUMN_ALIASES: dict[str, tuple[str, ...]] = {
    "video_id": ("content", "video id", "içerik", "contenido"),
    "title": ("video title", "video başlığı", "título del vídeo", "título del video"),
    "impressions": ("impressions", "gösterimler", "impresiones"),
    "ctr": ("impressions click-through rate", "gösterim tıklama oranı", "porcentaje de clics de las impresiones", "ctr"),
    "views": ("views", "görüntüleme", "izlenme", "vistas", "visualizaciones"),
    "unique_viewers": ("unique viewers", "benzersiz izleyici", "espectadores únicos", "usuarios únicos"),
    "returning_viewers": ("returning viewers", "geri dönen izleyici", "espectadores recurrentes"),
    "new_viewers": ("new viewers", "yeni izleyici", "espectadores nuevos"),
    "watch_time_hours": ("watch time (hours)", "izlenme süresi (saat)", "tiempo de visualización (horas)"),
    "avg_view_duration": ("average view duration", "ortalama görüntüleme süresi", "ortalama izleme süresi", "duración media de las visualizaciones"),
    "avg_pct_viewed": ("average percentage viewed", "ortalama görüntülenen yüzde", "ortalama izlenen yüzde", "porcentaje medio visto"),
    "likes": ("likes", "beğeniler", "me gusta"),
    "comments": ("comments added", "comments", "yorumlar", "comentarios"),
    "shares": ("shares", "paylaşımlar", "veces compartido"),
    "subscribers": ("subscribers", "aboneler", "suscriptores"),
    "subs_gained": ("subscribers gained", "kazanılan abone", "suscriptores ganados"),
    "subs_lost": ("subscribers lost", "kaybedilen abone", "suscriptores perdidos"),
    "revenue": ("your estimated revenue", "estimated revenue", "tahmini gelir", "ingresos estimados"),
    "rpm": ("rpm",),
    "cpm": ("playback-based cpm", "cpm"),
}


def _parse_num(val: Any) -> float | None:
    if val is None:
        return None
    s = re.sub(r"[^\d.,\-]", "", str(val).strip())
    if not s:
        return None
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".") if len(s.split(",")[-1]) <= 2 else s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def _parse_duration_sec(val: Any) -> float | None:
    if val is None:
        return None
    s = str(val).strip()
    if ":" not in s:
        return _parse_num(s)
    try:
        nums = [float(p) for p in s.split(":")]
    except ValueError:
        return None
    if len(nums) == 3:
        return nums[0] * 3600 + nums[1] * 60 + nums[2]
    if len(nums) == 2:
        return nums[0] * 60 + nums[1]
    return None


def parse_studio_csv(csv_text: str) -> list[dict[str, Any]]:
    reader = csv.DictReader(io.StringIO(csv_text.lstrip("\ufeff")))
    if not reader.fieldnames:
        return []
    header_map: dict[str, str] = {}
    for raw_col in reader.fieldnames:
        low = raw_col.strip().lower().replace("\u0307", "")
        for field, aliases in STUDIO_COLUMN_ALIASES.items():
            if field not in header_map and any(a == low or a in low for a in aliases):
                header_map[field] = raw_col

    rows: list[dict[str, Any]] = []
    for raw in reader:
        vid = str(raw.get(header_map.get("video_id", ""), "") or "").strip()
        title = str(raw.get(header_map.get("title", ""), "") or "").strip()
        if not vid or vid.lower() in ("total", "toplam"):
            continue
        rec: dict[str, Any] = {"video_id": vid, "title": title or vid}
        for key in (
            "impressions", "ctr", "views", "unique_viewers", "returning_viewers", "new_viewers",
            "watch_time_hours", "avg_pct_viewed", "likes", "comments", "shares",
            "subscribers", "subs_gained", "subs_lost", "revenue", "rpm", "cpm",
        ):
            col = header_map.get(key)
            rec[key] = _parse_num(raw.get(col)) if col else None
        avd_col = header_map.get("avg_view_duration")
        rec["avg_view_duration_sec"] = _parse_duration_sec(raw.get(avd_col)) if avd_col else None
        rows.append(rec)
    return rows


def compute_studio_analytics(
    studio_rows: list[dict[str, Any]],
    analyses: dict[str, dict[str, Any]] | None = None,
    lang: str = "en",
) -> dict[str, Any]:
    if not studio_rows:
        return {"has_studio": False}

    def _sum(k: str) -> float:
        return round(sum(r[k] for r in studio_rows if r.get(k) is not None), 2)

    def _avg(k: str) -> float | None:
        vals = [r[k] for r in studio_rows if r.get(k) is not None]
        return round(statistics.mean(vals), 2) if vals else None

    total_views = int(_sum("views"))
    avg_ctr = _avg("ctr")
    avg_apv = _avg("avg_pct_viewed")
    total_ret, total_new = int(_sum("returning_viewers")), int(_sum("new_viewers"))
    total_subs = int(_sum("subscribers"))

    hidden_gems, clickbait_traps, double_down = [], [], []
    if avg_ctr is not None and avg_apv is not None:
        for r in studio_rows:
            ctr, apv = r.get("ctr"), r.get("avg_pct_viewed")
            if ctr is None or apv is None:
                continue
            item = {"video_id": r["video_id"], "title": r["title"], "ctr": ctr, "apv": apv, "views": int(r.get("views") or 0)}
            if ctr < avg_ctr and apv >= avg_apv:
                hidden_gems.append(item)
            elif ctr >= avg_ctr and apv < avg_apv * 0.9:
                clickbait_traps.append(item)
            elif ctr >= avg_ctr and apv >= avg_apv:
                double_down.append(item)

    ctr_by_feature = []
    if analyses:
        joined = [{**r, **normalize_vision_dict(analyses[r["video_id"]])} for r in studio_rows if r["video_id"] in analyses and r.get("ctr") is not None]
        if len(joined) >= 3:
            for key, label in FEATURES_BY_LANG[norm_lang(lang)]:
                w = [x["ctr"] for x in joined if x.get(key) is True]
                wo = [x["ctr"] for x in joined if x.get(key) is False]
                if w and wo:
                    aw, awo = round(statistics.mean(w), 2), round(statistics.mean(wo), 2)
                    ctr_by_feature.append({"key": key, "label": label, "ctr_with": aw, "ctr_without": awo, "delta": round(aw - awo, 2)})
            ctr_by_feature.sort(key=lambda x: x["delta"], reverse=True)

    return {
        "has_studio": True,
        "video_count": len(studio_rows),
        "reach": {"impressions": int(_sum("impressions")), "avg_ctr": avg_ctr, "views": total_views, "unique_viewers": int(_sum("unique_viewers"))},
        "engagement": {
            "watch_time_hours": _sum("watch_time_hours"), "avg_view_duration_sec": _avg("avg_view_duration_sec"),
            "avg_pct_viewed": avg_apv, "likes": int(_sum("likes")), "comments": int(_sum("comments")), "shares": int(_sum("shares")),
        },
        "audience": {
            "returning_viewers": total_ret, "new_viewers": total_new,
            "returning_pct": round(100.0 * total_ret / (total_ret + total_new), 1) if (total_ret + total_new) > 0 else None,
        },
        "revenue": {"estimated_revenue": _sum("revenue"), "avg_rpm": _avg("rpm"), "avg_cpm": _avg("cpm")},
        "subscribers": {
            "net_subscribers": total_subs, "gained": int(_sum("subs_gained")), "lost": int(_sum("subs_lost")),
            "subs_per_1k_views": round(1000.0 * total_subs / total_views, 2) if total_views > 0 else 0.0,
        },
        "diagnosis": {
            "hidden_gems": sorted(hidden_gems, key=lambda x: x["apv"], reverse=True)[:8],
            "clickbait_traps": sorted(clickbait_traps, key=lambda x: x["ctr"], reverse=True)[:8],
            "double_down": sorted(double_down, key=lambda x: x["ctr"] * x["apv"], reverse=True)[:8],
        },
        "ctr_by_feature": ctr_by_feature,
    }


def generate_sample_studio_csv() -> str:
    return (
        "Content,Video title,Impressions,Impressions click-through rate (%),Views,Watch time (hours),"
        "Average view duration,Average percentage viewed (%),Unique viewers,Returning viewers,New viewers,"
        "Likes,Comments added,Shares,Subscribers,Subscribers gained,Subscribers lost,Your estimated revenue (USD),RPM (USD),Playback-based CPM (USD)\n"
        "sample_01,How I Rebuilt My Entire Workflow in 48 Hours,245000,9.4,31200,4180,0:08:02,58.4,24100,11200,12900,1840,215,310,620,655,35,284.50,9.12,16.40\n"
        "sample_02,Why Most Creators Quit Before Video 30,192000,4.1,9800,1520,0:09:18,64.2,8400,4900,3500,720,98,84,210,222,12,102.30,10.44,18.90\n"
        "sample_03,I Tested 7 Tools So You Don't Have To,310000,10.8,44500,2610,0:03:31,29.1,39200,9100,30100,1120,164,142,290,340,50,248.10,5.58,10.80\n"
        "sample_04,The Hidden Metric That Doubled My Growth,164000,8.7,19400,2890,0:08:56,61.0,15800,8200,7600,1310,176,225,480,498,18,215.40,11.10,20.20\n"
        "sample_05,My Honest Setup Tour 2026,128000,3.6,5900,890,0:09:03,60.5,5100,3800,1300,410,62,38,95,104,9,51.20,8.68,15.50\n"
        "sample_06,Stop Doing This Mistake on Every Upload,280000,9.9,36100,2190,0:03:38,31.4,31000,7800,23200,980,132,118,215,260,45,192.80,5.34,10.10\n"
    )
