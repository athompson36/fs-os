"""Flyover Music Intelligence — Local-first music library intelligence.

This package provides tools for:
- Audio analysis (BPM, key, energy, mood)
- Mix recommendations
- Controller mapping management
- DJ library integration (Traktor, etc.)
- Duplicate detection and management

Design Principles:
- Local-first: All processing happens locally
- Non-destructive: Never modifies source audio files
- Portable: JSON-based configurations
- Extensible: Plugin architecture for analyzers and adapters

Feature Areas:
- analysis/: DSP and semantic analysis
- recommendations/: Mix compatibility and transition planning
- library/: Catalog and metadata management
- duplicates/: Fingerprinting and keeper scoring
- controllers/: Device profiles and mapping tools
- integrations/: DJ platform adapters
"""

__version__ = "0.1.0"
