# System design
A manager types a goal and a budget. The co-pilot answers with a bill (who, how much, what to expect), a short explanation and, only when it matters, one question.

```
manager's message
  1 understand   copilot/understand.py    language model fills a fixed form; code checks it
  2 ask?         copilot/conversation.py  planner runs both readings; asks only if the plans really differ
  3 plan         planner/                 Influencer Intel + Trend Scout + Campaign Auditor + prices -> up to three bills
  4 explain      copilot/explain.py       language model writes the opening with tags; code fills in the figures. The details below it are ready sentences
reply for the page (api/)
```

## Who does what
| Part | Job | Never does |
|---|---|---|
| Language model (GPT-OSS 120B on Groq) | reads the message, writes the opening of the explanation, answers questions | picks creators, sets prices, writes a number |
| Influencer Intel (our trained model) | views, likes and comments of the next posts, with a range | |
| Trend Scout | which topics will have more or fewer videos in 6 weeks | says anything about views |
| Campaign Auditor | numbers worth checking, fit with the brand | accuses anyone |
| Planner | spends the budget, settles disagreements | |

## No invented numbers
- The model writes `{total_views}`; code puts in "26.7 lakh views" with its source. A sentence with a digit, a number word, an unknown tag, a typed creator code, figures of two creators, or a word such as "fake" is thrown away. If too little is left, our ready sentence is shown.
- The model copies the manager's words for money ("paanch lakh"); `copilot/money.py` works out the amount and checks that the words were really in the message.
- Every figure in a reply has a source id. `app/sources.py` says what each source is, with links, and marks simulated prices.
- The details (why these creators, what was given up, what could prove it wrong) are written by code. In our first test the language model reworded them too, and it turned differences round ("we lose 12.5 lakh fewer views") and repeated units. The opening and the answers stayed its job, with stricter checks.
- An answer about one creator only gets that creator's figures, because the model once mixed two creators' prices.
- What this does not catch: a sentence with correct figures but a clumsy or slightly wrong meaning.

## When it asks
At most one question with a plan, never the same one twice. Without a product or a budget there is no plan, so it asks for that. Otherwise the plan under the likeliest reading is shown first, and it asks only if another reading would move more than half of the money (topic, or views against likes and comments), or if a limit leaves at least a quarter of the budget unspent. Everything else is assumed and shown as assumed.

## When the agents disagree
Influencer Intel says how many views to expect, the Auditor how far to trust them. "Check first" counts a creator 30% lower and holds back half the money; "hold" keeps them out. A growing topic never cancels a flag. The section "How the three agents shaped it" shows how much money each agent moved, by planning once without it.

## Pushback
"Why not this creator?" finds the real reason (off topic, a limit, a flag, price) or rebuilds the bill with them in it and compares. A new budget, ad type, language or audience changes one field, and the reply starts with what changed. A quoted line tells the co-pilot whom "this" means.

## If the language model is down
Simple rules read the message and ready sentences explain the plan. The reply says so (`read_by`, `written_by`).

## Names and privacy
The server uses random public codes ("Creator 0413"). The list that links codes to channels stays in `data/private`. The language model, the page and the saved chats only see codes. What the manager types is sent to Groq.

## Growing it
| To add | Change |
|---|---|
| another language model | one file in `copilot/providers`, `LLM_PROVIDER` in `.env` |
| another agent | one folder in `agents`, one call in `planner/planner.py` |
| something new the manager can ask for | one field in `copilot/brief.py` and `copilot/understand.py` |
| a database for chats | another class with the four functions of `copilot/store.py` |
## Tested with the real model
`tests/ten_messages.py`, 29 December 2026: we ran the same 10 messages several times and fixed what went wrong, so the final score is not an untouched test. New messages found more problems (a described creator, a topic name not on our list), which are fixed too.

Known limits: the free Groq plan takes about two plan messages a minute, and slower answers wait for their turn; chats are files on one server; plans are worked out one at a time; visitors are told apart by an id the page makes, which is not a login.
