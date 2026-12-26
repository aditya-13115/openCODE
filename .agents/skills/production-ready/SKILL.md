---
name: production-ready
description: Use when starting a new web app or service, when asked to make an app "production ready" ("production ready bana do"), harden it, scale it or prepare it for real users, when handed a long best-practice list to apply (Redis, RBAC, load balancing, tracing, backups), or when asked what to do now and what can wait.
---

# Production ready

What an app needs depends on what it holds and how much it is used. This skill turns the request, or somebody's checklist, into one table in which every item has a reason, a proof and a state.

**An item is done when its proof was seen, not when its code was written. A scaling item starts when its number is reached, not when it sounds serious.**

## 1. Get the facts

Read the code and README first. Ask the owner only for what is still missing, in one message:

- **People:** who signs in, and does one customer's data sit next to another's?
- **Money and one-time actions:** payments, webhooks, emails, anything that must happen exactly once?
- **Personal data:** names, phones, photos, uploads?
- **Host:** where does it run, and what does the host already do (HTTPS, compression, backups, rollback)?
- **Size:** users now and in three months; measured p95, CPU and error rate. "Not measured" is a valid answer: write it down.

## 2. Scan the code, then try what the scan can't see

With existing code, run the `ship-gate` scanner. Exit code 1 means it found something, not that it broke. Judge each finding by the facts from step 1: on a static page, "no health check" is a Skip row, whatever the scanner's verdict says.

```bash
python <this skill>/../ship-gate/scripts/ship_gate_scanner.py <project> --json --no-interactive
```

It has no check for the five below, so a clean scan says nothing about them. Read the code for each, then prove it on a local or test copy with made-up data, never on the live app:

1. **Another customer's record:** sign in as A, ask for B's id. Expect 404 or 403.
2. **Webhooks:** a forged message is refused, and the same event sent twice counts once.
3. **Outside calls:** each has a timeout, and a failed one (an email) can't undo or repeat a payment.
4. **Login cookie:** `HttpOnly`, `Secure`, `SameSite`.
5. **User text on the page:** `<img src=x onerror=alert(1)>` in a name shows as text.

## 3. Fill the table

Save it as `docs/PRODUCTION.md` in the project, so the next session continues from it. If you were asked only for a plan, put the table in the reply.

| Item | Stage | Why, from this app's facts | Proof | State |
|---|---|---|---|---|
| Backup restored | Now | One SQLite file on one disk | Copy restored elsewhere, row counts match | proved 12 Jan: 8,214 = 8,214 |
| Invoice belongs to the shop | Now | 41 shops share one table; `/invoices/{id}` has no owner check | Test: shop A asks for B's invoice, gets 404 | open |
| Redis | At a number | p95 is 180 ms | p95 over 500 ms for a week in Render metrics, after the queries are fixed | waiting |
| WebP photos | Skip | The app has no images | Comes back when photos are added | skipped |

- **Now:** without it, data leaks, data is lost or money is wrong.
- **Before launch:** real users meet it in their first week.
- **At a number:** the Proof column holds the number and the place it is read.
- **Skip:** the Why column holds the fact that makes it pointless.

Every column is filled in every row. **The owner gave a list:** every item on it gets a row, so nothing disappears silently. **No list:** rows only for what this app needs now, before launch or at a number, plus one line naming what you left out. `references/items.md` has the usual stage, proof and skip reason for about 40 items; read it before filling the table.

**Order inside a stage:** if the app already holds real data, the restored backup is row 1, before any change. After it come the rows a stranger can use to steal money or data, then the rest.

**The reply opens with** the verdict, the first three things to do and what you need from the owner. The table comes after that.

## 4. Work through it

1. Do the **Now** rows in order, one change at a time, each with its proof. Use the `ai-slop-guard` card for the area you touch.
2. A new dependency, service, paid plan or live-data change needs the owner's yes.
3. Before launch, run the scan again and go through its manual questions with the owner.
4. Report the count: "Now 6 of 6 proved, before launch 3 of 7, 4 waiting for a number, 9 skipped", then the open rows. While a Now or Before launch row is open, the answer to "is it ready?" is "not yet", with those rows.

## Common mistakes

| Mistake | Instead |
|---|---|
| "Backups: enabled" | The proof is a restore, with a count that matches |
| "Add Redis when traffic grows" | Name the number and where it is read |
| Trigger met by one slow query | Fix the query first, then measure again |
| Pressure to do the whole list before a demo | Now rows only, and demo on a copy with made-up data if they can't all be proved in time |
| "The rollback covers us" | It brings back code, not data: check the old code runs on the new database |
