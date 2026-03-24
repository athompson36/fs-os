# Asset Manifest Workflow

Use this workflow for preset packs, disk images, manuals, backups, and plugin-related assets.

## Required manifest fields
- asset group name
- source path
- asset type
- author/vendor if known
- dependencies
- status
- do-not-edit warning if applicable
- notes

## Good uses
- Plinky pack index
- Ensoniq disk image manifest
- plugin preset folder index
- manual/reference library

## Validation
- manifest paths must match real files
- dependencies must be explicit when known
- unknown metadata should be marked `TBD`, not guessed
