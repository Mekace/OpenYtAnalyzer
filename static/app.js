/* OpenYtAnalyzer Frontend Controller */

const I18N = {
  en: {
    settings: "Settings", settings_title: "Settings", tab_general: "General", tab_api: "API",
    open_report: "Open HTML", download_report: "Download Portable Report",
    url_placeholder: "Paste a YouTube channel URL (e.g. https://www.youtube.com/@channel) and press Enter",
    add_channel: "Add Channel", provider: "Provider", model: "Model",
    custom_model_opt: "Enter custom model ID...", custom_model_ph: "Type custom vision model ID...",
    free_models: "Free Vision Models", paid_models: "Paid Vision Models", other_models: "Other",
    think_off: "Thinking: Off", think_on: "Thinking: On", off: "Off", on: "On",
    recent: "Recent", top: "Top", bottom: "Bottom",
    mode_individual: "Individual channel reports", mode_comparison: "Cross-channel comparison",
    refresh_report: "Refresh Reports", stop: "Stop", start_analysis: "Start Analysis", running: "Running...",
    empty_title: "No channel data yet", empty_desc: "Add one or more YouTube channels above to analyze their packaging, or jump into Studio Analytics / Pre-Publish Lab.",
    tab_playbook: "Playbook", tab_stats: "Statistics", tab_studio: "Studio Analytics", tab_prepublish: "Pre-Publish Lab", tab_gallery: "Gallery",
    lang_label: "Interface Language", lang_desc: "Updates UI, metrics glossary, AI prompts, and HTML reports.",
    default_think_label: "Thinking Mode", default_think_desc: "Keep off for faster batch analysis and reliable JSON output.",
    tour_setting_title: "Onboarding Tour", tour_setting_desc: "Replay the step-by-step interactive walkthrough.", replay_tour: "Start Tour",
    api_hint: "Keys are stored locally in config.json (chmod 600). Only vision-capable providers are listed.",
    key_saved_ph: "Saved (enter new key to replace)", clear: "Clear", cancel: "Cancel", save: "Save", close: "Close",
    scope_comparison: "Comparison", kpi_median: "Median Views", kpi_analyzed: "Videos Analyzed", kpi_top_avg: "Outliers Avg", kpi_low_avg: "Low Avg",
    summary: "Executive Summary", do_rules: "Double Down On", dont_rules: "Avoid", templates: "Packaging Templates",
    shared_winners: "Shared Winners", ch_diffs: "Channel Differences", action_plan: "Action Plan",
    when: "When to use", visual: "Visual formula", title_pair: "Title pairing", checklist: "Pre-Publish Checklist",
    no_playbook: "Run an analysis to generate strategy.", no_data: "No data.",
    guide_title: "YouTube Metrics Glossary: Reach, Engagement, Audience, Revenue & Outliers",
    guide_toggle_hide: "Hide", guide_toggle_show: "Show",
    guide_items: [
      { title: "Outlier Multiplier", chip: "1.0x · 3x · 10x", desc: "Video views ÷ channel median views. 1.0x is typical; 3x–10x signals an outlier that beat the channel norm by 3–10x." },
      { title: "Reach (Impressions & CTR)", chip: "Discovery", desc: "Impressions count thumbnails shown ≥50% on screen for ≥1s. CTR (%) is clicks ÷ impressions. Unique Viewers estimate distinct people reached." },
      { title: "Engagement (Watch Time, AVD, APV)", chip: "Retention", desc: "Watch Time (hours) is the strongest algorithm signal. AVD is average minutes watched; APV (%) is average % watched." },
      { title: "Audience & Subscribers", chip: "Loyalty", desc: "Tracks New, Casual, Regular, and Returning viewers alongside Demographics, Online Hours, and Subscribers Gained/Lost." },
      { title: "Revenue (RPM & CPM)", chip: "Monetization", desc: "RPM is net earnings per 1,000 views after YouTube's cut. CPM is what advertisers pay per 1,000 ad impressions." },
      { title: "Feature Delta", chip: "+0.85x / -0.40x", desc: "Difference in average multiplier when a visual feature is present vs absent. Positive (+) marks a winning pattern." }
    ],
    feat_impact_title: "Thumbnail Feature Impact", cmp_table_title: "Side-by-Side Channel Comparison", cmp_matrix_title: "Feature Lift Matrix Across Channels",
    col_feature: "Feature", col_all: "Overall", col_top: "In Top", col_low: "In Low", col_with: "With", col_without: "Without", col_delta: "Delta",
    col_cat: "Category", col_count: "Count", col_perf: "Performance", col_mult: "Avg Mult.",
    sec_hook: "Psychological Hooks", sec_layout: "Layout Patterns", sec_words: "Word Count", sec_title_rel: "Title vs Thumbnail Text", sec_dur: "Duration Sweet Spot",
    filter_all: "All", filter_top: "Outliers (1.3x+)", filter_low: "Low (<0.9x)", search_ph: "Search title or thumbnail text...", no_match: "No thumbnails match.",
    views_suffix: "views", m_hook: "Hook", m_layout: "Layout", m_text: "Thumbnail Text", m_title_rel: "Title Relation", m_face: "Face & Emotion", m_brands: "Brands / Logos", m_metric_theme: "Metric / Theme", m_colors: "Dominant Colors",
    no_text: "No text", none_val: "None", metric_yes: "Has number/metric", metric_no: "No metric", dark_yes: "Dark", dark_no: "Light", words_unit: "words", no_words: "No text",
    studio_drop_title: "Drop your YouTube Studio CSV export here",
    studio_drop_desc: "YouTube Studio → Analytics → Advanced Mode → Export current view (.csv). Supports EN, TR, and ES.",
    studio_load_sample: "Load Sample Data", studio_clear: "Clear Studio Data",
    st_impressions: "Impressions", st_ctr: "Avg CTR", st_watch_time: "Watch Time", st_avd: "AVD", st_apv: "APV",
    st_unique: "Unique Viewers", st_returning: "Returning", st_est_rev: "Estimated Revenue", st_net_subs: "Net Subscribers", st_subs_1k: "Subs / 1K Views",
    diag_gems: "Hidden Gems — Fix Thumbnail", diag_gems_sub: "High retention, low CTR. Swap packaging to unlock views.",
    diag_traps: "Clickbait Traps — Fix Intro", diag_traps_sub: "High CTR, early drop-off. Tighten the first 30 seconds.",
    diag_winners: "Double-Down Winners", diag_winners_sub: "High CTR and high retention. Replicate these formats.",
    ctr_feat_title: "CTR (%) Impact by Thumbnail Feature",
    pp_title_ph: "Enter your draft video title...", pp_drop_title: "Drop 2 to 4 candidate thumbnails here",
    pp_drop_desc: "Preview in a realistic YouTube feed (Desktop & Mobile) and let AI score & pick the winner.",
    pp_compare: "Compare & Pick Winner", pp_comparing: "Scoring candidates...", pp_clear: "Clear",
    pp_desktop: "Desktop Feed", pp_mobile: "Mobile Feed", pp_dark: "Dark YT", pp_light: "Light YT",
    pp_winner: "Winner", pp_clarity: "Clarity", pp_contrast: "Contrast", pp_curiosity: "Curiosity", pp_synergy: "Title Synergy", pp_mobile_r: "Mobile Readability",
    pp_need_2: "Upload at least 2 candidate thumbnails and enter a draft title.",
    toast_saved: "Settings saved.", toast_started: "Analysis started.", toast_regen: "Refreshing reports...", toast_done: "Reports ready.",
    toast_cancel: "Stopped immediately.", toast_add_url: "Add at least one YouTube channel URL.", toast_pick_model: "Select or enter a vision model.",
    toast_studio_ok: "YouTube Studio CSV imported.", toast_tour_offline: "Driver.js could not load.",
    status_loading: "Loading vision models...", status_ollama_on: "Ollama vision ready", status_ollama_off: "Ollama offline", status_ready: "ready", status_missing_key: "key missing",
    tour_next: "Next →", tour_prev: "← Back", tour_done: "Get Started",
    tour_steps: [
      { title: "Welcome to OpenYtAnalyzer", desc: "Analyze individual channels, compare multiple competitors side by side, import YouTube Studio CTR/Retention data, and test thumbnails before publishing." },
      { title: "1. Add Channels", desc: "Paste one or more YouTube channel URLs and press Enter. Choose individual reports, cross-channel comparison, or both." },
      { title: "2. Vision-Only Providers", desc: "Pick Ollama (Local), OpenAI, Claude, Gemini, OpenRouter, Groq, or SambaNova. Only vision-capable models are shown." },
      { title: "3. Thinking Mode", desc: "Keep Thinking Off for fast, clean JSON extraction." },
      { title: "4. Settings (General & API)", desc: "Switch language (EN / TR / ES) and manage API keys securely in local config.json." },
      { title: "5. Workspace Views", desc: "Switch seamlessly between Playbook, Statistics, Studio Analytics, Pre-Publish Lab, and Gallery." }
    ]
  },
  tr: {
    settings: "Ayarlar", settings_title: "Ayarlar", tab_general: "Genel", tab_api: "API",
    open_report: "HTML Aç", download_report: "Taşınabilir Rapor İndir",
    url_placeholder: "YouTube kanal linki yapıştır (örn: https://www.youtube.com/@kanal) ve Enter'a bas",
    add_channel: "Kanal Ekle", provider: "Sağlayıcı", model: "Model",
    custom_model_opt: "Özel model ID gir...", custom_model_ph: "Özel vision model ID yaz...",
    free_models: "Ücretsiz Vision Modeller", paid_models: "Ücretli Vision Modeller", other_models: "Diğer",
    think_off: "Düşünme: Kapalı", think_on: "Düşünme: Açık", off: "Kapalı", on: "Açık",
    recent: "Son", top: "İyi", bottom: "Zayıf",
    mode_individual: "Tekil kanal raporları", mode_comparison: "Kanal karşılaştırma raporu",
    refresh_report: "Raporları Yenile", stop: "Durdur", start_analysis: "Analizi Başlat", running: "Çalışıyor...",
    empty_title: "Henüz kanal verisi yok", empty_desc: "Yukarıya bir veya birkaç YouTube kanalı ekleyip analiz başlat, ya da Studio Analizi / Yayın Öncesi Lab sekmelerini kullan.",
    tab_playbook: "Yönerge", tab_stats: "İstatistikler", tab_studio: "Studio Analizi", tab_prepublish: "Yayın Öncesi Lab", tab_gallery: "Galeri",
    lang_label: "Arayüz Dili", lang_desc: "Arayüz, metrik rehberi, AI promptları ve HTML raporlarını günceller.",
    default_think_label: "Düşünme (Thinking) Modu", default_think_desc: "Kapalı tutmak toplu analizi hızlandırır ve JSON hatalarını önler.",
    tour_setting_title: "İlk Kullanım Turu", tour_setting_desc: "Adım adım rehberi yeniden başlat.", replay_tour: "Turu Başlat",
    api_hint: "Anahtarlar yalnızca config.json (chmod 600) içinde saklanır. Sadece görsel (vision) destekli sağlayıcılar listelenir.",
    key_saved_ph: "Kayıtlı (değiştirmek için yeni anahtar gir)", clear: "Sil", cancel: "Vazgeç", save: "Kaydet", close: "Kapat",
    scope_comparison: "Karşılaştırma", kpi_median: "Medyan İzlenme", kpi_analyzed: "Analiz Edilen Video", kpi_top_avg: "Tutanlar Ort.", kpi_low_avg: "Zayıflar Ort.",
    summary: "Yönetici Özeti", do_rules: "Devam Et / Büyüt", dont_rules: "Kaçın", templates: "Kapak Şablonları",
    shared_winners: "Ortak Kazanan Kalıplar", ch_diffs: "Kanal Farklılıkları", action_plan: "Eylem Planı",
    when: "Ne zaman", visual: "Görsel formül", title_pair: "Başlık uyumu", checklist: "Yayın Öncesi Kontrol Listesi",
    no_playbook: "Strateji oluşturmak için analiz çalıştır.", no_data: "Veri yok.",
    guide_title: "YouTube Metrik Rehberi: Erişim, Etkileşim, İzleyici, Gelir ve Çarpanlar",
    guide_toggle_hide: "Gizle", guide_toggle_show: "Göster",
    guide_items: [
      { title: "Çarpan (Outlier Skoru)", chip: "1.0x · 3x · 10x", desc: "Video izlenmesi ÷ kanal medyanı. 1.0x kanalın normalidir; 3x–10x normalin 3–10 katı izlenen istisna videodur." },
      { title: "Erişim (Gösterim & CTR)", chip: "Keşif", desc: "Gösterim, kapağın en az 1 sn ve %50 görünür şekilde ekrana gelmesidir. CTR (%) tıklama ÷ gösterimdir." },
      { title: "Etkileşim (İzlenme Süresi, AVD, APV)", chip: "Tutunma", desc: "İzlenme Süresi (saat) algoritmanın en güçlü sinyalidir. AVD ortalama süre, APV (%) ortalama izlenen yüzdedir." },
      { title: "İzleyici ve Aboneler", chip: "Sadakat", desc: "Yeni, ara sıra ve geri dönen izleyici dağılımı ile video başına kazanılan/kaybedilen aboneleri gösterir." },
      { title: "Gelir (RPM & CPM)", chip: "Monetizasyon", desc: "RPM 1.000 izlenme başına net kazancın, CPM reklamverenlerin 1.000 gösterim için ödediği tutardır." },
      { title: "Özellik Farkı (Delta)", chip: "+0.85x / -0.40x", desc: "Özellik kapakta varkenki ortalama çarpan ile yokkenki fark. Pozitif (+) kazandıran kalıbı gösterir." }
    ],
    feat_impact_title: "Kapak Özelliklerinin Etkisi", cmp_table_title: "Yan Yana Kanal Karşılaştırması", cmp_matrix_title: "Kanallar Arası Özellik Etki Matrisi",
    col_feature: "Özellik", col_all: "Genel", col_top: "Tutanlarda", col_low: "Zayıflarda", col_with: "Var İken", col_without: "Yok İken", col_delta: "Fark",
    col_cat: "Kategori", col_count: "Adet", col_perf: "Performans", col_mult: "Ort. Çarpan",
    sec_hook: "Psikolojik Kanca", sec_layout: "Yerleşim Düzeni", sec_words: "Kelime Sayısı", sec_title_rel: "Başlık - Kapak İlişkisi", sec_dur: "Video Süresi",
    filter_all: "Tümü", filter_top: "Tutanlar (1.3x+)", filter_low: "Zayıflar (<0.9x)", search_ph: "Başlık veya kapak yazısı ara...", no_match: "Eşleşen kapak yok.",
    views_suffix: "izlenme", m_hook: "Kanca", m_layout: "Yerleşim", m_text: "Kapak Metni", m_title_rel: "Başlık İlişkisi", m_face: "Yüz & Duygu", m_brands: "Markalar / Logolar", m_metric_theme: "Sayı / Tema", m_colors: "Baskın Renkler",
    no_text: "Metin yok", none_val: "Yok", metric_yes: "Sayı/Metrik var", metric_no: "Sayı yok", dark_yes: "Koyu", dark_no: "Açık", words_unit: "kelime", no_words: "Metinsiz",
    studio_drop_title: "YouTube Studio CSV dosyanı buraya bırak",
    studio_drop_desc: "YouTube Studio → Analitik → Gelişmiş Mod → Mevcut görünümü dışa aktar (.csv). TR, EN ve ES destekler.",
    studio_load_sample: "Örnek Veri Yükle", studio_clear: "Studio Verisini Temizle",
    st_impressions: "Gösterim", st_ctr: "Ort. CTR", st_watch_time: "İzlenme Süresi", st_avd: "AVD", st_apv: "APV",
    st_unique: "Benzersiz İzleyici", st_returning: "Geri Dönen", st_est_rev: "Tahmini Gelir", st_net_subs: "Net Abone", st_subs_1k: "1K İzlenme / Abone",
    diag_gems: "Gizli Cevherler — Kapağı Değiştir", diag_gems_sub: "Tutunma yüksek ama CTR düşük. Sadece kapak değiştirmek izlenmeyi açabilir.",
    diag_traps: "Clickbait Tuzağı — Girişi Düzelt", diag_traps_sub: "CTR yüksek ama erken çıkış var. İlk 30 saniyeyi sıkılaştır.",
    diag_winners: "Kazanan Formüller — Büyüt", diag_winners_sub: "Hem CTR hem tutunma yüksek. Bu formatları tekrarla.",
    ctr_feat_title: "Kapak Özelliğine Göre CTR (%) Etkisi",
    pp_title_ph: "Taslak video başlığını yaz...", pp_drop_title: "2 ile 4 arası aday kapağı buraya bırak",
    pp_drop_desc: "YouTube akışında (Masaüstü ve Mobil) önizle, AI ile puanlayıp kazananı seç.",
    pp_compare: "Karşılaştır ve Kazananı Seç", pp_comparing: "Adaylar puanlanıyor...", pp_clear: "Temizle",
    pp_desktop: "Masaüstü", pp_mobile: "Mobil", pp_dark: "Koyu YT", pp_light: "Açık YT",
    pp_winner: "Kazanan", pp_clarity: "Netlik", pp_contrast: "Kontrast", pp_curiosity: "Merak", pp_synergy: "Başlık Uyumu", pp_mobile_r: "Mobil Okunabilirlik",
    pp_need_2: "En az 2 aday kapak yükle ve taslak başlık gir.",
    toast_saved: "Ayarlar kaydedildi.", toast_started: "Analiz başlatıldı.", toast_regen: "Raporlar yenileniyor...", toast_done: "Raporlar hazır.",
    toast_cancel: "İşlem anında durduruldu.", toast_add_url: "En az bir YouTube kanal linki ekle.", toast_pick_model: "Bir vision model seç.",
    toast_studio_ok: "YouTube Studio CSV yüklendi.", toast_tour_offline: "Driver.js yüklenemedi.",
    status_loading: "Vision modeller yükleniyor...", status_ollama_on: "Ollama vision hazır", status_ollama_off: "Ollama kapalı", status_ready: "hazır", status_missing_key: "anahtarı eksik",
    tour_next: "İleri →", tour_prev: "← Geri", tour_done: "Başlayalım",
    tour_steps: [
      { title: "OpenYtAnalyzer'a Hoş Geldin", desc: "Tekil kanalları analiz et, birden fazla kanalı yan yana kıyasla, YouTube Studio CTR/Tutunma verilerini incele ve yayın öncesi kapak seç." },
      { title: "1. Kanal Ekle ve Rapor Seç", desc: "Bir veya birden fazla kanal ekle; tekil rapor, karşılaştırma raporu veya ikisini birden seçebilirsin." },
      { title: "2. Sadece Vision Sağlayıcılar", desc: "Ollama, OpenAI, Claude, Gemini, OpenRouter, Groq veya SambaNova'dan sadece görsel destekli modeller listelenir." },
      { title: "3. Düşünme Modu", desc: "Hızlı ve tutarlı JSON için Kapalı tutmanı öneririm." },
      { title: "4. Ayarlar (Genel & API)", desc: "Dili (EN / TR / ES) değiştir ve API anahtarlarını güvenle yerel config.json'a kaydet." },
      { title: "5. Çalışma Sekmeleri", desc: "Yönerge, İstatistikler, Studio Analizi, Yayın Öncesi Lab ve Galeri arasında rahatça geç." }
    ]
  },
  es: {
    settings: "Ajustes", settings_title: "Ajustes", tab_general: "General", tab_api: "API",
    open_report: "Abrir HTML", download_report: "Descargar Informe",
    url_placeholder: "Pega un enlace de canal de YouTube (ej: https://www.youtube.com/@canal) y pulsa Enter",
    add_channel: "Añadir Canal", provider: "Proveedor", model: "Modelo",
    custom_model_opt: "Escribir ID personalizado...", custom_model_ph: "Escribe el ID del modelo...",
    free_models: "Modelos Vision Gratuitos", paid_models: "Modelos Vision de Pago", other_models: "Otros",
    think_off: "Razonamiento: No", think_on: "Razonamiento: Sí", off: "Desactivado", on: "Activado",
    recent: "Últimos", top: "Mejores", bottom: "Bajos",
    mode_individual: "Informes por canal", mode_comparison: "Comparativa entre canales",
    refresh_report: "Regenerar", stop: "Detener", start_analysis: "Iniciar Análisis", running: "Analizando...",
    empty_title: "Aún no hay datos", empty_desc: "Añade uno o varios canales arriba, o usa Studio Analytics / Pre-Publicación.",
    tab_playbook: "Guía", tab_stats: "Estadísticas", tab_studio: "Studio Analytics", tab_prepublish: "Pre-Publicación", tab_gallery: "Galería",
    lang_label: "Idioma", lang_desc: "Actualiza interfaz, glosario, prompts e informes HTML.",
    default_think_label: "Modo de razonamiento", default_think_desc: "Desactivado para análisis rápido y JSON fiable.",
    tour_setting_title: "Recorrido inicial", tour_setting_desc: "Repite la guía paso a paso.", replay_tour: "Iniciar guía",
    api_hint: "Las claves se guardan localmente en config.json (chmod 600). Solo proveedores con visión.",
    key_saved_ph: "Guardada (escribe una nueva para reemplazar)", clear: "Borrar", cancel: "Cancelar", save: "Guardar", close: "Cerrar",
    scope_comparison: "Comparativa", kpi_median: "Mediana", kpi_analyzed: "Vídeos Analizados", kpi_top_avg: "Prom. Mejores", kpi_low_avg: "Prom. Bajos",
    summary: "Resumen Ejecutivo", do_rules: "Potenciar", dont_rules: "Evitar", templates: "Plantillas",
    shared_winners: "Patrones Compartidos", ch_diffs: "Diferencias por Canal", action_plan: "Plan de Acción",
    when: "Cuándo usar", visual: "Fórmula visual", title_pair: "Título", checklist: "Lista Pre-Publicación",
    no_playbook: "Ejecuta un análisis para generar la guía.", no_data: "Sin datos.",
    guide_title: "Glosario de Métricas: Alcance, Retención, Audiencia, Ingresos y Outliers",
    guide_toggle_hide: "Ocultar", guide_toggle_show: "Mostrar",
    guide_items: [
      { title: "Multiplicador Outlier", chip: "1.0x · 3x · 10x", desc: "Vistas ÷ mediana del canal. 1.0x es lo normal; 3x–10x señala un éxito destacado." },
      { title: "Alcance (Impresiones y CTR)", chip: "Descubrimiento", desc: "Impresiones cuenta miniaturas visibles ≥50% durante ≥1s. CTR (%) es clics ÷ impresiones." },
      { title: "Interacción (Horas, AVD, APV)", chip: "Retención", desc: "El tiempo de visualización es la señal principal. AVD es duración media; APV (%) es porcentaje visto." },
      { title: "Audiencia y Suscriptores", chip: "Fidelidad", desc: "Espectadores nuevos, ocasionales y recurrentes, además de suscriptores ganados/perdidos." },
      { title: "Ingresos (RPM y CPM)", chip: "Monetización", desc: "RPM es ganancia neta por 1.000 vistas; CPM es lo que pagan anunciantes por 1.000 impresiones." },
      { title: "Diferencia (Delta)", chip: "+0.85x / -0.40x", desc: "Diferencia de rendimiento con el elemento presente frente a ausente." }
    ],
    feat_impact_title: "Impacto por Característica", cmp_table_title: "Comparativa Lado a Lado", cmp_matrix_title: "Matriz de Impacto entre Canales",
    col_feature: "Característica", col_all: "General", col_top: "En Mejores", col_low: "En Bajos", col_with: "Con", col_without: "Sin", col_delta: "Diferencia",
    col_cat: "Categoría", col_count: "Cant.", col_perf: "Rendimiento", col_mult: "Prom.",
    sec_hook: "Ganchos", sec_layout: "Diseño", sec_words: "Palabras", sec_title_rel: "Título vs Miniatura", sec_dur: "Duración Óptima",
    filter_all: "Todas", filter_top: "Destacadas (1.3x+)", filter_low: "Bajas (<0.9x)", search_ph: "Buscar título o texto...", no_match: "Sin coincidencias.",
    views_suffix: "vistas", m_hook: "Gancho", m_layout: "Diseño", m_text: "Texto", m_title_rel: "Relación", m_face: "Rostro", m_brands: "Marcas", m_metric_theme: "Dato / Tema", m_colors: "Colores",
    no_text: "Sin texto", none_val: "Ninguno", metric_yes: "Con dato", metric_no: "Sin dato", dark_yes: "Oscuro", dark_no: "Claro", words_unit: "palabras", no_words: "Sin texto",
    studio_drop_title: "Arrastra tu CSV de YouTube Studio aquí",
    studio_drop_desc: "YouTube Studio → Estadísticas → Modo avanzado → Exportar (.csv). Compatible con EN, TR y ES.",
    studio_load_sample: "Cargar Ejemplo", studio_clear: "Borrar Datos",
    st_impressions: "Impresiones", st_ctr: "CTR Prom.", st_watch_time: "Horas Vistas", st_avd: "AVD", st_apv: "APV",
    st_unique: "Únicos", st_returning: "Recurrentes", st_est_rev: "Ingresos Estimados", st_net_subs: "Suscriptores Netos", st_subs_1k: "Subs / 1K Vistas",
    diag_gems: "Joyas Ocultas — Cambia Miniatura", diag_gems_sub: "Alta retención y CTR bajo. Cambia la miniatura.",
    diag_traps: "Trampa Clickbait — Mejora Intro", diag_traps_sub: "CTR alto pero caída temprana. Ajusta los primeros 30s.",
    diag_winners: "Ganadores — Duplica Esto", diag_winners_sub: "CTR y retención altos. Replica estos formatos.",
    ctr_feat_title: "Impacto en CTR (%) por Rasgo",
    pp_title_ph: "Escribe el título borrador...", pp_drop_title: "Arrastra 2 a 4 miniaturas candidatas aquí",
    pp_drop_desc: "Previsualiza en YouTube (Escritorio y Móvil) y deja que la IA elija la ganadora.",
    pp_compare: "Comparar y Elegir", pp_comparing: "Evaluando...", pp_clear: "Limpiar",
    pp_desktop: "Escritorio", pp_mobile: "Móvil", pp_dark: "YT Oscuro", pp_light: "YT Claro",
    pp_winner: "Ganadora", pp_clarity: "Claridad", pp_contrast: "Contraste", pp_curiosity: "Curiosidad", pp_synergy: "Sinergia", pp_mobile_r: "Legibilidad Móvil",
    pp_need_2: "Sube al menos 2 miniaturas y escribe un título.",
    toast_saved: "Ajustes guardados.", toast_started: "Análisis iniciado.", toast_regen: "Regenerando...", toast_done: "Informes listos.",
    toast_cancel: "Detenido al instante.", toast_add_url: "Añade al menos un enlace de canal.", toast_pick_model: "Selecciona un modelo vision.",
    toast_studio_ok: "CSV de YouTube Studio importado.", toast_tour_offline: "No se pudo cargar Driver.js.",
    status_loading: "Cargando modelos vision...", status_ollama_on: "Ollama vision listo", status_ollama_off: "Ollama inactivo", status_ready: "listo", status_missing_key: "falta clave",
    tour_next: "Siguiente →", tour_prev: "← Atrás", tour_done: "Empezar",
    tour_steps: [
      { title: "Bienvenido a OpenYtAnalyzer", desc: "Analiza canales individuales, compara competidores lado a lado, importa datos de YouTube Studio y prueba miniaturas antes de publicar." },
      { title: "1. Añade canales", desc: "Pega uno o varios canales y elige informes individuales, comparativa o ambos." },
      { title: "2. Proveedores Vision", desc: "Usa Ollama, OpenAI, Claude, Gemini, OpenRouter, Groq o SambaNova." },
      { title: "3. Modo de razonamiento", desc: "Déjalo desactivado para JSON rápido y fiable." },
      { title: "4. Ajustes", desc: "Cambia idioma (EN / TR / ES) y guarda tus claves API." },
      { title: "5. Vistas", desc: "Navega entre Guía, Estadísticas, Studio Analytics, Pre-Publicación y Galería." }
    ]
  }
};

