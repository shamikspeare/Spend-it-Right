# Spend It Right

[![Spend It Right: know who to back, what to pay and what to expect. The app's dashboard and bill for a ₹10 lakh sunscreen launch](docs/images/cover.png)](https://spend-it-right-encode.vercel.app/)

<h3 align="center"><a href="https://spend-it-right-encode.vercel.app/">▶ Try the live demo</a></h3>

**Tell it what you are launching and how much you can spend. It tells you which YouTube creators to back, how much to pay each one and what to expect, and it changes the plan when you disagree.**

Built for the EnCode x Live2.ai challenge "Spend It Right". It covers YouTube creators in India.

Three things to know first:

- **The forecasts come from a model we trained** on 3.8 lakh real YouTube videos and tested on later ones. A language model does the talking, but it never picks a creator or writes a number.
- **All prices are simulated.** They follow published Indian rate guides and are labelled as simulated on the page.
- **Creators appear only as codes**, such as "Creator 0349". The data behind them is not in this repository, so a fresh clone cannot start the app by itself. The [live demo](https://spend-it-right-encode.vercel.app/) needs nothing installed.

## Contents

1. [Features](#features)
2. [Live demo](#live-demo)
3. [How to use it](#how-to-use-it)
4. [Installation](#installation)
5. [How it works](#how-it-works)
6. [The parts and what each one does](#the-parts-and-what-each-one-does)
7. [How each model works](#how-each-model-works)
8. [How the models work together](#how-the-models-work-together)
9. [Where the data comes from](#where-the-data-comes-from)
10. [How we labelled the data](#how-we-labelled-the-data)
11. [Test results](#test-results)
12. [Limits](#limits)
13. [Folder structure](#folder-structure)
14. [Reproduce the results](#reproduce-the-results)
15. [Change or extend it](#change-or-extend-it)

## Features

**Planning**
- Understands a goal in one or two sentences, in English, Hindi or Hinglish, including amounts such as "₹10 lakh", "1.5 cr" or "paanch lakh".
- Gives a plan straight away. It shows what it assumed and asks at most one question with a plan, only when the answer would move a lot of the money.
- Offers up to three bills: **Best fit**, **Safer views** and **Fewer creators**. The second and third appear only when they are really different and better at what their name says.
- Plans four ad types: shout-out, sponsored segment, full video and YouTube Short. Shorts have their own forecast and prices.
- Aims for views, for likes and comments, or for both.

**Changing the plan**
- "Why not this creator?" gives the real reason, or rebuilds the bill with them in it so you can compare.
- "Cut the budget to ₹6,00,000" makes a new bill and says who dropped out, who came in and what it costs you in views.
- You can add or remove creators, exclude subjects, limit channel size, plan for a season such as Diwali, or replace a simulated price with a real quote.
- Select any sentence, card or creator to quote it in your next message.
- Optional filters for ad length, region (by language) and audience. You never have to use them.

**Trust**
- Every plan explains why it chose these creators, how each agent changed it, what was given up and what could prove it wrong.
- Every figure carries its source. Point at a figure or open **Sources**.
- Every forecast has a range that is meant to hold 8 times out of 10.
- Unusual numbers are shown as something to check, never as an accusation. Half of that creator's money is held back until the check is done.

## Live demo

One campaign from first message to approved plan, in 2 minutes. Press play to watch, with sound and captions. Prices are simulated.

https://github.com/user-attachments/assets/215eb2da-1089-4ea8-abe5-3b5e7da9614c

Or try it yourself: **[open the live app](https://spend-it-right-encode.vercel.app/)**. The video is also in the repository as [docs/demo.mp4](docs/demo.mp4).

## How to use it

There are two ways to open it. After that, both work the same.

| | Live app | On your own computer |
|---|---|---|
| Best for | Trying it now, and the live presentation | Looking inside or changing it |
| What you need | A browser | Python, Node.js and the private data folder |
| Where | **[Open the live app](https://spend-it-right-encode.vercel.app/)** | http://localhost:3000, once it is running |

### Run it on your own computer

1. Install Python 3.12 or newer and Node.js 22 or newer.
2. Get the code: `git clone https://github.com/shamikspeare/Spend-it-Right.git`, then `cd Spend-it-Right`.
3. Put the `data/private` folder in place. **It is not in this repository**, because it holds real channels and stored YouTube statistics. Without it the app cannot start, so use the live app if you do not have it.
4. Optional: copy `.env.example` to `.env` and add your Groq key, to switch the language model on.
5. Run `npm start` (Linux), then open http://localhost:3000.

[Installation](#installation) has the steps for Mac and Windows, and what to do when something goes wrong.

### Your first plan

Type as you would to a colleague.

![A plan for a sunscreen launch with ₹10 lakh: cost, expected views with a range, and views by creator](docs/images/plan.png)

| Step | What you type or press | What you get |
|---|---|---|
| 1 | `We are launching a sunscreen for college students and we have ₹10 lakh.` | A bill, the reasons for it, and what it assumed |
| 2 | Click a creator in the bill | Views and price for one post, the range, the topic and the number check |
| 3 | `Why not someone more famous?` | The reason, and a second bill with that creator in it. Press **Use this bill** to take it |
| 4 | `Cut the budget to ₹6,00,000` | A new bill that starts with what changed |
| 5 | Use the quote button on a creator and ask `How sure are you?` | An answer about that creator only |
| 6 | Press **Approve plan** | The final list, what to check before paying, and when to look again |

More messages to try:

- `Only Shorts please, no long videos`
- `Budget phone launch in Tamil Nadu, 12 lakhs, we want lots of comments.`
- `bhai naya protein powder launch karna hai, paanch lakh ka budget hai`
- `Remove the most expensive one`
- `Creator 0349 asked for ₹90,000`

![The bill: creators, tier, niche, ad type, expected views and simulated price, with one creator opened](docs/images/bill.png)

Tiers are subscriber counts: **S+** over 50 lakh, **S** 10 to 50 lakh, **A** 5 to 10 lakh, **B** 1 to 5 lakh, **C** 60,000 to 1 lakh.

The co-pilot does not contact creators. Approving a plan saves it, and the next step is yours.

## Installation

### What you need

| | |
|---|---|
| Python | 3.12 or newer |
| Node.js | 22 or newer |
| Data | the `data/private` folder, which is **not in this repository** |
| Groq key | optional, from https://console.groq.com/keys |

**About the data.** `data/private` holds real channels and stored YouTube statistics. The brief asks us to hide creators' names, and YouTube's rules restrict sharing its statistics, so git ignores the folder. Without it the web service stops at the start with a "file not found" error. We chose this over shipping invented creators. The app needs only two parts of it:

```
data/private/creator_lists/creators_india.csv
data/private/live/
```

### Linux

```bash
git clone https://github.com/shamikspeare/Spend-it-Right.git
cd Spend-it-Right
# put data/private in place
npm start
```

Then open http://localhost:3000. The first start creates `.env`, installs what is missing and builds the page. Ctrl+C stops everything. On Ubuntu or Debian you may first need `sudo apt install python3-venv`.

### Mac

`npm start` needs bash 4.3 or newer, and the bash that comes with a Mac is older. Run `brew install bash` first, or follow the steps below.

### Windows, or by hand

First terminal, from the project folder:

```
python -m venv .venv
.venv\Scripts\activate                 (Mac or Linux: source .venv/bin/activate)
pip install -r backend/requirements.txt
copy .env.example .env                 (Mac or Linux: cp .env.example .env)
cd backend
uvicorn app.api.server:app --port 8000
```

Second terminal, from the project folder:

```
cd frontend/web
npm install
npm run build
npm start
```

This installs `torch` and `sentence-transformers` too, which are large. The chat does not need them, and `npm start` in the main folder skips them.

### Switch the language model on

Put your key in `.env` as `GROQ_API_KEY=...` and start again. Without a key the co-pilot still plans. It reads messages with simple rules and explains with ready sentences, and it says so. With a key, what you type is sent to Groq.

### Check that it works

From `backend/`, with the virtual environment active:

| Command | What it checks |
|---|---|
| `python tests/check_planner.py` | 18 live plans against the spending rules |
| `python tests/check_copilot.py` | 35 checks of the co-pilot and web service, no key needed |
| `python tests/ten_messages.py` | 10 manager messages with the real language model, needs a key |

On Windows, first run `set PYTHONUTF8=1` (PowerShell: `$env:PYTHONUTF8=1`).

`python -m app.copilot` from `backend/` runs the same co-pilot in the terminal.

### If something goes wrong

| What you see | What to do |
|---|---|
| `FileNotFoundError: ... data/private/...` | The data folder is missing or in the wrong place |
| "The co-pilot is not answering" on the page | The web service on port 8000 has stopped. Its error is in the terminal |
| "Address already in use" | Something else uses port 3000 or 8000. Stop it and start again |
| "The language model is not available right now" | The key is missing or wrong, or the free Groq limit is used up. Plans still work |

## How it works

One message goes through four steps. The language model works only at the two ends.

```mermaid
flowchart TD
    M["Manager's message"] --> U["1. Understand<br/>language model fills a fixed form,<br/>code checks it against the message"]
    U --> R{"Product and<br/>budget known?"}
    R -- no --> Q1["Ask for the missing one"]
    R -- yes --> P["2. Plan<br/>three agents and prices<br/>feed one planner"]
    P --> B["Up to three bills"]
    B --> A{"3. Would another reading<br/>move most of the money?"}
    A -- yes --> Q2["Add one question<br/>under the plan"]
    A -- no --> E
    Q2 --> E["4. Explain<br/>language model writes the opening with tags,<br/>code fills in figures and sources"]
    E --> S["Bill, reasons, sources"]
    S --> N{"Manager"}
    N -- "why not, new budget,<br/>filter, question" --> M
    N -- approves --> D["Approved plan with<br/>checks before paying"]
```

**How numbers stay honest.** The language model writes `{total_views}`, never "26.7 lakh". Code replaces the tag with the figure and its source. A sentence is thrown away if it contains its own number, an unknown tag, the figures of two creators, or a word such as "fake". If too little is left, a ready sentence takes its place. A budget must appear in the manager's own words, or it is ignored.

## The parts and what each one does

```mermaid
flowchart LR
    W["Chat page<br/>frontend/web"] <--> API["Web service<br/>backend/app/api"]
    API <--> C["Co-pilot<br/>backend/app/copilot"]
    C <--> L["Language model<br/>GPT-OSS 120B on Groq"]
    C <--> P["Planner<br/>backend/app/planner"]
    P --> I["Influencer Intel"]
    P --> T["Trend Scout"]
    P --> G["Campaign Auditor"]
    P --> Z["Simulated prices<br/>backend/app/pricing"]
    I & T & G & Z --> F[("data/private/live<br/>and models/")]
```

| Part | Its job | What it never does |
|---|---|---|
| **Influencer Intel** | Forecasts the views of a creator's next post on a topic, with a range | Judge whether numbers are genuine |
| **Trend Scout** | Says whether a topic will have more or fewer videos in the next 6 weeks | Predict views |
| **Campaign Auditor** | Checks a creator's numbers and their fit with the brand | Accuse anyone |
| **Pricing** | Gives a simulated price for each ad type | Claim to be a real quote |
| **Planner** | Joins all four, spends the budget and settles disagreements | Talk to the manager |
| **Co-pilot** | Keeps the brief, decides when to ask, explains and compares | Change a figure |
| **Language model** | Reads messages, writes the opening and answers questions | Pick creators, set prices or write numbers |
| **Chat page** | Shows the bill, the reasons and the filters | Hold real names or channel ids |

## How each model works

| Model | Made by | Used for |
|---|---|---|
| LightGBM, for views | **Trained by us** | Views of long videos and Shorts |
| LightGBM with ridge regression | **Trained by us** | Likes and comments per 100 views |
| Text classifier on meaning vectors | **Trained by us** | Sorting videos into 49 topics |
| LightGBM with TabICL v2 | **LightGBM trained by us**, TabICL ready-made | Comparing creators with planted fakes |
| Chronos-3 | Amazon, used as downloaded | Topic forecasts |
| GPT-OSS 120B | OpenAI, run by Groq | Reading and writing messages |

### Influencer Intel: how will the next post do?

```mermaid
flowchart TD
    V["Creator's past videos<br/>up to 500 each, 5 years"] --> C["Put all views on one scale<br/>YouTube changed view counting in August 2026"]
    C --> H["Creator's history<br/>recent and long-term views, direction,<br/>spread, best and worst posts"]
    K["Real videos on the product<br/>by other creators"] --> S["The next post on this topic<br/>how well similar videos did<br/>for this creator"]
    H --> G["Two LightGBM models, averaged<br/>77 inputs"]
    S --> G
    G --> X["Views above or below<br/>the creator's usual"]
    X --> R["Forecast for a sponsored post<br/>with a low and a high"]
    E["Effect of sponsorship<br/>on this creator"] --> R
    J["80% range, set from<br/>past errors"] --> R
```

- The model does not guess views from nothing. It predicts **how far the next post will land from the creator's own usual level**, on a log scale, so small and large channels are treated alike.
- The next video does not exist yet. Up to 12 real videos on the same product, by other creators, stand in for it.
- A creator's history uses only videos that were at least 7 days old on the planning date. Videos younger than 30 days are scaled up to their expected 30-day count.
- The range is set from errors on test data, and creators whose views swing more get a wider one.
- Sponsored videos got about 10% fewer views than the same creator's normal ones in our data, so each creator has their own adjustment.
- Shorts have a separate model with the same method. The app reads its saved forecast of each creator's average over the next 5 Shorts, for 922 creators.
- Likes and comments use a creator's expected rate per 100 views.

### Trend Scout: is the topic growing?

```mermaid
flowchart LR
    A["3.8 lakh videos"] --> B["Topic sorter<br/>49 topics in 13 sectors"]
    B --> C["Each topic's share of<br/>uploads, week by week"]
    C --> D["Chronos-3 forecast<br/>next 6 weeks"]
    D --> E["Growing: over 10% up<br/>Steady<br/>Fading: about 10% down"]
    E --> F["How much money may go<br/>to related topics"]
```

We tested whether a growing topic brings more views, and it does not (rank correlation -0.01). So growth **never raises a view forecast**. It decides which related topics may be used and how much money they can get.

### Campaign Auditor: can the numbers be trusted, and do they suit the brand?

```mermaid
flowchart TD
    A["Public counts<br/>and comments"] --> R["Number rules<br/>against similar creators"]
    A --> D["Detector<br/>trained on planted fakes"]
    A --> W["Growth<br/>new views without likes"]
    A --> M["Comments<br/>near copies posted in bursts"]
    A --> X["Dislikes<br/>over 30% on a video"]
    R & D & W & M & X --> J{"Do different<br/>checks agree?"}
    J -- "no sign" --> C1["Clear"]
    J -- "one sign" --> C2["Check first"]
    J -- "two or more,<br/>one of them strong" --> C3["Hold"]
    B["Audience, language,<br/>subjects to avoid"] --> F{"Suits the brand?"}
    F -- no --> O["Left out"]
```

- We found no public list of Indian creators with proven fake numbers. So the detector learns from **8 kinds of fakes that we planted** into real creators' data. LightGBM and TabICL v2 vote equally.
- One sign alone never removes a creator. "Hold" needs different checks to agree, or two videos over the dislike limit.
- Of 1,188 creators, 1,075 are clear, 105 are "check first" and 8 are on hold.

### Prices (simulated, no machine learning)

Price = usual views x rupees per view (₹0.70 for long videos, ₹0.30 for Shorts) x niche x channel size x ad type, plus extras for seasons and for the most famous creators. The rates follow published Indian guides, which are listed in `backend/app/sources.py`.

## How the models work together

The planner turns everything into **one number for each possible booking**, then buys the best value first.

```mermaid
flowchart TD
    I["Influencer Intel<br/>expected views"] --> W
    G["Campaign Auditor<br/>trust: clear 1, check first 0.7, hold out<br/>colder audience than usual: 0.9"] --> W
    T["Trend Scout<br/>own topic 1, related growing 0.9,<br/>related steady 0.8, related fading out"] --> W
    O["Manager's goal<br/>views, likes and comments, or both"] --> W
    W["Worth of a booking<br/>= all of these multiplied"] --> V["Worth for each rupee"]
    P["Simulated price<br/>or a real quote"] --> V
    V --> S["Buy the best first, within the limits<br/>at most 40% of the budget on one creator<br/>at most 2 posts each"]
    S --> B["Bill"]
```

**An example of one booking** (made-up numbers): 2,00,000 expected views, "check first" (0.7), on a steady related topic (0.8). It counts as 2,00,000 x 0.7 x 0.8 = 1,12,000 trusted views. At ₹56,000 that is 2 trusted views for each rupee. The page still shows the full 2,00,000, because the factors only decide the order.

**How much may go to related topics:** 10% of the budget if the product's own topic is growing, 25% if it is steady and 40% if it is fading.

**When the agents disagree**

| Clash | What happens | What the manager sees |
|---|---|---|
| Great forecast, one sign to check | Counted 30% lower, half the money held back | Who it is and what to check |
| Great forecast, several signs | Kept out | Who was left out and why |
| Growing topic, doubtful numbers | Trust wins. A trend never cancels a flag | The flag stays |
| Product's own topic is fading | Most money stays, more may move to related topics | A line that says so |

**What each agent really changed.** The planner also plans without Influencer Intel, without Trend Scout and without the Campaign Auditor, and compares. That is where lines such as "Influencer Intel moved ₹4,07,000" come from.

**The three bills**

| Bill | How it is made |
|---|---|
| Best fit | The planner's own answer |
| Safer views | Only clear creators on the product's own topic, chosen by the low end of their range |
| Fewer creators | The most from 2 to 4 people |

## Where the data comes from

```mermaid
flowchart TD
    A["Our own creator list<br/>and YouTube search"] --> B["1,528 Indian creators<br/>10 niches, 60,000+ subscribers"]
    B --> C["1,188 with enough<br/>long videos to judge"]
    C --> D["YouTube Data API"]
    D --> E["3,81,172 long videos<br/>5 years"]
    D --> F["78,292 Shorts"]
    D --> G["Comments"]
    H["Return YouTube Dislike<br/>SponsorBlock"] --> K
    E & F --> I["Influencer Intel"]
    E --> T["Trend Scout"]
    E & F & G --> K["Campaign Auditor"]
```

| Source | What we took | Terms |
|---|---|---|
| [YouTube Data API](https://developers.google.com/youtube/v3) | Public titles, counts, dates, lengths and comments. Counts were read on 27 December 2026 | YouTube API terms |
| Our own creator list | A starting list of channels, exported from our own creator database | Private |
| [Return YouTube Dislike](https://returnyoutubedislike.com) | Estimated dislikes for 9,228 videos | Link back required |
| [SponsorBlock metadata](https://huggingface.co/datasets/ScriptSmith/sponsorblock-youtube-metadata-2024) | 2025 counts for 366 of our creators | CC BY 4.0 |
| [SponsorBlock segments](https://huggingface.co/datasets/labofsahil/sponsorblock-dataset) | A count of real viewers, for some videos | CC BY-NC-SA 4.0, **not for commercial use** |
| Labelled comments: Hinglish (shae2977) and DravidianCodeMix Tamil | Training for comment mood | CC BY 4.0 |
| Indian rate guides | The basis of the simulated prices | Linked in `backend/app/sources.py` |

**Recorded later than the date we test on:** view, like and subscriber counts are from December 2026, not from the day each video went up. In the tests, today's counts of older videos stand in for what was known then.

**Privacy.** The page, the saved chats and the language model see random codes only. The list that links codes to channels stays in `data/private`. `python backend/tests/test_no_private_data.py` checks everything git would publish for keys, channel ids, handles and data files.

## How we labelled the data

YouTube gives counts, titles and dates. It does not say what a channel is about, who watches it or whether its numbers can be trusted, so we added those labels ourselves. Each one says how sure you can be: a **rule** is exact, while a **model** or an **estimate** can be wrong.

**Labels on creators**

| Label | Values | How it was given | Used by |
|---|---|---|---|
| Niche | Beauty and fashion, Education and science, Entertainment and comedy, Finance and business, Food, Gaming, Health and fitness, Lifestyle and vlogs, Tech, Travel | **Model**, a text classifier (1,282 creators). The other 246 were reviewed one by one with an AI assistant | All agents and prices |
| Tier | S+, S, A, B, C | **Rule**, from subscriber count | Campaign Auditor, prices of the most famous, size filter |
| Audience | Young adults (569), families (249), professionals (137), students (113), patients (107), kids (13) | **Estimate** by a ready-made language model (Yama), from 10 recent video titles | Campaign Auditor, audience filter |
| Languages | Hindi, English, Tamil, Telugu, Malayalam, Marathi, Bengali, Kannada, Gujarati, Punjabi and others | **Rule**: spoken in at least 20% of the last 40 long videos, from YouTube's audio language | Campaign Auditor, region filter |
| Region | All India, or one of 10 regions such as Tamil Nadu, Kerala or West Bengal | **Rule**, from the main language. Hindi and English count as all India | Region filter |
| Engagement rate | Likes and comments per 100 views, for 1,173 creators | **Model**, LightGBM with ridge regression, lowered for dislikes | Planner, when the goal is likes and comments |
| Trust | Clear (1,075), check first (105), hold (8) | **Rules** that combine several checks, one of them a trained detector | Planner |

**Labels on videos, topics and comments**

| Label | Values | How it was given | Used by |
|---|---|---|---|
| Topic of a video | 49 topics in 13 sectors ([full list](docs/category_list.md)) | **Model**. It learned from 1,53,086 titles that clearly name one topic, found by keywords | Trend Scout, Influencer Intel |
| Sponsored | Yes (16,725 of 3,81,172 long videos) or no | **YouTube's own** paid-promotion mark | Influencer Intel |
| Sensitive subject | Betting, quick money, adult, alcohol tobacco and drugs, crime, politics, insults | **Rule**, clear words in the title | Campaign Auditor, subjects to avoid |
| Topic trend | Growing (5), steady (43), fading (1) | **Model** forecast by Chronos-3, then a cut-off at about 10% | Trend Scout, planner |
| Comment mood | Positive, neutral, criticism, hate, spam | **Model**, trained on 5,000 of our comments labelled by Yama and on public comments labelled by people | Campaign Auditor |

**Labels we made on purpose: planted fakes.** To teach the detector what bought numbers look like, we copied real creators and changed their numbers in 8 ways:

| Planted on | Kinds |
|---|---|
| Views | On some videos, on all recent videos, on the latest videos, on every video |
| Likes | On recent videos, on some videos |
| Subscribers | More subscribers than the channel earned |
| Views and likes together | Bought as a package, sometimes with comments |

Unchanged creators are the "real" examples, although we cannot prove that every one of them is genuine. No real creator is called fake anywhere.

**How good are the labels?** On 80 videos kept aside, the topic model agreed with labels given by an AI assistant 81% of the time, and 89% of the time on the sector. Audience and niche have no outside answer to check against, so treat them as good guesses.

## Test results

The models learned from older posts and were scored on newer ones. The main date is **28 October 2026**. Error is the mean absolute error of log views, so lower is better.

**1. Against the creator's own recent average (last 10 posts)**

| Average of the next | Our error | Recent average | Better by | Typical miss | 80% range held |
|---|---|---|---|---|---|
| 1 long video | 0.829 | 1.025 | 19% | 59% | 77% |
| 5 long videos | 0.600 | 0.672 | 11% | 41% | 79% |
| 10 long videos | 0.526 | 0.595 | 12% | 34% | 80% |
| 15 long videos | 0.492 | 0.562 | 12% | 32% | 79% |
| 1 Short | 0.883 | 1.153 | 23% | 63% | 80% |
| 5 Shorts | 0.683 | 0.821 | 17% | 57% | 78% |

"Typical miss" means that half of the forecasts were closer than this. A single video is hard to predict, so read the range and not only the middle.

**2. Against a language model's guess** (Claude Sonnet, same date, next 5 posts, 250 creators each)

| | Our error | Its error | Better by | 95% interval |
|---|---|---|---|---|
| Long videos, views | 0.555 | 0.602 | 7.8% | 0.5 to 14.6% |
| Long videos, likes and comments | 0.243 | 0.265 | 8.5% | 3.6 to 13.5% |
| Shorts, views | 0.682 | 0.714 | 4.5% | -0.8 to 9.5%, could be chance |

An earlier test with another language model (Claude Opus) and 250 other creators gave a lead of only 3% on long-video views, which could be chance.

**3. Is the 80% range right?** For single forecasts see the table above. For whole plans, rebuilt on past dates, it held 82% and 80% of the time for long videos, and 90% and 80% for Shorts. Its settings were chosen on those same dates.

**4. Our picks against the most-followed creators**, same budget, simulated prices, real later views

| Test | Result |
|---|---|
| Long videos, 10 niches, 2 dates, ₹6 and ₹10 lakh | Our picks won **30 of 40**, with 1.46 times the views (median). 17 of 20 on 28 October, 13 of 20 on 28 September |
| Shorts, same setup | Won 31 of 40, with 1.26 times the views (median) |
| The full planner with all three agents, 7 products | More views in 7 of 7, though one was nearly level. Another was won by a single viral Short, and is a tie without it |

The first two rows test the forecast and the prices only. The third includes the agents.

**Trend Scout.** On 9 past dates its error was 15% smaller than "same as the last 8 weeks". When it said growing, 84% of topics rose. When it said fading, 90% fell. The 10% cut-off was chosen on those same dates.

**Campaign Auditor.** Fakes planted into 278 creators that the detector had never seen:

| Planted fake | Caught |
|---|---|
| Bought likes | 94 to 95% |
| Bought views | 56 to 76% |
| Bought subscribers | 59% |
| Views and likes bought together, random shares | 31% |
| Views, likes and comments all bought together | 8% |
| Honest creators wrongly flagged | 1% |

Full tables and the ideas we dropped are in [`docs/notes`](docs/notes).

## Limits

- **Prices are not real.** Ask every creator for a quote before you pay. If you type the quote into the chat, the plan is redone with it.
- **Forecasts were a little too high** on the main test date, by about 9 to 14%.
- **A simple rule comes close.** The creator's recent median has about the same typical miss as our model. Our model has fewer very large misses.
- **We cannot target gender, age or city.** YouTube does not publish them for other people's channels. Audience is estimated from titles, and language stands in for region.
- **No sales forecast.** We have no sales data, so it stops at views, likes and comments.
- **Numbers bought in step get past the Auditor.** No real fakes among large Indian creators were available to test on.
- **Some settings are our judgement:** the factors 0.7, 0.8 and 0.9, the 40% limit and the list of related topics.
- **It is a snapshot.** Plans are made as of 28 December 2026 and do not refresh by themselves.
- **It is hosted for a demo, not for heavy use.** The page runs on Vercel and the backend on Railway. There are no user accounts, and it works out one plan at a time. The free Groq plan allows about two plan messages a minute.

## Folder structure

```
spend-it-right/
├── README.md
├── start.sh                    starts everything (npm start runs this)
├── .env.example                settings and keys to fill in
├── Dockerfile                  builds the hosted backend
├── deploy/                     starts the hosted backend, sends it the data
├── backend/
│   ├── requirements.txt
│   ├── app/
│   │   ├── agents/
│   │   │   ├── influencer_intel/    views forecast
│   │   │   ├── trend_scout/         topics, trends, creators for a topic
│   │   │   └── campaign_auditor/    number checks and brand fit
│   │   ├── planner/                 joins the agents, spends the budget
│   │   │   ├── planner.py           collects what the agents say
│   │   │   ├── joint.py             the rules: worth, limits, buying
│   │   │   ├── bills.py             the three bills
│   │   │   ├── evidence.py          reasons, what was given up, what could go wrong
│   │   │   └── why_not.py           "Why not this creator?"
│   │   ├── pricing/                 simulated prices
│   │   ├── copilot/                 understands, asks, explains, saves chats
│   │   │   └── providers/           one file per language model provider
│   │   ├── api/                     web service for the page
│   │   ├── sources.py               where every figure comes from
│   │   ├── names.py                 creators' public codes
│   │   └── config.py                every path, version and setting
│   └── tests/
├── frontend/web/               chat page (Next.js, TypeScript)
│   ├── app/                    page and styles
│   ├── components/             bill, answer, chat box, side panel
│   └── lib/                    calls to the web service, filters
├── models/                     trained views models, by version
├── ml/                         everything done before the app runs
│   ├── data_collection/        reading YouTube and building the creator list
│   ├── influencer_intel/       training: long videos and Shorts
│   ├── trend_scout/            topic sorter and forecasts
│   ├── campaign_auditor/       checks, detector, comments, engagement
│   ├── pricing/                building the simulated prices
│   └── evaluation/             the tests in this README
├── docs/                       system design, API, hosting, topic list, notes and test tables
└── data/                       README only in git. The data goes straight to the hosted backend
```

More detail: [system design](docs/system_design.md), [web service](docs/api.md), [hosting](docs/hosting.md), [topic list](docs/category_list.md), [training](ml/README.md), [data](data/README.md), [models](models/README.md).

## Reproduce the results

These need `data/private` with its `evaluation` folder. Run them from the project folder with the virtual environment active.

| Command | Reproduces |
|---|---|
| `python ml/evaluation/most_followed/backtest.py` | Long-video picks against the most-followed creators (the `greedy` columns are the method in use) |
| `python ml/evaluation/most_followed/backtest_shorts.py` | The same for Shorts. It also tests ₹2 lakh, so its total is out of 60 |
| `python ml/evaluation/plan_range.py` | The range for whole plans |

`backtest.py` writes a `backtest.csv` into `backend/app/pricing`. Delete it before you publish anything.

To train again, run `pip install -r ml/requirements.txt` and follow the order in [`ml/README.md`](ml/README.md). It also says which steps we reran from this folder and which we did not. The seven-product test is kept as a record only, because its past-date folders were not saved.

## Change or extend it

| To do this | Change this |
|---|---|
| Use another language model | Add a file in `backend/app/copilot/providers` and set `LLM_PROVIDER` in `.env` |
| Add another agent | Add a folder in `backend/app/agents` and connect it in `planner/planner.py` |
| Use a retrained views model | Save it as `models/influencer_intel/v2` and set `VIEWS_VERSION=v2` in `.env` |
| Plan from another date | Set `PLAN_DATE` in `.env`. The data itself does not change |
| Use the planner in code | See below, and run it from `backend/` |

```python
from app.planner import Planner
Planner().plan('sunscreen', 'Skincare', 1_000_000, ads=('segment',), goal='balanced')
```

Before sharing the project, run `python backend/tests/test_no_private_data.py`. Never share `data/private` or `.env`.
