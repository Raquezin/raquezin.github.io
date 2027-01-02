---
title: "How I turned Spanish canoeing pages into PalistApp"
date: 2026-10-20
description: "Scraping nine federation sites, fixing corrupted accents with 843 alias rules, and serving 155,000+ race rows from PostgreSQL and Go on a free tier."
blurb: "What happens when a single '?' in a surname splits a paddler’s career in two? Inside the scraper, entity-resolution pipeline and Go API behind PalistApp."
image: "projects/palistapp.webp"
---

Suppose a kayaker races in Galicia on Saturday and at a national regatta a month later. On one page her surname has an accent. On another, an encoding hiccup turns that accent into a literal question mark.

If you import both pages straight into a database, she becomes two different athletes. **How do you keep race histories intact when the source sites don’t share IDs, languages or clean encodings?**

I built [**PalistApp**]({{< relref "projects/palistapp" >}}) so paddlers and coaches in Spain could check career results from their phone instead of digging through separate federation websites and PDFs. In my local scraped archive covering 2024–2026 across nine sites (the national federation plus eight regional ones), that comes out to **1,036 regattas, 28,366 heats, 155,855 result rows and 19,705 unique paddler IDs**.

## Scraping politely, because Cloudflare holds the door

The national and regional sites are fronted by Cloudflare. Bursts around two requests per second trigger long bans, so the Python scraper (`WebRequester`) paces requests to **40 per minute per host**—one every 1.5 seconds. If a host still replies with HTTP `429`, the client pauses that host for at least **600 seconds** (or longer if `Retry-After` asks for it) and drops the host after three consecutive `429` responses.

Some responses drop on DNS or connection timeouts, so the requester can fall back to calling the server directly by IP with the original `Host` header.

A full rescrape every day would be wasteful, so each run uses two rolling windows:

- **Last 7 days and next 7 days** — refresh recent results and pick up upcoming schedules and start lists.
- **Last 30 days** — rescue heats whose results were published late.

The daemon adjusts its sleep schedule to match the race calendar. From Monday to Thursday it runs once every 24 hours. On Friday it sleeps until Saturday morning. On weekends—when regattas actually happen—it loops **every hour** and sends its console output to a Telegram chat.

The HTML itself brings its own quirks. Several sites embed rotating `?token=` parameters in links, so the scraper strips tokens before using any URL as an identity key. Result rows carry 14 shorthand status codes (`ELI`, `DSQ`, `DNS`, `DNF`, `VOL`, `QFA` and others) that get mapped to readable Spanish labels, split offsets after `+` are stripped from finish times, and dragon-boat tags like `[Ti]` and `[Ta]` expand to `[Timonel]` and `[Tambor]`.

## When `?` breaks a name in half

The hardest problem wasn’t parsing HTML. It was deciding whether two strings referred to the same person or club.

Every paddler key is `(normalizar(nombre), normalizar(club))`, where `normalizar` transliterates accents with `unidecode`, uppercases the text and collapses extra spaces. Scoping the key by club is a deliberate trade-off: two athletes with the same name at different clubs stay separate, though a paddler who switches clubs gets a second profile.

Even within one club, accents break. Of the **843 rules** in `iguales_nombre.txt`, **841 contain a `?`**. A helper script groups athletes by club, compares any name containing `?` against clean names from the same club using `difflib.SequenceMatcher`, and flags matches at a **0.8 similarity threshold** when both strings have the exact same length. Club aliases are mostly naming drift across federations rather than broken characters: `iguales_club.txt` has **196 lines** (347 `=` aliases), only 10 of which contain `?`.

Both files feed a dictionary builder that resolves chains transitively (`A = B`, `B = C` maps `A` straight to `C`) with a visited set to avoid cycles. Whenever editing those files reveals duplicate paddlers, the loader refuses to continue until I run `fusionar_palistas.py`:

1. Group duplicate IDs across all seasons at once and pick the **lowest numeric ID** as canonical.
2. Prefer display names without `?` when choosing the visible label.
3. Rewrite start lists (`salidas.json`) and result files (`resultados.csv`), deduplicating `(id_salida, ids_palista)` rows.
4. Generate a `fusion_palistas.sql` `DELETE` script to clean up merged IDs *after* every season has been re-upserted into PostgreSQL.

## No broken data enters PostgreSQL

Before loading a year into the database, `verificar_integridad` runs **10 checks** over the local files:

- Duplicate URLs across regattas or heats.
- Heats pointing to a missing regatta, or whose URL ID doesn’t match their parent regatta’s URL ID.
- Start lists or results referencing a missing paddler ID or missing heat ID.
- Duplicate `(id_salida, ids_palista)` result rows.
- Paddler histories pointing to a missing heat.
- Global `_id` uniqueness across regattas, heats and paddlers, plus checking that the highest ID hasn’t outrun the shared counter file.

If any single check returns a nonzero count, the daily loop skips the PostgreSQL upsert and alerts me on Telegram. Those invariants and the parser edge cases are covered by **1,716 lines of pytest tests** across five files.

## One array column and four languages

PostgreSQL stores four tables: `regatas`, `salidas`, `palistas` and `resultados`. Because canoeing includes crew boats (K2, K4 and 12-person dragon boats), `resultados` keeps crew members in an `ids_palista INT[]` column with `(id_salida, ids_palista)` as its primary key. Upcoming heats with no published times yet fall back to their start-list entries so they still appear on the site before race day finishes.

On every update, `regatas`, `salidas` and `palistas` upsert with `ON CONFLICT DO UPDATE`, while touched heats delete and re-insert their `resultados` rows in one pass.

The API is a small Go 1.26 service using Gin and `pgx/v5`. It exposes six endpoints under `/api/v1` (plus `HEAD /ping`), locks CORS to `https://www.palistapp.com`, paginates at **15 rows per page** and uses parameterized dynamic SQL. There’s no response cache—just a `pgxpool` connection pool with a one-minute idle timeout.

One detail that only shows up in Spanish sports data is language drift. Regional federations label the same discipline in Spanish, Galician, Catalan or Basque—`"Aguas Tranquilas"`, `"Augas Tranquilas"`, `"Aigües Tranquil les"` and `"Ur Lasaiak"` all mean flatwater sprint. Rather than overwriting the original scraped text, the API maps **12 canonical disciplines** to their regional variants with `disciplina ILIKE ANY(ARRAY[...])`. Crew names are expanded inline with `UNNEST(resultados.ids_palista)`, and the date endpoint finds the two closest regattas by sorting on `ABS(EXTRACT(EPOCH FROM (fecha - $1)))`.

## What I measured, and what I caught reading the code back

On Render’s free tier, [PalistApp](https://www.palistapp.com) handled **over 100,000 requests in its first four days**. I didn’t save percentile latency logs from the Go API itself, so I can’t quote a p50 or p99—only that I aimed for responses under 100 ms.

Going back through the SQL for this post also surfaced a real mismatch: the schema creates a **GIN index** on `resultados.ids_palista`, yet the paddler-history query filters with `$1 = ANY(resultados.ids_palista)`. PostgreSQL’s GIN operator class indexes `@>` containment (`resultados.ids_palista @> ARRAY[$1]`), not `ANY(...)`. Changing that single line is an easy win waiting for the next deploy.

If I rebuilt the entity resolution from scratch, I’d also separate club history from athlete identity so switching clubs doesn’t split a career—though first you’d have to solve homonyms without federation license numbers.
