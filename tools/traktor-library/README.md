# Traktor Library + Archive Utility (MVP)

A local-first, non-destructive toolkit for Flyover Studio OS.

## Included now

- Timestamped ZIP backups of selected Traktor settings/collection folders, with SHA-256 manifest.
- Audio catalog scanner with global BPM, changing-tempo sections, key estimate, stability score, broad vibe tags, and loop-candidate flags.
- Mix recommendations based on tempo, tonal center, energy, brightness, danceability and shared vibe.
- Exact duplicate detection across selected drives/folders, with a recommended keeper based on metadata completeness and modified time.
- Non-destructive tempo-map/quantization plans for unstable recordings.
- JSON schema and S2 MK1 transition-deck mapping specification.

The utility never deletes or overwrites source media. Duplicate reports recommend **review then move to quarantine**.

## Setup (Windows PowerShell)

```powershell
cd "Rydell\Documents\Cursor Projects\fs-os-main"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r tools\traktor-library\requirements-audio.txt
```

## Examples

```powershell
# Back up Traktor settings and collection
py tools\traktor-library\traktor_tool.py backup `
  "$env:USERPROFILE\Documents\Native Instruments\Traktor 3.x.x" `
  --destination "$env:USERPROFILE\Documents\Flyover Backups\Traktor"

# Scan music folders
py tools\traktor-library\traktor_tool.py scan "D:\Music" "E:\Projects" -o data\traktor-catalog.json --hash

# Dynamic tempo map / quantization recommendation
py tools\traktor-library\traktor_tool.py tempo-map "D:\Music\live-drum-track.wav" -o data\tempo-map.json

# Recommend compatible tracks
py tools\traktor-library\traktor_tool.py recommend data\traktor-catalog.json "Atmosphere 1.0.wav" -o data\recommendations.json

# Duplicate scan (audio and common project formats)
py tools\traktor-library\traktor_tool.py duplicates "D:\Music" "E:\Projects" -o data\duplicate-report.json
```

## Current boundary

Traktor's proprietary `.tsi` and collection data should not be fabricated without a known-good export from the exact installed version/controller. The mapping JSON captures intent and can be compiled after importing actual control identifiers. Audio quantization currently produces a tempo map and recommendation; rendering a stretched copy is intentionally deferred until a specific stretch engine and output policy are approved.
