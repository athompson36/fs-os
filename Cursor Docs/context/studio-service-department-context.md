# Service Department → Studio Service (FS-OS) Domain Map

Source: https://github.com/athompson36/service-department (public)  
Adapted for: independent recording studio, artist, producer, engineer.  
FS-OS module: `tools/studio-service/` · Dashboard: **Studio Ops**

Philosophy preserved: **AI proposes → human approves.** Nothing is sent, billed, or paid without approval.

## Entity remapping

| Service Department (electrical) | Studio Service (FS-OS) |
|--------------------------------|------------------------|
| Customer | **Client** (artist, band, label, producer hiring the room) |
| Billing profile | **Billing profile** (label accounting, manager, self-pay) |
| Job / job site | **Session** (tracking, vocal, mix, master, rehearsal, writing) |
| Job site address | **Location** (Room A/B, remote, on-location, mobile rig) |
| Job number | **Session / booking number** |
| Materials / Parts | **Inventory items** (tape, SD cards, strings, cables, consumables, rental SKUs) |
| Truck stock | **Studio stock** (in-house inventory) |
| Supplier | **Vendor** (Sweetwater, local shop, host, distributor) |
| Purchase order | **Purchase order** (gear/consumables for a session or stock) |
| Quote | **Quote** (day rate, package, à la carte) |
| Invoice | **Invoice** (session + overtime + rentals + fees) |
| Payment | **Payment** (client receipt / vendor payout) |
| Employee / journeyman | **Team member** (engineer, producer, assistant, runner) |
| Time card | **Time entry** (billable / non-billable hours) |
| Schedule / calendar | **Studio calendar** (rooms + people) |
| Compliance (licenses, vehicles, insurance) | **Compliance** (business license, insurance, PRO, backup drills) |
| Intake SMS link | **Client intake** (project brief + contacts) |
| Voice walkthrough notes | **Session notes** (voice/text capture → scope) |
| Customer portal | **Client portal** (approve quotes, pay, download) |
| Employee portal | **Team portal** (schedule, time, session briefs) |
| AI agents | **Studio AI agents** (quoting, follow-ups, reminders) |
| QuickBooks | **Accounting export** (optional QB / CSV for CPA) |
| Legal aid | **Contracts / releases** (session agreements, splits) |

## Feature adaptation (all major areas)

| Feature area | Studio behavior |
|--------------|-----------------|
| **Intake** | Collect artist/client contacts, billing party, project goal, references, file uploads (refs, demos) |
| **Sessions** | Status: inquiry → quoted → booked → in_progress → delivered → invoiced → paid → cancelled |
| **Quotes** | Day rates, package (track+mix), engineer rates, room rates, overtime rules — approve before send |
| **Scheduling** | Room + engineer calendar; conflict detection; Google Calendar sync (same pattern) |
| **Inventory** | Consumables + loaner/rental gear; stock vs purchased-for-session sources |
| **Vendors / POs** | Tie purchases to sessions; pay vendors after client payment clears when possible |
| **Invoicing** | Draft from session materials + time + fees; billing profile email; approve to send |
| **Payments** | Record client payments; schedule vendor payouts after clearance |
| **Team / time** | Engineers & rates; time entries per session; payroll summaries |
| **Bookkeeping / tax / bank** | AR/AP visibility; optional bank account registry; tax reminders |
| **Communications** | Draft emails/SMS — never auto-send |
| **Compliance** | Insurance, licenses, PRO registrations, drive backup verification reminders |
| **AI agents** | Quote wording, follow-ups, schedule proposals — always confirm |
| **Reports** | Revenue by room/engineer/client; utilization; outstanding AR |
| **Settings / export** | CSV/PDF export; theme prefs (dashboard) |

## What we are NOT copying verbatim

- Electrical parts taxonomy (breakers, 12/2, GFCI) → studio inventory taxonomy
- Vehicle registration compliance → replaced with studio/business compliance
- Full Electron/Swift/iPadOS admin stacks → FS-OS Python module + dashboard (companion app later via Remote Access VPN)

## FS-OS integration points

- **Projects/** song contexts link to Sessions
- **Music Intelligence** catalog for delivered stems/masters
- **Artist Context** informs quote language and package suggestions
- **Voice & Audio** for session note capture (when enabled)
- **Remote Access VPN** for client/team portal on phone
- **Hardware inventory** can seed loaner gear SKUs

## Source reference paths (upstream)

- Context: `context-docs/service-department-context.txt`
- Schema: `backend/prisma/schema.prisma`
- Routes: `backend/src/routes/*`
- Admin UI pages: `admin-app/src/pages/*`