const CLOUD_PROVIDERS = [
  { id: "openai", name: "OpenAI", ph: "sk-..." },
  { id: "anthropic", name: "Anthropic Claude", ph: "sk-ant-..." },
  { id: "gemini", name: "Gemini API", ph: "AIza..." },
  { id: "openrouter", name: "OpenRouter", ph: "sk-or-v1-..." },
  { id: "groq", name: "Groq", ph: "gsk_..." },
  { id: "sambanova", name: "SambaNova Cloud", ph: "SambaNova API key..." }
];

const state = {
  lang: "en",
  channels: [],
  activeTab: "playbook",
  activeScope: null, // "__comparison__" or channel slug
  settingsTab: "general",
  data: null,
  studio: null,
  config: null,
  disableThinking: true,
  guideOpen: true,
  galleryFilter: "all",
  searchQuery: "",
  pollTimer: null,
  wasRunning: false,
  prepublish: { title: "", candidates: [], device: "desktop", theme: "dark", loading: false, result: null }
};

const $ = (id) => document.getElementById(id);
const t = (key) => (I18N[state.lang] && I18N[state.lang][key]) || I18N.en[key] || key;
const esc = (s) => String(s ?? "").replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
const fmtViews = (n) => { n = Number(n || 0); return n >= 1e6 ? (n / 1e6).toFixed(1) + "M" : (n >= 1e3 ? (n / 1e3).toFixed(1) + "K" : String(n)); };
const fmtDuration = (sec) => (!sec || sec <= 0) ? "—" : `${Math.floor(sec / 60)}:${String(Math.round(sec % 60)).padStart(2, "0")}`;

