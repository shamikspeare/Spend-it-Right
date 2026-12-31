# Frontend
`web/` is the chat page (Next.js, TypeScript). Start it with `bash start.sh` in the folder above, then open http://localhost:3000.
- `components/`: the chats on the left, the bill, the answer text, the chat box and its filters.
- `lib/filters.ts`: the filter choices. `lib/api.ts`: calls to the web service in `backend/app/api`; `docs/api.md` lists what to send and what comes back.
- `next.config.ts`: passes `/api` on to port 8000.
