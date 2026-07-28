# Duplicate review and quarantine workflow — Flyover Studio OS

Step-by-step procedure for reviewing duplicate tracks, approving keeper selection, and safely quarantining duplicates with undo capability.

## Purpose

This workflow ensures **no data is lost** when removing duplicate tracks. All moves are:
- **Reviewed before execution** (no automatic deletion)
- **Manifest-based** (every move is logged)
- **Reversible** (undo command restores original locations)

---

## Prerequisites

- **Duplicate report** — Generated from `traktor_tool.py duplicates` command (Phase 0 MVP) or Music Intelligence DuplicateService (Phase 4)
- **Quarantine directory** — Designated folder for duplicate files (e.g., `Quarantine/Duplicates/`)
- **Backup** — Recommended: full backup of music folders before first quarantine operation

---

## Phase 0 (MVP) — Manual Review Workflow

**Current MVP:** `tools/traktor-library/traktor_tool.py duplicates`

### Step 1: Generate duplicate report

```bash
py tools/traktor-library/traktor_tool.py duplicates \
  "D:\Music" "E:\Projects" \
  -o data/duplicate-report.json
```

**Output:** `duplicate-report.json` with exact duplicate groups, recommended keeper, and duplicates list.

### Step 2: Review duplicate report

Open `duplicate-report.json` and review each duplicate group:

```json
{
  "exact_duplicate_groups": [
    {
      "sha256": "abc123...",
      "size": 5242880,
      "keep": "D:\\Music\\Song Name.wav",
      "duplicates": [
        "E:\\Projects\\Old\\Song Name (copy).wav",
        "E:\\Backup\\Song Name.wav"
      ],
      "reason": "Exact content match; keeper has the strongest metadata/newness score.",
      "action": "review_then_move_to_quarantine"
    }
  ]
}
```

**Review criteria:**
- Is the recommended keeper correct?
- Are the duplicates actually duplicates? (Same audio content, not alternate versions)
- Can you safely move duplicates to quarantine?

**If keeper is wrong:** Edit the JSON (swap `keep` and one of the `duplicates` entries) or note for manual handling.

### Step 3: Create quarantine directory

```bash
mkdir "D:\Quarantine\Duplicates\2026-07-28"
```

**Naming convention:** `Quarantine/Duplicates/<date>` for easy rollback by date.

### Step 4: Move duplicates (manual for MVP)

For each duplicate group, manually move duplicate files to quarantine:

1. Verify keeper file exists and plays correctly
2. Copy (not move) duplicates to quarantine first (safety step)
3. Verify copies in quarantine match originals (compare file sizes)
4. Delete originals from their original locations

**Important:** Do NOT delete originals until you've verified quarantine copies exist.

### Step 5: Document the operation

Create a manifest file documenting the moves:

```json
{
  "operation": "duplicate_quarantine",
  "date": "2026-07-28T19:00:00Z",
  "quarantine_dir": "D:\\Quarantine\\Duplicates\\2026-07-28",
  "moves": [
    {
      "original": "E:\\Projects\\Old\\Song Name (copy).wav",
      "quarantine": "D:\\Quarantine\\Duplicates\\2026-07-28\\Song Name (copy).wav",
      "keeper": "D:\\Music\\Song Name.wav",
      "sha256": "abc123..."
    }
  ]
}
```

Save as `quarantine-manifest-2026-07-28.json`.

---

## Phase 4 — Automated Quarantine Workflow

**Future implementation:** Music Intelligence DuplicateService

### Step 1: Generate duplicate report (with keeper scoring)

```python
from flyover_music_intelligence.duplicates import DuplicateService
from flyover_music_intelligence.library import Catalog

service = DuplicateService()
catalog = Catalog()  # Load from SQLite or JSON

# Find exact duplicates
groups = service.find_exact_duplicates(catalog.tracks)

# Score keepers (advanced: metadata, cue data, bitrate, artwork, provenance)
for group in groups:
    keeper, score, reason = service.score_keeper(group, catalog.tracks)
    group.keeper = keeper
    group.keeper_score = score
    group.reason = reason
```

### Step 2: Review quarantine plan

```python
# Create quarantine plan (reviewable, not executed yet)
plan = service.create_quarantine_plan(
    groups=groups,
    quarantine_dir=Path("D:/Quarantine/Duplicates/2026-07-28")
)

# Plan includes:
# - moves: List of (source, destination) tuples
# - manifest: Full move log with hashes
# - rollback: Undo commands
# - dry_run_report: Preview without execution

print(plan["dry_run_report"])
```

### Step 3: Approve and execute plan

```python
# User reviews plan and approves (interactive prompt or web UI)
if user_approves(plan):
    # Execute moves
    result = service.execute_quarantine_plan(plan)
    
    # result includes:
    # - manifest_path: Path to quarantine manifest JSON
    # - moved_count: Number of files moved
    # - errors: List of any move failures
    # - rollback_command: Command to undo
    
    print(f"Moved {result['moved_count']} duplicates")
    print(f"Undo command: {result['rollback_command']}")
```

### Step 4: Undo (if needed)

```bash
# Restore quarantined files to original locations
flyover-music quarantine undo quarantine-manifest-2026-07-28.json
```

---

## Safety checklist

- [ ] **Backup before first operation** — Full backup of music folders
- [ ] **Review duplicate report** — Verify keeper selection is correct
- [ ] **Verify keeper plays** — Play keeper file to confirm it's not corrupted
- [ ] **Copy before delete** — Copy duplicates to quarantine before deleting originals
- [ ] **Verify quarantine copies** — Compare file sizes and hashes
- [ ] **Save manifest** — Document all moves for undo capability
- [ ] **Test undo** — Verify undo command works (test on small batch first)

---

## Troubleshooting

### Keeper is wrong

**Solution:** Edit duplicate report JSON (swap `keep` and one `duplicates` entry) or manually select keeper before executing plan.

### Duplicate is not actually a duplicate

**Solution:** Remove from duplicate report JSON before executing plan. Report as false positive for future keeper scoring improvements.

### File move fails (permission error, disk full, etc.)

**MVP:** Manually move file and update manifest.  
**Phase 4:** DuplicateService logs error and continues with remaining files; failed moves are reported in execution result.

### Need to undo quarantine operation

**MVP:** Manually move files back using manifest JSON.  
**Phase 4:** `flyover-music quarantine undo <manifest.json>` command restores original locations.

---

## Related documentation

- **Music Intelligence architecture:** `Cursor Docs/architecture/music-intelligence-architecture.md`
- **Roadmap:** `Cursor Docs/roadmaps/music-intelligence-roadmap.md` (Phase 4: Duplicate and archive intelligence)
- **Traktor tool README:** `tools/traktor-library/README.md` (MVP duplicate detection)
- **DuplicateService:** `tools/music-intelligence/flyover_music_intelligence/duplicates/service.py`

---

*This workflow supports Librarian mode. Never delete duplicates without reviewing keeper selection and creating undo manifest.*