function showToast(text) {
  const el = document.createElement("div");
  el.className = "toast";
  el.textContent = text;
  $("toastStack").appendChild(el);
  let timer = setTimeout(dismiss, 3400);
  el.addEventListener("mouseenter", () => clearTimeout(timer));
  el.addEventListener("mouseleave", () => { timer = setTimeout(dismiss, 1600); });
  function dismiss() { el.classList.add("leaving"); setTimeout(() => el.remove(), 220); }
}

function updateNavIndicator() {
  const active = $("navLinks").querySelector(`.nav-link[data-tab="${state.activeTab}"]`);
  const ind = $("navIndicator");
  if (!active || !ind) return;
  ind.style.width = `${active.offsetWidth}px`;
  ind.style.transform = `translateX(${active.offsetLeft}px)`;
}

function setTab(tabName) {
  state.activeTab = tabName;
  $("navLinks").querySelectorAll(".nav-link").forEach(b => b.classList.toggle("active", b.dataset.tab === tabName));
  document.querySelectorAll(".tab-panel").forEach(p => p.classList.remove("active"));
  $("panel-" + tabName).classList.add("active");
  updateNavIndicator();
}

function applyLocalization() {
  document.documentElement.lang = state.lang;
  document.querySelectorAll("[data-i18n]").forEach(el => {
    const k = el.dataset.i18n;
    if (I18N[state.lang][k]) el.textContent = t(k);
  });
  $("urlInput").placeholder = t("url_placeholder");
  $("customModelInput").placeholder = t("custom_model_ph");
  $("startBtnLabel").textContent = state.wasRunning ? t("running") : t("start_analysis");
  renderThinkToggle();
  renderAll();
  requestAnimationFrame(() => { updateNavIndicator(); updateSettingsTabClip(); });
}

