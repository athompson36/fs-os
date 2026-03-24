# Plugin Ecosystem Context

## Source
Derived from `FS_Complete_Plugin_Inventory_PreCleanup.xlsx` in the scanned archive.

## Counts
- Effects: **191**
- Instruments: **30**
- NI Library products: **105**

## Effects vendors seen
{
  "Apple": 31,
  "Celemony": 1,
  "FabFilter": 2,
  "HeadRush": 1,
  "IEM": 21,
  "Native Instruments": 19,
  "PreSonus": 44,
  "Waves": 39,
  "iZotope": 33
}

## Instrument vendors seen
{
  "Apple": 3,
  "Arturia": 1,
  "Native Instruments": 9,
  "PreSonus": 7,
  "UJAM": 8,
  "Waves": 2
}

## Operating assumptions for Cursor
- Prefer **single-row-per-plugin** logic in any new inventories.
- Treat VST3 stereo as the likely default keep-format unless a project doc says otherwise.
- If asked to clean, reorganize, or tag the plugin ecosystem, never delete blindly. Generate:
  1. a proposed plan,
  2. a manifest of changes,
  3. rollback notes.

## Studio utility tasks Cursor should be good at
- build plugin shortlists by task: vocal chain, psy FX, mastering, live-safe
- generate patch idea sheets tied to installed synths and effects
- suggest template chains using existing plugins
- build comparison docs across plugin families
- maintain inventory manifests and plugin notes without disturbing the original workbook

## Missing but recommended future documents
- `docs/inventories/plugin-favorites.md`
- `docs/inventories/plugin-presets-index.md`
- `docs/workflows/studio-one-template-system.md`
- `docs/workflows/plugin-cleanup-execution.md`
