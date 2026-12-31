# Web service for the chat page
From `backend/`: `uvicorn app.api.server:app --port 8000`. Interactive list of addresses: http://localhost:8000/docs
Send the header `X-Visitor` with a random id that the page keeps, so that everyone sees only their own chats.

| Address | What it does |
|---|---|
| `POST /api/chats` | new chat, returns its `id` |
| `GET /api/chats` | earlier chats for the left panel: title, dates, approved or not |
| `GET /api/chats/{id}` | one chat with all messages |
| `POST /api/chats/{id}/messages` | one message, returns the reply |
| `GET /api/filters` | choices for the filters below the chat box (all optional) |
| `GET /api/sources` | what every source id means |
| `GET /api/health` | running or not, and which language model |

## A message
Send any of these: `text`; `quote: {text, creator}` for a quoted reply; `filters: {ads, audience, language, sizes, niches, avoid, goal, season, related, max_creators}` (`null` or `[]` removes one); `choice: 0` for an answer under our question; `press: {action: "approve"}` or `{action: "use_bill", bill: "fewer"}` for a button.

## A reply
| Field | Meaning |
|---|---|
| `kind` | plan, question, why_not, answer, approved or note |
| `bills`, `selected` | up to three bills; show the selected one. Each has `lines` (creator code, niche, size tier, subscribers, views, price, check) and `total` |
| `sections` | explanation. Each sentence is a list of pieces; a piece with `source` is a figure |
| `text` | one plain line, for kinds without a bill |
| `question` | `{text, choices}` or empty |
| `understood`, `assumed` | the brief so far, and whether you, a filter or an assumption set it |
| `notes` | things we cannot do, or a wanted creator who did not fit |
| `sources` | the sources used in this reply. Show the name of the source next to or behind each figure |
Every figure is `{value, shown, source}`. Print `shown`. Prices are simulated unless `source` is `manager`.