function startOnboardingTour() {
  if (!window.driver || !window.driver.js || !window.driver.js.driver) {
    showToast(t("toast_tour_offline"));
    return;
  }
  const steps = t("tour_steps");
  window.driver.js.driver({
    showProgress: true,
    animate: true,
    popoverClass: "oya-tour",
    nextBtnText: t("tour_next"),
    prevBtnText: t("tour_prev"),
    doneBtnText: t("tour_done"),
    onDestroyed: () => localStorage.setItem("openytanalyzer_tour_done", "1"),
    steps: [
      { popover: { title: steps[0].title, description: steps[0].desc } },
      { element: "#tourUrlRow", popover: { title: steps[1].title, description: steps[1].desc, side: "bottom" } },
      { element: "#tourProviderField", popover: { title: steps[2].title, description: steps[2].desc, side: "bottom" } },
      { element: "#thinkToggle", popover: { title: steps[3].title, description: steps[3].desc, side: "bottom" } },
      { element: "#settingsBtn", popover: { title: steps[4].title, description: steps[4].desc, side: "bottom" } },
      { element: "#mainNav", popover: { title: steps[5].title, description: steps[5].desc, side: "bottom" } }
    ]
  }).drive();
}

function renderThinkToggle() {
  $("thinkToggle").classList.toggle("off", state.disableThinking);
  $("thinkLabel").textContent = state.disableThinking ? t("think_off") : t("think_on");
}

async function loadConfig() {
  const res = await fetch("/api/config");
  const cfg = await res.json();
  state.config = cfg;
  state.lang = cfg.language || "en";
  state.disableThinking = cfg.disable_thinking !== false;
  $("providerSelect").value = cfg.provider || "ollama";
  $("ollamaUrlInput").value = cfg.ollama_url || "http://localhost:11434";
  $("langSelect").value = state.lang;
  $("settingsThinkSelect").value = state.disableThinking ? "off" : "on";
  applyLocalization();
  updateKeyCountBadge();
  await loadModelsForProvider(cfg.provider || "ollama", cfg.model);
}

function updateKeyCountBadge() {
  const ks = (state.config && state.config.key_status) || {};
  $("keyCountBadge").textContent = `${CLOUD_PROVIDERS.filter(p => ks[p.id]).length}/${CLOUD_PROVIDERS.length}`;
}

function setSettingsTab(tabName) {
  state.settingsTab = tabName;
  document.querySelectorAll(".settings-pane").forEach(p => p.classList.remove("active"));
  $("spane-" + tabName).classList.add("active");
  updateSettingsTabClip();
}

function updateSettingsTabClip() {
  const shell = $("settingsTabsBase");
  const overlay = $("settingsTabsOverlay");
  const activeBtn = shell.querySelector(`[data-stab="${state.settingsTab}"]`);
  if (!activeBtn || !shell.offsetWidth) return;
  const totalW = shell.offsetWidth;
  const left = (activeBtn.offsetLeft / totalW) * 100;
  const right = 100 - ((activeBtn.offsetLeft + activeBtn.offsetWidth) / totalW) * 100;
  overlay.style.clipPath = `inset(0 ${right.toFixed(2)}% 0 ${left.toFixed(2)}% round 6px)`;
}

function openSettingsModal(initialTab = "general") {
  const ks = (state.config && state.config.key_status) || {};
  $("langSelect").value = state.lang;
  $("settingsThinkSelect").value = state.disableThinking ? "off" : "on";
  $("apiRows").innerHTML = CLOUD_PROVIDERS.map(p => `
    <div class="api-row">
      <div class="api-name"><span class="dot ${ks[p.id] ? "online" : ""}"></span>${esc(p.name)}</div>
      <input class="input" type="password" data-key-input="${p.id}" placeholder="${ks[p.id] ? esc(t("key_saved_ph")) : p.ph}" autocomplete="off">
      <button class="btn btn-ghost" type="button" data-clear-key="${p.id}" style="height:30px;padding:0 8px;font-size:12px;${ks[p.id] ? "" : "visibility:hidden;"}">${esc(t("clear"))}</button>
    </div>
  `).join("");
  $("apiRows").querySelectorAll("[data-clear-key]").forEach(btn => {
    btn.addEventListener("click", async () => {
      await fetch("/api/config", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ clear_keys: [btn.dataset.clearKey] }) });
      await loadConfig();
      openSettingsModal("api");
    });
  });
  $("settingsModal").classList.remove("hidden");
  setSettingsTab(initialTab);
  requestAnimationFrame(updateSettingsTabClip);
}

function closeSettingsModal() { $("settingsModal").classList.add("hidden"); }

async function saveSettings() {
  const api_keys = {};
  $("apiRows").querySelectorAll("[data-key-input]").forEach(inp => { if (inp.value.trim()) api_keys[inp.dataset.keyInput] = inp.value.trim(); });
  const res = await fetch("/api/config", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      language: $("langSelect").value,
      disable_thinking: $("settingsThinkSelect").value === "off",
      api_keys,
      ollama_url: $("ollamaUrlInput").value.trim() || "http://localhost:11434"
    })
  });
  if (res.ok) { closeSettingsModal(); await loadConfig(); await loadResults(); showToast(t("toast_saved")); }
}

async function loadModelsForProvider(provider, preferredModel = "") {
  const dot = $("statusDot"), txt = $("statusText");
  dot.className = "dot";
  txt.textContent = t("status_loading");
  try {
    const res = await fetch(`/api/models?provider=${encodeURIComponent(provider)}`);
    const info = await res.json();
    const free = info.free || [], paid = info.paid || [];
    const sel = $("modelSelect");
    let html = "";
    if (free.length) html += `<optgroup label="${esc(t("free_models"))} (${free.length})">` + free.map(m => `<option value="${esc(m.id)}">${esc(m.label)}</option>`).join("") + `</optgroup>`;
    if (paid.length) html += `<optgroup label="${esc(t("paid_models"))} (${paid.length})">` + paid.map(m => `<option value="${esc(m.id)}">${esc(m.label)}</option>`).join("") + `</optgroup>`;
    html += `<optgroup label="${esc(t("other_models"))}"><option value="__custom__">${esc(t("custom_model_opt"))}</option></optgroup>`;
    sel.innerHTML = html;

    const allIds = [...free.map(m => m.id), ...paid.map(m => m.id)];
    if (preferredModel && allIds.includes(preferredModel)) sel.value = preferredModel;
    else if (allIds.length) sel.value = allIds[0];
    else sel.value = "__custom__";
    toggleCustomModelInput();

    if (provider === "ollama") {
      dot.className = info.online ? "dot online" : "dot offline";
      txt.textContent = info.online ? `${t("status_ollama_on")} (${free.length})` : t("status_ollama_off");
    } else {
      const hasKey = state.config && state.config.key_status && state.config.key_status[provider];
      dot.className = hasKey ? "dot online" : "dot offline";
      txt.textContent = hasKey ? `${provider} ${t("status_ready")} (${free.length}/${paid.length})` : `${provider} ${t("status_missing_key")}`;
    }
  } catch { dot.className = "dot offline"; txt.textContent = "Error"; }
}

function toggleCustomModelInput() {
  const isCustom = $("modelSelect").value === "__custom__";
  $("customModelInput").classList.toggle("visible", isCustom);
  if (isCustom) $("customModelInput").focus();
}

const getSelectedModel = () => $("modelSelect").value === "__custom__" ? $("customModelInput").value.trim() : $("modelSelect").value;

function addChannelFromInput() {
  const raw = $("urlInput").value.trim();
  if (!raw) return;
  let added = 0;
  for (const p of raw.split(/[\s,\n]+/).map(s => s.trim()).filter(Boolean)) {
    if (!state.channels.includes(p)) { state.channels.push(p); added++; }
  }
  $("urlInput").value = "";
  if (added) renderPills();
}

