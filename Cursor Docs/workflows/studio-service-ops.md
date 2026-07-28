# Workflow — Studio Service Ops

Adapted from Service Department for Flyover Studio session operations.

## Philosophy

**AI proposes → human approves.** Draft quotes, invoices, and outbound messages never send until approved in Studio Ops (or a future client/team portal).

## Start here

1. Open Dashboard → **Studio Ops**
2. Confirm seed rooms / inventory look right (first DB open creates defaults)
3. Add a **client** (artist / band / label)
4. Create a **session** (tracking, vocal, mix, …)
5. Attach consumables / fees as session items
6. Generate a **quote** → **Approve** before sharing
7. After delivery, generate **invoice** → **Approve** → record **payment**

## Status lifecycle

`inquiry` → `quoted` → `booked` → `in_progress` → `delivered` → `invoiced` → `paid`  
(or `cancelled`)

## APIs

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/studio-service/status` | Dashboard summary |
| GET | `/api/studio-service/list/<table>` | List allowed tables |
| POST | `/api/studio-service/clients` | Create client |
| POST | `/api/studio-service/sessions` | Create session |
| POST | `/api/studio-service/sessions/<id>/status` | Update status |
| POST | `/api/studio-service/sessions/<id>/items` | Add session item |
| POST | `/api/studio-service/sessions/<id>/quote` | Draft quote from session |
| POST | `/api/studio-service/quotes/<id>/approve` | Approve quote |
| POST | `/api/studio-service/sessions/<id>/invoice` | Draft invoice |
| POST | `/api/studio-service/invoices/<id>/approve` | Approve invoice |
| POST | `/api/studio-service/invoices/<id>/pay` | Record payment |
| POST | `/api/studio-service/communications` | Draft message |
| POST | `/api/studio-service/communications/<id>/approve` | Approve message |

## Data location

`Cursor Docs/config/studio-service.db` (SQLite; gitignored if added to ignore patterns)

## Related

- Domain map: `Cursor Docs/context/studio-service-department-context.md`
- Upstream: https://github.com/athompson36/service-department
- Module roadmap: `Cursor Docs/roadmaps/modules/studio-service.md`
