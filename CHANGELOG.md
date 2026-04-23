# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-04-23

### Added
- Initial public release
- Single-symbol and multi-symbol sentiment aggregation workflow via `longbridge topic` CLI
- Low-quality filtering rules using interaction signals (`likes_count`, `comments_count`, `shares_count`)
- Three-label post classification (`bullish` / `bearish` / `neutral`) with `mixed` aggregate label
- Chinese and English output templates
- Normalized JSON output contract for programmatic use
- Two worked examples (single symbol + three-stock HK IPO portfolio)
- CI smoke test for CLI compatibility
