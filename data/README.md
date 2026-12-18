# transport.json — data notes

The dataset in `transport.json` is a **curated snapshot** of Yerevan's public
transport network, not a live feed. Yerevan has no public GTFS or schedule API;
the only open data available is three PDFs on
[data.opendata.am](https://data.opendata.am/dataset/route-network-of-yerevan-city):
`bus.pdf`, `minibus.pdf`, `trolleybus.pdf` — which list route length, cycle
time and route status, without real-time schedules.

What's included:

- **Metro** — Karen Demirchyan Metro (main line, 9 stations) + Charbakh branch
  (2 stations). Fare: 150 AMD (2026).
- **Trolleybus** — all 5 routes Տ1–Տ5 (renumbered in June 2026).
- **Bus** — a selection of the most-used city routes (1, 5, 11, 18, 44, 55, 59)
  plus airport buses 100 and 201 (24/7).
- **Minibus (marshrutka)** — a few popular intercity routes (Sevan, Gyumri, Dilijan).

Stop lists are **simplified** (endpoints + key transfer stops), not the full stop
sequence — that keeps the schema readable and short.

Times and intervals are approximate: sources disagree on exact metro hours
(06:30 / 07:30 open; 23:00 close), so numbers here are reasonable averages. For
authoritative times check:

- <https://transport.yerevan.am> — city ticket portal
- Yandex Maps (live trolleybus and bus positions)

## Adding a new route

1. Open `transport.json`.
2. Append an object to `routes[]` with a unique `id`, `type` (one of
   `metro|bus|trolleybus|minibus`), `number`, and the four localized fields
   (`name`, `from`, `to`, each stop in `stops[]`) in all three languages:
   `hy`, `ru`, `en`.
3. Add a `schedule` block: `first`, `last` (24h `HH:MM`), and
   `interval_min.peak`, `interval_min.off_peak` in minutes.
4. Optionally add `schedule.notes` with all three translations.

No code change is needed — the bot reloads `transport.json` on next start.