function renderPills() {
  const host = $("channelPills");
  host.innerHTML = "";
  state.channels.forEach((url, idx) => {
    const pill = document.createElement("span");
    pill.className = "pill";
    pill.innerHTML = `<span>${esc(url.replace(/^https?:\/\/(www\.)?youtube\.com\//, ""))}</span><button type="button">&times;</button>`;
    pill.querySelector("button").addEventListener("click", () => { state.channels.splice(idx, 1); renderPills(); });
    host.appendChild(pill);
  });
}

function morphStartLabel(text) {
  const el = $("startBtnLabel");
  if (el.textContent === text) return;
  el.classList.add("morphing");
  setTimeout(() => { el.textContent = text; el.classList.remove("morphing"); }, 110);
}

async function startJob(reportOnly = false) {
  addChannelFromInput();
  const model = getSelectedModel();
  if (!model) { showToast(t("toast_pick_model")); return; }
  if (!reportOnly && state.channels.length === 0) { showToast(t("toast_add_url")); $("urlInput").focus(); return; }

  const res = await fetch("/api/start", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      urls: state.channels,
      language: state.lang,
      provider: $("providerSelect").value,
      model,
      disable_thinking: state.disableThinking,
      recent: Number($("recentInput").value || 100),
      top: Number($("topInput").value || 15),
      bottom: Number($("bottomInput").value || 15),
      generate_individual: $("chkIndividual").checked,
      generate_comparison: $("chkComparison").checked,
      report_only: reportOnly
    })
  });
  const data = await res.json();
  if (!res.ok) { showToast(data.error || "Error"); return; }
  showToast(reportOnly ? t("toast_regen") : t("toast_started"));
  pollStatus();
}

async function cancelJob() {
  await fetch("/api/cancel", { method: "POST" });
  showToast(t("toast_cancel"));
  setTimeout(pollStatus, 200);
}

async function pollStatus() {
  try {
    const res = await fetch("/api/status");
    const st = await res.json();
    renderProgress(st);
    if (st.running) {
      state.wasRunning = true;
      clearTimeout(state.pollTimer);
      state.pollTimer = setTimeout(pollStatus, 800);
    } else if (state.wasRunning) {
      state.wasRunning = false;
      if (st.phase === "done") { showToast(t("toast_done")); await loadResults(); }
      else if (st.phase === "error") showToast(st.error || "Error");
    }
  } catch { clearTimeout(state.pollTimer); state.pollTimer = setTimeout(pollStatus, 2000); }
}

function renderProgress(st) {
  const card = $("progressCard");
  $("cancelBtn").style.display = st.running ? "inline-flex" : "none";
  $("startBtn").disabled = st.running;
  $("regenBtn").disabled = st.running;
  morphStartLabel(st.running ? t("running") : t("start_analysis"));

  if (!st.running && st.phase === "idle") { card.classList.add("hidden"); return; }
  card.classList.remove("hidden");
  $("progressSpinner").style.display = st.running ? "inline-block" : "none";
  $("progressMsg").textContent = st.message;

  const banner = $("errorBanner");
  if (st.error) { banner.textContent = st.error; banner.classList.remove("hidden"); }
  else { banner.classList.add("hidden"); }

  const pct = st.total > 0 ? Math.min(100, Math.round((st.progress / st.total) * 100)) : (st.phase === "done" ? 100 : 8);
  $("progressFill").style.width = pct + "%";
  $("progressCount").textContent = st.total > 0 ? `${st.progress} / ${st.total} (${pct}%)` : "";

  const prev = $("livePreview");
  if (st.running && st.current_item) {
    prev.style.display = "flex";
    $("liveThumb").src = st.current_item.thumb;
    $("liveTitle").textContent = st.current_item.title;
    $("liveSub").textContent = `${st.current_item.channel_name} · ${st.current_item.outlier_score.toFixed(2)}x`;
  } else { prev.style.display = "none"; }

  const logBox = $("logBox");
  logBox.innerHTML = (st.logs || []).map(l => `<div>${esc(l)}</div>`).join("");
  logBox.scrollTop = logBox.scrollHeight;
}

async function loadResults() {
  const res = await fetch(`/api/results?lang=${encodeURIComponent(state.lang)}`);
  const data = await res.json();
  state.studio = data.studio || { has_studio: false };
  state.data = data.has_data ? data : null;
  if (state.data) {
    const slugs = Object.keys(state.data.channels || {});
    if (state.data.comparison && (!state.activeScope || (state.activeScope !== "__comparison__" && !state.data.channels[state.activeScope]))) {
      state.activeScope = "__comparison__";
    } else if (!state.activeScope || !state.data.channels[state.activeScope]) {
      state.activeScope = slugs[0] || null;
    }
  } else {
    state.activeScope = null;
  }
  renderAll();
}

function renderScopeBar() {
  const bar = $("scopeBar");
  if (!state.data) { bar.classList.add("hidden"); return; }
  bar.classList.remove("hidden");

  const pills = [];
  if (state.data.comparison) {
    pills.push(`<button class="filter-chip ${state.activeScope === "__comparison__" ? "active" : ""}" data-scope="__comparison__">${esc(t("scope_comparison"))}</button>`);
  }
  for (const [slug, ch] of Object.entries(state.data.channels || {})) {
    pills.push(`<button class="filter-chip ${state.activeScope === slug ? "active" : ""}" data-scope="${esc(slug)}">${esc(ch.channel_name)}</button>`);
  }
  $("scopePills").innerHTML = pills.join("");
  $("scopePills").querySelectorAll("[data-scope]").forEach(btn => {
    btn.addEventListener("click", () => { state.activeScope = btn.dataset.scope; renderAll(); });
  });

  let repFile = null;
  if (state.activeScope === "__comparison__" && state.data.comparison) repFile = state.data.comparison.report_file;
  else if (state.activeScope && state.data.channels[state.activeScope]) repFile = state.data.channels[state.activeScope].report_file;

  $("scopeActions").innerHTML = repFile ? `
    <a class="btn" href="/reports/${encodeURIComponent(repFile)}" target="_blank">${esc(t("open_report"))}</a>
    <a class="btn btn-primary" href="/api/download-report?file=${encodeURIComponent(repFile)}">${esc(t("download_report"))}</a>
  ` : "";
}

function renderAll() {
  renderScopeBar();
  if (!state.data) {
    $("kpiStrip").style.display = "none";
    const empty = `<div class="empty-state"><h2>${esc(t("empty_title"))}</h2><p>${esc(t("empty_desc"))}</p></div>`;
    $("panel-playbook").innerHTML = empty;
    renderStats(null);
    $("panel-gallery").innerHTML = empty;
  } else if (state.activeScope === "__comparison__" && state.data.comparison) {
    renderComparisonScope(state.data.comparison, state.data.channels, state.data.labels || {});
  } else {
    const ch = state.data.channels[state.activeScope] || Object.values(state.data.channels)[0];
    renderSingleChannelScope(ch, state.data.labels || {});
  }
  renderStudioTab();
  renderPrePublishTab();
  requestAnimationFrame(updateNavIndicator);
}

function renderSingleChannelScope(ch, labels) {
  const s = ch.stats, pb = ch.playbook || {};
  $("kpiStrip").style.display = "grid";
  $("kpiStrip").innerHTML = `
    <div class="kpi"><div class="k">${esc(t("kpi_median"))}</div><div class="v">${fmtViews(ch.median_views)}</div></div>
    <div class="kpi"><div class="k">${esc(t("kpi_analyzed"))}</div><div class="v">${s.total}</div></div>
    <div class="kpi"><div class="k">${esc(t("kpi_top_avg"))}</div><div class="v pos">${s.top_avg_outlier.toFixed(2)}x</div></div>
    <div class="kpi"><div class="k">${esc(t("kpi_low_avg"))}</div><div class="v neg">${s.low_avg_outlier.toFixed(2)}x</div></div>
  `;
  renderPlaybookPanel(pb);
  renderStats(s);
  renderGallery(s.merged || [], labels);
}

function renderComparisonScope(cmp, channels, labels) {
  const pb = cmp.playbook || {};
  const allMerged = Object.values(channels).flatMap(c => c.stats.merged || []);
  $("kpiStrip").style.display = "grid";
  $("kpiStrip").innerHTML = cmp.stats.channels.map(c => `
    <div class="kpi"><div class="k">${esc(c.channel_name)}</div><div class="v">${fmtViews(c.median_views)}</div><div class="sub">Peak ${c.top_outlier.toFixed(2)}x · ${esc(c.dominant_hook)}</div></div>
  `).join("");

  $("panel-playbook").innerHTML = `
    <div class="panel"><h3>${esc(t("summary"))}</h3><p style="margin:0;color:var(--text-secondary);">${esc(pb.executive_summary || t("no_playbook"))}</p></div>
    <div class="grid-3">
      <div class="panel"><h3 class="pos">${esc(t("shared_winners"))}</h3><ul class="rule-list">${(pb.shared_winners || []).map(x => `<li>${esc(x)}</li>`).join("") || `<li>${esc(t("no_data"))}</li>`}</ul></div>
      <div class="panel"><h3>${esc(t("ch_diffs"))}</h3><ul class="rule-list">${(pb.channel_differences || []).map(x => `<li>${esc(x)}</li>`).join("") || `<li>${esc(t("no_data"))}</li>`}</ul></div>
      <div class="panel"><h3 class="pos">${esc(t("action_plan"))}</h3><ul class="rule-list">${(pb.action_plan || []).map(x => `<li>${esc(x)}</li>`).join("") || `<li>${esc(t("no_data"))}</li>`}</ul></div>
    </div>
  `;

  const chNames = cmp.stats.channels.map(c => c.channel_name);
  const cmpRows = cmp.stats.channels.map(c => `<tr>
    <td><strong>${esc(c.channel_name)}</strong></td>
    <td class="num">${fmtViews(c.median_views)}</td><td class="num">${c.analyzed}</td>
    <td class="num pos"><strong>${c.top_outlier.toFixed(2)}x</strong></td><td class="num">${c.avg_words}</td>
    <td class="num">${c.face_pct}%</td><td class="num">${c.dark_pct}%</td>
    <td>${esc(c.dominant_hook)}</td><td>${esc(c.best_feature)}</td>
  </tr>`).join("");

  const matRows = cmp.stats.feature_matrix.map(r => `<tr>
    <td>${esc(r.label)} ${r.consistent_winner ? '<span class="pos">★</span>' : ''}</td>
    ${chNames.map(n => {
      const d = r.deltas[n] || 0;
      const cls = d > 0.05 ? "pos" : (d < -0.05 ? "neg" : "");
      return `<td class="num ${cls}"><strong>${d > 0 ? "+" : ""}${d.toFixed(2)}x</strong></td>`;
    }).join("")}
  </tr>`).join("");

  $("panel-stats").innerHTML = `
    ${renderGlossaryCard()}
    <div class="panel table-wrap">
      <h3>${esc(t("cmp_table_title"))}</h3>
      <table><thead><tr><th>Channel</th><th class="num">Median</th><th class="num">Videos</th><th class="num">Peak</th><th class="num">Avg Words</th><th class="num">Face</th><th class="num">Dark</th><th>Top Hook</th><th>Best Feature</th></tr></thead><tbody>${cmpRows}</tbody></table>
    </div>
    <div class="panel table-wrap">
      <h3>${esc(t("cmp_matrix_title"))}</h3>
      <table><thead><tr><th>${esc(t("col_feature"))}</th>${chNames.map(n => `<th class="num">${esc(n)}</th>`).join("")}</tr></thead><tbody>${matRows}</tbody></table>
    </div>
  `;
  $("guideToggleHead").addEventListener("click", toggleGuide);
  renderGallery(allMerged, labels);
}

