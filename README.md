# SamacharX — AI News Pipeline with Human Review

SamacharX collects tech news, rewrites each story into a short, readable summary with an LLM, lets a human approve or reject every summary from Telegram, and publishes the approved ones to WhatsApp.

Nothing AI-generated is published without a person approving it first.

![Architecture](AiUpdates_Architecture.png)

## How it works

The pipeline has four stages. They share one SQLite database, and each article's `status` column records where it is in the pipeline, so every stage can run on its own and pick up exactly the work waiting for it.

| Stage | File | Reads status | Writes status |
|---|---|---|---|
| **Ingestion**: fetch the TechCrunch RSS feed and store new articles (duplicate URLs are skipped) | `ingestion.py` | — | `0` new |
| **Processing**: download the full article text with Trafilatura, then ask a Groq-hosted LLM for a ≤25-word title and ≤50-word summary as JSON | `processor.py` | `0` | `1` summarized |
| **Review**: a Telegram bot sends each summary as a card with ✅ Approve / ❌ Reject buttons | `bot.py` | `1` | `2` approved / `-1` rejected |
| **Publishing**: send approved summaries through the WhatsApp Cloud API | `publisher.py` | `2` | `3` published / `4` failed |

### Status codes

| Code | Meaning |
|---|---|
| `0` | Ingested, waiting for the LLM |
| `1` | Summarized, waiting for human review |
| `2` | Approved, waiting to be published |
| `-1` | Rejected by the reviewer |
| `3` | Published to WhatsApp |
| `4` | Publishing failed |

## Project structure

```
├── ingestion.py      # RSS feed → database (status 0)
├── processor.py      # full-text extraction + LLM rewrite (status 0 → 1)
├── bot.py            # Telegram review bot (status 1 → 2 / -1)
├── publisher.py      # WhatsApp Cloud API publisher (status 2 → 3 / 4)
├── database.py       # ArticleDB: SQLite access layer
├── utils.py          # Trafilatura fetch + LLM JSON parsing
├── main.py           # runs ingestion and processing in one go
├── requirements.txt
└── .env.example      # required environment variables
```

## Setup

1. **Install dependencies** (Python 3.10+):
   ```bash
   python -m venv myenv
   source myenv/bin/activate
   pip install -r requirements.txt
   ```

2. **Configure secrets**: copy `.env.example` to `.env` and fill in:

   | Variable | Where to get it |
   |---|---|
   | `GROQ_API_KEY` | [console.groq.com](https://console.groq.com) |
   | `TELEGRAM_BOT_TOKEN` | Create a bot with [@BotFather](https://t.me/BotFather) |
   | `TELEGRAM_ADMIN_ID` | Your Telegram user ID, from [@userinfobot](https://t.me/userinfobot) |
   | `WHATSAPP_TOKEN`, `WHATSAPP_PHONE_ID` | Meta for Developers → WhatsApp → API Setup |
   | `MY_PHONE_NUMBER` | Recipient number, verified in the Meta dashboard (test mode) |
| `GROQ_MODEL` *(optional)* | Groq model to use; defaults to `openai/gpt-oss-120b` |

   `.env` is git-ignored, so keys never end up in the repository.

## Usage

```bash
python main.py        # 1–2. ingest new articles and summarize them
python bot.py         # 3. start the review bot, then send /review in Telegram
python publisher.py   # 4. publish everything you approved
```

In Telegram, `/start` checks that the bot is running and `/review` shows the next summary waiting for review. After each Approve or Reject, the next card appears automatically.

## Design decisions

- **Status-driven stages.** Each stage only reads the status it owns, so stages are decoupled: a crash in publishing never loses processed summaries, and any stage can be re-run safely.
- **Human-in-the-loop.** LLM output is never published directly; the Telegram review step is the quality gate.
- **Full-text grounding.** RSS descriptions are short, so the processor fetches the full article with Trafilatura and gives the LLM the real content, which reduces made-up details.
- **Rate-limit friendly and retry-safe.** The processor pauses between LLM calls to stay within Groq's free-tier limits, and an article whose LLM call fails stays at status `0`, so the next run retries it instead of the whole batch stopping.
- **Idempotent ingestion.** Article URLs are `UNIQUE` in the database, so re-running ingestion never creates duplicates.

## Tech stack

Python · SQLite · feedparser · Trafilatura · LangChain + Groq · python-telegram-bot · WhatsApp Cloud API
