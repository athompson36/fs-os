
# Flyover Studios Plugin Cleanup Strategy

## Goals
- Reduce Studio One scan time
- Reduce plugin browser clutter
- Improve creative flow
- Improve live reliability
- Prepare system for NeuralMix AI routing

## Phase 0 — Backup
- Screenshot / export plugin lists (Waves Central, Native Access, iZotope, Studio One Plugin Manager)
- Save mix templates

## Phase 1 — Format Standard
Keep:
- VST3 Stereo (primary)
- AU Stereo only for live‑critical plugins (Vocal Rider, Waves Tune RT)

Remove:
- Mono variants
- Surround variants (unless immersive project)
- VST2 legacy
- m→s routing versions

## Phase 2 — Waves Cleanup
Reinstall via Waves Central Custom Install:
- Install VST3 only
- Install Stereo only
- Keep AU only for live critical tools

## Phase 3 — Studio One Browser Restructure
Create Favorites folders:
- CORE MIX
- PSY DESIGN
- LIVE SAFE
- MASTERING
- UTILITY

## Phase 4 — Native Instruments Cleanup
Keep:
- VST3 FX
- Standalone apps

Remove:
- AU FX duplicates
- MFX variants unless used
- Legacy GR5 components

## Phase 5 — FabFilter
Keep VST3 Stereo only

## Phase 6 — iZotope Rationalization
Keep:
- Full Neutron
- Full Ozone
- Tonal Balance
- Relay

Optional remove:
- Individual module plugins

## Phase 7 — Apple AU Tools
Do not delete — move to Experimental folder

## Phase 8 — Template Lock Strategy
Build default mix template with:
- Pro‑Q
- CLA‑76
- Neutron
- Raum Send
- H‑Delay Send

## Phase 9 — CPU Tier Mapping
Label plugins:
- Green = Live Safe
- Yellow = Studio Only
- Red = Heavy Sound Design

## Phase 10 — NeuralMix Preparation
Tag plugins for:
- Automation safety
- CPU predictability
- Parameter stability
