# Changelog

## Unreleased — UI refresh & reliability fixes

- Modern dark palette with accessible blue actions and consistent native widgets.
- New start screen, import cards, workspace summaries and shorter navigation.
- Grouped export/network views, collapsible player details and mobile sidebar behavior.
- Apply the native theme through the installed launcher as well as repository configuration.
- Fix Community Cloud installation with requirements.txt; keep local uv lockfiles out of deployments and verify Cloud startup in CI.
- Keep imports in the main area, show the sidebar only for loaded playlist filters, and collapse playlist replacement controls.
- Connect remote HTTPS playback to configurable `PLAYER_CLOUD_PROXY_URL` relay (opt-out supported).
- Fix case-sensitive HTTPS->HTTP redirect check, onboarding TR file toggle & referer forwarding, editor health-check ID targeting, inline add validation without stopping tabs, LogoURL editing, MPEG-TS autoplay recovery, player retry without reloading `srcdoc`, LAN CORS/host detection, and cross-platform VisitorCounter temp path.

## 2.2.0 — 2026-09-30

- [SECURITY] Verified TLS, HTTP(S)/DNS/redirect policy and pinned direct connections.
- [SECURITY] Token-authenticated localhost proxy with isolated session state and optional LAN access.
- [SECURITY] Safe player embedding; explicit HTTPS sharing; optional configurable cloud relay for remote HTTPS hosts.
- Preserve hidden rows/logos on filtered edits; retain the existing playlist after failed imports.
- Preserve EPG/header/unknown M3U metadata, directives and comma-containing names.
- Bounded download/manifest reads and main-thread health progress; lazy export generation.
- Unified environment/version configuration, automatic cross-platform setup and packaged CLI/assets.
- Mandatory offline tests/lint/build in CI; updated setup, usage and security documentation.

# Değişiklik Günlüğü

Tüm önemli değişiklikler bu dosyada belgelenecektir.

## [2.0.0] - 2025-02-27

### Eklenenler
- Profesyonel tema sistemi
- Özel CSS stilleri
- Gelişmiş yapılandırma sistemi
- Detaylı dokümantasyon
- API referansı
- Kullanım kılavuzu
- Lisans dosyası
- Git attributes
- Changelog

### İyileştirmeler
- Modüler kod yapısı
- Daha iyi hata yönetimi
- Gelişmiş UI/UX
- Performans optimizasyonları

### Düzeltmeler
- Import path sorunları
- SSL sertifika hataları
- Tema geçiş sorunları

## [1.0.0] - 2025-01-01

### Eklenenler
- İlk sürüm
- M3U parse desteği
- URL ve dosya yükleme
- TR filtresi
- Temel düzenleme özellikleri
- Export fonksiyonları
- Ziyaretçi sayacı