function renderPlaybookPanel(pb) {
  const savedChecks = JSON.parse(localStorage.getItem("openytanalyzer_checks") || "{}");
  const dos = (pb.do_rules || []).map(r => `<li>${esc(r)}</li>`).join("") || `<li>${esc(t("no_data"))}</li>`;
  const donts = (pb.dont_rules || []).map(r => `<li>${esc(r)}</li>`).join("") || `<li>${esc(t("no_data"))}</li>`;
  const tpls = (pb.templates || []).map(tp => `
    <div class="tpl-card"><h4>${esc(tp.name)}</h4><p><strong>${esc(t("when"))}:</strong> ${esc(tp.when_to_use)}</p><p><strong>${esc(t("visual"))}:</strong> ${esc(tp.visual_formula)}</p><p><strong>${esc(t("title_pair"))}:</strong> ${esc(tp.title_pairing)}</p></div>
  `).join("");
  const checks = (pb.pre_publish_checklist || []).map((c, i) => `<li><label><input type="checkbox" data-chk="${i}" ${savedChecks[i] ? "checked" : ""}><span>${esc(c)}</span></label></li>`).join("");

  $("panel-playbook").innerHTML = `
    <div class="panel"><h3>${esc(t("summary"))}</h3><p style="margin:0;color:var(--text-secondary);">${esc(pb.executive_summary || t("no_playbook"))}</p></div>
    <div class="grid-2">
      <div class="panel"><h3 class="pos">${esc(t("do_rules"))}</h3><ul class="rule-list">${dos}</ul></div>
      <div class="panel"><h3 class="neg">${esc(t("dont_rules"))}</h3><ul class="rule-list">${donts}</ul></div>
    </div>
    ${tpls ? `<div class="panel"><h3>${esc(t("templates"))}</h3><div class="grid-3">${tpls}</div></div>` : ""}
    ${checks ? `<div class="panel"><h3>${esc(t("checklist"))}</h3><ul class="checklist" id="checklistEl">${checks}</ul></div>` : ""}
  `;
  const cl = $("checklistEl");
  if (cl) cl.addEventListener("change", (e) => {
    if (e.target.matches("input[data-chk]")) { savedChecks[e.target.dataset.chk] = e.target.checked; localStorage.setItem("openytanalyzer_checks", JSON.stringify(savedChecks)); }
  });
}

function renderGlossaryCard() {
  const items = (t("guide_items") || []).map(g => `<div class="guide-item"><div class="g-title">${esc(g.title)} <span class="g-chip">${esc(g.chip)}</span></div><p>${esc(g.desc)}</p></div>`).join("");
  return `<div class="guide-card"><div class="guide-head" id="guideToggleHead"><h3>${esc(t("guide_title"))}</h3><span class="guide-badge" id="guideToggleText">${esc(state.guideOpen ? t("guide_toggle_hide") : t("guide_toggle_show"))}</span></div><div class="guide-grid ${state.guideOpen ? "" : "collapsed"}" id="guideGrid">${items}</div></div>`;
}

function toggleGuide() {
  state.guideOpen = !state.guideOpen;
  $("guideGrid").classList.toggle("collapsed", !state.guideOpen);
  $("guideToggleText").textContent = state.guideOpen ? t("guide_toggle_hide") : t("guide_toggle_show");
}

function renderBarTable(rows) {
  if (!rows || !rows.length) return `<p style="color:var(--text-muted);margin:0;">${esc(t("no_data"))}</p>`;
  const maxVal = Math.max(...rows.map(r => r.avg_outlier || 0), 1);
  return `<table><thead><tr><th>${esc(t("col_cat"))}</th><th class="num">${esc(t("col_count"))}</th><th>${esc(t("col_perf"))}</th><th class="num">${esc(t("col_mult"))}</th></tr></thead><tbody>${rows.map(r => {
    const pct = Math.min(100, Math.round((r.avg_outlier / maxVal) * 100));
    const cls = r.avg_outlier >= 1.3 ? "bar-good" : (r.avg_outlier >= 0.9 ? "bar-mid" : "bar-low");
    return `<tr><td>${esc(r.label)}</td><td class="num">${r.count} <span style="color:var(--text-muted)">(${r.pct}%)</span></td><td><div class="bar-track"><div class="bar-fill ${cls}" style="width:${pct}%"></div></div></td><td class="num"><strong>${r.avg_outlier.toFixed(2)}x</strong></td></tr>`;
  }).join("")}</tbody></table>`;
}

function renderStats(s) {
  if (!s) {
    $("panel-stats").innerHTML = renderGlossaryCard() + `<div class="empty-state"><h2>${esc(t("empty_title"))}</h2><p>${esc(t("empty_desc"))}</p></div>`;
    $("guideToggleHead").addEventListener("click", toggleGuide);
    return;
  }
  const featRows = (s.feature_impact || []).map(f => {
    const cls = f.delta > 0.05 ? "pos" : (f.delta < -0.05 ? "neg" : "");
    return `<tr><td>${esc(f.label)}</td><td class="num">${f.pct_all}%</td><td class="num">${f.pct_top}%</td><td class="num">${f.pct_low}%</td><td class="num">${f.avg_with.toFixed(2)}x</td><td class="num">${f.avg_without.toFixed(2)}x</td><td class="num ${cls}"><strong>${f.delta > 0 ? "+" : ""}${f.delta.toFixed(2)}x</strong></td></tr>`;
  }).join("");

  $("panel-stats").innerHTML = `
    ${renderGlossaryCard()}
    <div class="panel table-wrap">
      <h3>${esc(t("feat_impact_title"))}</h3>
      <table><thead><tr><th>${esc(t("col_feature"))}</th><th class="num">${esc(t("col_all"))}</th><th class="num">${esc(t("col_top"))}</th><th class="num">${esc(t("col_low"))}</th><th class="num">${esc(t("col_with"))}</th><th class="num">${esc(t("col_without"))}</th><th class="num">${esc(t("col_delta"))}</th></tr></thead><tbody>${featRows}</tbody></table>
    </div>
    <div class="grid-2">
      <div class="panel"><h3>${esc(t("sec_hook"))}</h3>${renderBarTable(s.hook_stats)}</div>
      <div class="panel"><h3>${esc(t("sec_layout"))}</h3>${renderBarTable(s.layout_stats)}</div>
      <div class="panel"><h3>${esc(t("sec_words"))}</h3>${renderBarTable(s.word_stats)}</div>
      <div class="panel"><h3>${esc(t("sec_title_rel"))}</h3>${renderBarTable(s.title_rel_stats)}</div>
      ${(s.duration_stats && s.duration_stats.length) ? `<div class="panel"><h3>${esc(t("sec_dur"))}</h3>${renderBarTable(s.duration_stats)}</div>` : ""}
    </div>
  `;
  $("guideToggleHead").addEventListener("click", toggleGuide);
}

