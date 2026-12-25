# Niche Finder

A web app that interviews you in chat about your work experience, then suggests a niche for a part-time business.

**Live:** https://niche-finder-one-dusky.vercel.app

## What it does

1. Asks about 15 questions, one at a time, in Hinglish, English or Hindi.
2. Suggests 3 niches and scores each one on four points: you enjoy it, you are good at it, people need it, people pay for it.
3. Builds a plan: who to help, an offer ladder, a 30/60/90 day roadmap, and outlines for a first meeting and a webinar.
4. Lets you download the result as a PDF, a PowerPoint deck and an Excel workbook.

The questions and the report are written by an AI model, so read them as suggestions, not as business advice.

## How it is built

| Part | What it uses |
|---|---|
| Front end | HTML, CSS and plain JavaScript (`public/`) |
| Server | Two Node.js functions (`api/chat.js`, `api/report.js`), hosted on Vercel |
| AI | Google Gemini API, called only from the server so the key never reaches the browser |
| Files | PptxGenJS and xlsx-js-style, in the browser |
| Database (optional) | Supabase, to save finished sessions (`db/schema.sql`) |

## Run it on your computer

You need Node.js 18 or newer. There is nothing to install.

**Test mode, no API key needed.** The answers are fixed sample text:

```powershell
# Windows PowerShell
$env:MOCK = "1"; node server.js
```

```bash
# macOS or Linux
MOCK=1 node server.js
```

Then open http://localhost:3000.

**With real AI answers:** set `GEMINI_API_KEY` in your terminal the same way and start the server without `MOCK`. The other settings are listed in `.env.example`.
