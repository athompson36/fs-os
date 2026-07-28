# FS-OS Master TODO — Modules & Integration

Updated: 2026-07-28 (post external-project audit)

Live view: Dashboard → **Modules** · Data: `Cursor Docs/inventories/module-status.json`

---

## P0 — Now

- [x] Full audit of 11 uploaded repos (code vs roadmap, docs, context)
- [x] `module-status.json` + 14 per-module roadmaps
- [x] Dashboard Modules page (color meters → roadmaps)
- [x] Rewrite master external-projects integration roadmap
- [x] Live conversation OFF by default + activation settings (PTT / MIDI / DMX learn)
- [x] Built-in WireGuard VPN option + companion QR / invite (Remote page)
- [x] Studio Service module (Service Department → studio ops) + Studio Ops dashboard
- [ ] Doc hygiene: AmbiIRverb CURRENT_STATE, fs-dmx-pro progress, gateway CONTEXT, fs-sampler README
- [ ] fs-cos-vis OSC/HTTP bridge skeleton in FS-OS
- [ ] Companion phone app (scan QR / open fsos:// invite)

## P1 — Near term

- [ ] m5-midi-chords wrap under `tools/midi-devices/`
- [ ] hue-dmx LAN RPC → dashboard lighting panel
- [ ] ambi-a_ir IR catalog into Music Intelligence
- [ ] Fix MicroFreakEditor plan (Swift, not Python/WebMIDI)
- [ ] Artist Context questionnaire UI on dashboard
- [ ] Optional privileged `wg-quick` apply from dashboard
- [ ] VPN peer handshake / last-seen from `wg show`
- [ ] Studio Service: POs, calendar conflicts, CSV/PDF export
- [ ] Link Studio Service sessions ↔ `Projects/` contexts

## P2 — Medium

- [ ] neural-mix REST/MCP sidecar registration
- [ ] AmbiIRverb VST3/AU build + plugin inventory
- [ ] MicroFreak HW MIDI validation + Seq clock

## P3 — Later

- [ ] fs-sampler real audio I/O + melodic chop
- [ ] gateway-synth packaging + launch from FS-OS

## P4 — Hold

- [ ] fs-dmx-pro: real DMX output + frontend before further investment
- [ ] ambi-ir-lite: fold into ambi-a_ir or archive
- [ ] Pending uploads: space-tune-M32, M32-AUTOTUNE-FOH, VFXCtrl, VerseLab, multicam, alice-mic-alchemy, fs-seqarp

## Doc / context hygiene

- [ ] fs-dmx-pro root README + honest % + .cursor
- [ ] ambi-ir-lite fill or delete empty docs
- [ ] hue-dmx remove "starter" framing
- [ ] neural-mix temper FINAL_STATUS; add .cursor
- [ ] ambi-a_ir document dual-tree status
- [ ] fs-cos-vis .cursor context for Show Director

---

See also: `Cursor Docs/roadmaps/fs-os-external-projects-integration.md`