function renderStudioTab() {
  const st = state.studio;
  const uploadBox = `
    <div class="panel">
      <div class="dropzone" id="studioDrop">
        <div style="font-weight:600;font-size:14px;">${esc(t("studio_drop_title"))}</div>
        <p>${esc(t("studio_drop_desc"))}</p>
        <input type="file" id="studioFileIn" accept=".csv,text/csv" style="display:none;">
      </div>
      <div style="display:flex;gap:8px;margin-top:12px;justify-content:flex-end;">
        <button class="btn" id="loadSampleStudioBtn" type="button">${esc(t("studio_load_sample"))}</button>
        ${st && st.has_studio ? `<button class="btn btn-ghost" id="clearStudioBtn" type="button">${esc(t("studio_clear"))}</button>` : ""}
      </div>
    </div>
  `;
  if (!st || !st.has_studio) { $("panel-studio").innerHTML = uploadBox; bindStudioUpload(); return; }

  const r = st.reach, e = st.engagement, a = st.audience, rev = st.revenue, sub = st.subscribers, d = st.diagnosis;
  const diagCard = (title, desc, items, cls) => `
    <div class="panel"><h3 class="${cls}">${esc(title)} (${items.length})</h3><p style="margin:-6px 0 12px;font-size:12.5px;color:var(--text-muted);">${esc(desc)}</p>
    <div class="diag-list">${items.length ? items.map(it => `<div class="diag-row"><div class="diag-title">${esc(it.title)}</div><div class="diag-metrics">CTR <strong>${it.ctr}%</strong> · APV <strong>${it.apv}%</strong></div></div>`).join("") : `<p style="color:var(--text-muted);margin:0;font-size:12.5px;">${esc(t("no_data"))}</p>`}</div></div>
  `;

  $("panel-studio").innerHTML = `
    ${uploadBox}
    <div class="kpi-strip">
      <div class="kpi"><div class="k">${esc(t("st_impressions"))}</div><div class="v">${fmtViews(r.impressions)}</div><div class="sub">${esc(t("st_ctr"))}: ${r.avg_ctr ?? "—"}%</div></div>
      <div class="kpi"><div class="k">${esc(t("st_watch_time"))}</div><div class="v">${fmtViews(Math.round(e.watch_time_hours))}h</div><div class="sub">${esc(t("st_avd"))}: ${fmtDuration(e.avg_view_duration_sec)} · ${esc(t("st_apv"))}: ${e.avg_pct_viewed ?? "—"}%</div></div>
      <div class="kpi"><div class="k">${esc(t("st_unique"))}</div><div class="v">${fmtViews(r.unique_viewers)}</div><div class="sub">${esc(t("st_returning"))}: ${a.returning_pct !== null ? a.returning_pct + "%" : "—"}</div></div>
      <div class="kpi"><div class="k">${esc(t("st_est_rev"))}</div><div class="v pos">$${Number(rev.estimated_revenue || 0).toFixed(2)}</div><div class="sub">RPM: $${rev.avg_rpm ?? "—"} · CPM: $${rev.avg_cpm ?? "—"}</div></div>
      <div class="kpi"><div class="k">${esc(t("st_net_subs"))}</div><div class="v">${sub.net_subscribers >= 0 ? "+" : ""}${fmtViews(sub.net_subscribers)}</div><div class="sub">${esc(t("st_subs_1k"))}: ${sub.subs_per_1k_views}</div></div>
    </div>
    <div class="grid-3">
      ${diagCard(t("diag_gems"), t("diag_gems_sub"), d.hidden_gems || [], "warn")}
      ${diagCard(t("diag_traps"), t("diag_traps_sub"), d.clickbait_traps || [], "neg")}
      ${diagCard(t("diag_winners"), t("diag_winners_sub"), d.double_down || [], "pos")}
    </div>
  `;
  bindStudioUpload();
}

function bindStudioUpload() {
  const drop = $("studioDrop"), fileIn = $("studioFileIn");
  if (!drop || !fileIn) return;
  drop.addEventListener("click", () => fileIn.click());
  drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("dragover"); });
  drop.addEventListener("dragleave", () => drop.classList.remove("dragover"));
  drop.addEventListener("drop", (e) => { e.preventDefault(); drop.classList.remove("dragover"); if (e.dataTransfer.files[0]) uploadStudioCsv(e.dataTransfer.files[0]); });
  fileIn.addEventListener("change", () => { if (fileIn.files[0]) uploadStudioCsv(fileIn.files[0]); });
  const sampleBtn = $("loadSampleStudioBtn");
  if (sampleBtn) sampleBtn.addEventListener("click", async () => { const r = await fetch("/api/studio-sample", { method: "POST" }); if (r.ok) { showToast(t("toast_studio_ok")); await loadResults(); } });
  const clearBtn = $("clearStudioBtn");
  if (clearBtn) clearBtn.addEventListener("click", async () => { await fetch("/api/studio-clear", { method: "POST" }); await loadResults(); });
}

async function uploadStudioCsv(file) {
  const res = await fetch("/api/studio-csv", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ csv: await file.text() }) });
  const data = await res.json();
  if (res.ok) { showToast(`${t("toast_studio_ok")} (${data.count})`); await loadResults(); } else showToast(data.error || "CSV error");
}

