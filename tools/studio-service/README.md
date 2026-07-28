# Studio Service (FS-OS)

Studio operations module adapted from [athompson36/service-department](https://github.com/athompson36/service-department) (electrical contracting OS) for an independent recording studio / artist / producer.

**Philosophy:** AI proposes → human approves. Quotes, invoices, and outbound communications stay draft until approved.

## Domain map

See [`Cursor Docs/context/studio-service-department-context.md`](../../Cursor%20Docs/context/studio-service-department-context.md).

| Upstream | Studio |
|----------|--------|
| Customer | Client |
| Job | Session |
| Materials | Inventory |
| Employee | Team member |

## Quick start

```bash
cd tools/studio-service
python3 -c "from studio_service import StudioServiceManager; print(StudioServiceManager().dashboard())"
python3 -m pytest tests/ -v --import-mode=importlib
```

## Data

- SQLite DB: `Cursor Docs/config/studio-service.db` (created on first use; seed rooms/inventory/compliance)
- Dashboard: **Studio Ops** page · APIs under `/api/studio-service/*`

## Features (v1)

- Clients + billing profiles
- Sessions (inquiry → paid lifecycle)
- Rooms, team, time entries
- Inventory + session line items
- Quotes / invoices with approve-before-send
- Payments, compliance reminders, draft communications