function renderPrePublishTab() {
  const pp = state.prepublish;
  const winnerIdx = pp.result ? Number(pp.result.winner_index) : -1;
  const scoreMap = {};
  if (pp.result && Array.isArray(pp.result.candidates)) pp.result.candidates.forEach(c => { scoreMap[Number(c.index)] = c; });

  const cardsHtml = pp.candidates.map((c, idx) => {
    const sc = scoreMap[idx], isWin = winnerIdx === idx;
    const scoreBars = sc ? `
      <div style="margin-top:10px;padding-top:10px;border-top:1px solid rgba(128,128,128,0.2);">
        <div class="score-row"><span><strong>${sc.overall_score}/100</strong></span><div class="bar-track"><div class="bar-fill ${sc.overall_score >= 80 ? "bar-good" : "bar-mid"}" style="width:${sc.overall_score}%"></div></div></div>
        <div class="score-row"><span>${esc(t("pp_clarity"))}</span><span>${sc.clarity}</span></div>
        <div class="score-row"><span>${esc(t("pp_contrast"))}</span><span>${sc.contrast}</span></div>
        <div class="score-row"><span>${esc(t("pp_curiosity"))}</span><span>${sc.curiosity}</span></div>
        <div class="score-row"><span>${esc(t("pp_synergy"))}</span><span>${sc.title_synergy}</span></div>
        <div class="score-row"><span>${esc(t("pp_mobile_r"))}</span><span>${sc.mobile_readability}</span></div>
        ${(sc.improvements && sc.improvements.length) ? `<ul style="margin:8px 0 0;padding-left:16px;font-size:11.5px;opacity:0.85;">${sc.improvements.map(x => `<li>${esc(x)}</li>`).join("")}</ul>` : ""}
      </div>
    ` : "";
    return `
      <div class="yt-mock ${pp.theme === "light" ? "light" : ""} ${isWin ? "winner" : ""}">
        <button class="remove-cand" data-rm-cand="${idx}" type="button">&times;</button>
        <div class="yt-mock-thumb"><img src="${c.dataUrl}" alt="${esc(c.name)}">${isWin ? `<span class="yt-mock-badge">#1 ${esc(t("pp_winner"))}</span>` : ""}<span class="yt-mock-time">12:34</span></div>
        <div class="yt-mock-meta"><div class="yt-mock-avatar"></div><div style="min-width:0;flex:1;"><div class="yt-mock-title">${esc(pp.title || c.name)}</div><div class="yt-mock-sub">Your Channel · 42K views · 2 hours ago</div></div></div>
        ${scoreBars}
      </div>
    `;
  }).join("");

  $("panel-prepublish").innerHTML = `
    <div class="panel">
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px;">
        <input id="ppTitleInput" class="input" style="flex:1;min-width:240px;" type="text" placeholder="${esc(t("pp_title_ph"))}" value="${esc(pp.title)}">
        <button class="filter-chip ${pp.device === "desktop" ? "active" : ""}" id="ppDesktopBtn" type="button">${esc(t("pp_desktop"))}</button>
        <button class="filter-chip ${pp.device === "mobile" ? "active" : ""}" id="ppMobileBtn" type="button">${esc(t("pp_mobile"))}</button>
        <button class="filter-chip ${pp.theme === "dark" ? "active" : ""}" id="ppDarkBtn" type="button">${esc(t("pp_dark"))}</button>
        <button class="filter-chip ${pp.theme === "light" ? "active" : ""}" id="ppLightBtn" type="button">${esc(t("pp_light"))}</button>
      </div>
      <div class="dropzone" id="ppDrop"><div style="font-weight:600;font-size:14px;">${esc(t("pp_drop_title"))}</div><p>${esc(t("pp_drop_desc"))}</p><input type="file" id="ppFileIn" accept="image/*" multiple style="display:none;"></div>
      <div style="display:flex;gap:8px;margin-top:12px;justify-content:flex-end;">
        ${pp.candidates.length ? `<button class="btn btn-ghost" id="ppClearBtn" type="button">${esc(t("pp_clear"))}</button>` : ""}
        <button class="btn btn-primary" id="ppCompareBtn" type="button" ${pp.loading ? "disabled" : ""}>${esc(pp.loading ? t("pp_comparing") : t("pp_compare"))}</button>
      </div>
    </div>
    ${pp.result && pp.result.winner_reason ? `<div class="panel"><h3 class="pos">#1 ${esc(t("pp_winner"))}</h3><p style="margin:0;color:var(--text-secondary);">${esc(pp.result.winner_reason)}</p></div>` : ""}
    ${pp.candidates.length ? `<div class="feed-grid ${pp.device === "mobile" ? "mobile-mode" : ""}">${cardsHtml}</div>` : ""}
  `;

  $("ppTitleInput").addEventListener("input", (e) => { state.prepublish.title = e.target.value; document.querySelectorAll(".yt-mock-title").forEach(el => { el.textContent = e.target.value || "Untitled"; }); });
  $("ppDesktopBtn").addEventListener("click", () => { state.prepublish.device = "desktop"; renderPrePublishTab(); });
  $("ppMobileBtn").addEventListener("click", () => { state.prepublish.device = "mobile"; renderPrePublishTab(); });
  $("ppDarkBtn").addEventListener("click", () => { state.prepublish.theme = "dark"; renderPrePublishTab(); });
  $("ppLightBtn").addEventListener("click", () => { state.prepublish.theme = "light"; renderPrePublishTab(); });
  const drop = $("ppDrop"), fileIn = $("ppFileIn");
  drop.addEventListener("click", () => fileIn.click());
  drop.addEventListener("dragover", (e) => { e.preventDefault(); drop.classList.add("dragover"); });
  drop.addEventListener("dragleave", () => drop.classList.remove("dragover"));
  drop.addEventListener("drop", (e) => { e.preventDefault(); drop.classList.remove("dragover"); addCandidateFiles(e.dataTransfer.files); });
  fileIn.addEventListener("change", () => addCandidateFiles(fileIn.files));
  const clr = $("ppClearBtn");
  if (clr) clr.addEventListener("click", () => { state.prepublish.candidates = []; state.prepublish.result = null; renderPrePublishTab(); });
  $("ppCompareBtn").addEventListener("click", runPrePublishEval);
  $("panel-prepublish").querySelectorAll("[data-rm-cand]").forEach(btn => btn.addEventListener("click", () => { state.prepublish.candidates.splice(Number(btn.dataset.rmCand), 1); state.prepublish.result = null; renderPrePublishTab(); }));
}

function addCandidateFiles(fileList) {
  Array.from(fileList || []).filter(f => f.type.startsWith("image/")).slice(0, 4 - state.prepublish.candidates.length).forEach(file => {
    const reader = new FileReader();
    reader.onload = () => { state.prepublish.candidates.push({ name: file.name, dataUrl: reader.result }); state.prepublish.result = null; renderPrePublishTab(); };
    reader.readAsDataURL(file);
  });
}

async function runPrePublishEval() {
  const pp = state.prepublish;
  if (pp.candidates.length < 2 || !pp.title.trim()) { showToast(t("pp_need_2")); return; }
  const model = getSelectedModel();
  if (!model) { showToast(t("toast_pick_model")); return; }
  pp.loading = true; renderPrePublishTab();
  try {
    const res = await fetch("/api/prepublish", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: pp.title.trim(), provider: $("providerSelect").value, model, disable_thinking: state.disableThinking, language: state.lang, candidates: pp.candidates.map(c => ({ name: c.name, data_url: c.dataUrl })) })
    });
    const data = await res.json();
    if (!res.ok) showToast(data.error || "Evaluation failed"); else pp.result = data;
  } catch (err) { showToast(String(err)); }
  finally { pp.loading = false; renderPrePublishTab(); }
}

function renderGallery(items, labels) {
  const filtered = items
    .filter(i => state.galleryFilter === "top" ? i.outlier_score >= 1.3 : (state.galleryFilter === "low" ? i.outlier_score < 0.9 : true))
    .filter(i => !state.searchQuery || i.title.toLowerCase().includes(state.searchQuery) || (i.extracted_text || "").toLowerCase().includes(state.searchQuery))
    .sort((a, b) => state.galleryFilter === "low" ? a.outlier_score - b.outlier_score : b.outlier_score - a.outlier_score);

  const cardsHtml = filtered.map((r, idx) => {
    const scoreCls = r.outlier_score >= 1.5 ? "score-good" : (r.outlier_score >= 0.9 ? "score-mid" : "score-low");
    const stagger = idx < 12 ? `stagger" style="animation-delay:${idx * 26}ms` : "";
    const tags = [labels[r.hook_type] || r.hook_type, labels[r.layout_type] || r.layout_type, r.has_text ? `${r.word_count} ${t("words_unit")}` : t("no_words")].filter(Boolean);
    return `
      <article class="thumb-card ${stagger}" data-vid="${esc(r.video_id)}">
        <div class="thumb-media"><img src="/thumbs/${esc(r.thumb_rel_path)}" alt="${esc(r.title)}" loading="lazy"><span class="score-badge ${scoreCls}">${r.outlier_score.toFixed(2)}x</span><span class="views-badge">${fmtViews(r.view_count)}</span></div>
        <div class="thumb-body"><div class="thumb-ch">${esc(r.channel_name)}</div><div class="thumb-title">${esc(r.title)}</div><div class="thumb-tags">${tags.map(tg => `<span class="tag">${esc(tg)}</span>`).join("")}</div></div>
      </article>
    `;
  }).join("");

  $("panel-gallery").innerHTML = `
    <div class="gallery-toolbar">
      <button class="filter-chip ${state.galleryFilter === "all" ? "active" : ""}" data-gf="all">${esc(t("filter_all"))} (${items.length})</button>
      <button class="filter-chip ${state.galleryFilter === "top" ? "active" : ""}" data-gf="top">${esc(t("filter_top"))}</button>
      <button class="filter-chip ${state.galleryFilter === "low" ? "active" : ""}" data-gf="low">${esc(t("filter_low"))}</button>
      <input id="searchInput" class="input" type="text" placeholder="${esc(t("search_ph"))}" value="${esc(state.searchQuery)}" style="height:30px;margin-left:auto;min-width:210px;">
    </div>
    <div class="gallery" id="galleryGrid">${cardsHtml || `<p style="color:var(--text-muted)">${esc(t("no_match"))}</p>`}</div>
  `;

  $("panel-gallery").querySelectorAll("[data-gf]").forEach(btn => btn.addEventListener("click", () => { state.galleryFilter = btn.dataset.gf; renderGallery(items, labels); }));
  const sIn = $("searchInput");
  if (sIn) sIn.addEventListener("input", () => { state.searchQuery = sIn.value.trim().toLowerCase(); renderGallery(items, labels); const n = $("searchInput"); if (n) { n.focus(); n.setSelectionRange(n.value.length, n.value.length); } });
  $("galleryGrid").querySelectorAll("[data-vid]").forEach(card => card.addEventListener("click", () => { const rec = items.find(i => i.video_id === card.dataset.vid); if (rec) openDetailModal(rec, labels); }));
}

function openDetailModal(r, labels) {
  $("modalImg").src = `/thumbs/${r.thumb_rel_path}`;
  const ytUrl = `https://www.youtube.com/watch?v=${encodeURIComponent(r.video_id)}`;
  $("modalContent").innerHTML = `
    <div class="modal-top">
      <div><div class="thumb-ch">${esc(r.channel_name)} &middot; ${fmtViews(r.view_count)} ${esc(t("views_suffix"))} &middot; ${r.outlier_score.toFixed(2)}x</div><h3>${esc(r.title)}</h3></div>
      <div style="display:flex;gap:8px;flex-shrink:0;"><a class="btn" href="${ytUrl}" target="_blank" rel="noopener">YouTube</a><button class="btn" id="closeModalBtn" type="button">${esc(t("close"))}</button></div>
    </div>
    <p style="margin:6px 0 0;color:var(--text-secondary);">${esc(r.one_line_summary || "")}</p>
    <div class="modal-grid">
      <div class="meta-box"><div class="k">${esc(t("m_hook"))}</div><div class="v">${esc(labels[r.hook_type] || r.hook_type)}</div></div>
      <div class="meta-box"><div class="k">${esc(t("m_layout"))}</div><div class="v">${esc(labels[r.layout_type] || r.layout_type)}</div></div>
      <div class="meta-box"><div class="k">${esc(t("m_text"))}</div><div class="v">${esc(r.extracted_text || t("no_text"))}</div></div>
      <div class="meta-box"><div class="k">${esc(t("m_title_rel"))}</div><div class="v">${esc(labels[r.text_repeats_title] || r.text_repeats_title)}</div></div>
      <div class="meta-box"><div class="k">${esc(t("m_face"))}</div><div class="v">${r.has_face ? esc(labels[r.face_emotion] || r.face_emotion) : esc(t("none_val"))}</div></div>
      <div class="meta-box"><div class="k">${esc(t("m_brands"))}</div><div class="v">${esc(r.detected_brands || t("none_val"))}</div></div>
      <div class="meta-box"><div class="k">${esc(t("m_metric_theme"))}</div><div class="v">${r.has_number_or_metric ? esc(t("metric_yes")) : esc(t("metric_no"))} · ${r.is_dark_theme ? esc(t("dark_yes")) : esc(t("dark_no"))}</div></div>
      <div class="meta-box"><div class="k">${esc(t("m_colors"))}</div><div class="v">${esc((r.dominant_colors || []).join(", ") || "-")}</div></div>
    </div>
  `;
  $("detailModal").classList.remove("hidden");
  $("closeModalBtn").addEventListener("click", () => $("detailModal").classList.add("hidden"));
}

/* Init & Global Events */
$("addUrlBtn").addEventListener("click", addChannelFromInput);
$("urlInput").addEventListener("keydown", (e) => { if (e.key === "Enter") { e.preventDefault(); addChannelFromInput(); } });
$("providerSelect").addEventListener("change", () => loadModelsForProvider($("providerSelect").value));
$("modelSelect").addEventListener("change", toggleCustomModelInput);
$("refreshModelsBtn").addEventListener("click", () => loadModelsForProvider($("providerSelect").value, getSelectedModel()));
$("thinkToggle").addEventListener("click", () => {
  state.disableThinking = !state.disableThinking;
  renderThinkToggle();
  fetch("/api/config", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ disable_thinking: state.disableThinking }) });
});
$("settingsBtn").addEventListener("click", () => openSettingsModal("general"));
$("cancelSettingsBtn").addEventListener("click", closeSettingsModal);
$("saveSettingsBtn").addEventListener("click", saveSettings);
$("settingsModal").addEventListener("click", (e) => { if (e.target === $("settingsModal")) closeSettingsModal(); });
$("settingsTabsBase").querySelectorAll(".tab-btn").forEach(btn => btn.addEventListener("click", () => setSettingsTab(btn.dataset.stab)));
$("tourBtn").addEventListener("click", startOnboardingTour);
$("replayTourBtn").addEventListener("click", () => { closeSettingsModal(); setTimeout(startOnboardingTour, 120); });
$("startBtn").addEventListener("click", () => startJob(false));
$("regenBtn").addEventListener("click", () => startJob(true));
$("cancelBtn").addEventListener("click", cancelJob);
$("navLinks").querySelectorAll(".nav-link").forEach(btn => btn.addEventListener("click", () => setTab(btn.dataset.tab)));
window.addEventListener("resize", () => { updateNavIndicator(); updateSettingsTabClip(); });
$("detailModal").addEventListener("click", (e) => { if (e.target === $("detailModal")) $("detailModal").classList.add("hidden"); });
document.addEventListener("keydown", (e) => { if (e.key === "Escape") { $("detailModal").classList.add("hidden"); $("settingsModal").classList.add("hidden"); } });

(async () => {
  await loadConfig();
  await pollStatus();
  await loadResults();
  if (!localStorage.getItem("openytanalyzer_tour_done")) {
    setTimeout(() => { if (window.driver && window.driver.js) startOnboardingTour(); }, 450);
  }
})();
