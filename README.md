# AI Job Helper

A Chrome extension that speeds up job applications by autofilling forms with your saved profile, attaching your resume in one click, tailoring your resume to a job description using AI, and tracking the jobs you've applied to.

![AI Job Helper](images/icon128.png)

## Features

- **Profile autofill** — save your name, email, phone, salary, and location once; click **Fill This Page** on any job application to drop them into the form
- **Resume auto-attach** — upload your `.docx` resume once; the extension attaches it to file inputs on job pages automatically when you autofill
- **AI tailoring** — paste a job description and the extension rewrites your resume to match, using one of five providers:
  - 🆓 **Free** — built-in local analysis (no API key, runs entirely in your browser)
  - ⚡ **Groq** — Llama 3 (free API key)
  - 🔷 **Google Gemini Flash** (free API key)
  - 🤖 **OpenAI GPT**
  - 🟣 **Anthropic Claude**
- **Job tracker** — log companies, roles, links, and application statuses (Applied / Interview / Offer / Rejected)

## Install

The extension isn't on the Chrome Web Store yet, so you install it manually from this repo:

1. **Clone or download** this repository:
   ```bash
   git clone https://github.com/24f2005274-oss/resume-genius.git
   ```
2. Open Chrome and go to **`chrome://extensions`**
3. Toggle **Developer mode** on (top-right)
4. Click **Load unpacked** and select the cloned `resume-genius` folder
5. The robot icon appears in your toolbar — click it to open the extension window

## Usage

### 1. Set up your profile (one time)
Open the extension → **Profile** tab → fill in your name, email, phone, salary expectation, and location → **Save Profile**.

### 2. Upload your resume (one time)
Switch to the **AI Tailor** tab → drag your `.docx` resume into the upload box (or click to browse). The extension:
- saves the file so it can be auto-attached to job application forms
- extracts the plain text so AI providers can read it

> **Note:** Only `.docx` is supported (not `.pdf` or `.doc`). Max 7 MB.

### 3. Apply to a job
On any job-application page:
1. Click the extension icon to open it
2. Click **⚡ Fill This Page** on the Profile tab
3. The extension fills matching fields and attaches your resume if a file input is present

### 4. Tailor your resume to a specific role
In the **AI Tailor** tab:
1. Confirm your resume text is loaded (auto-filled after upload, or paste manually)
2. Paste the **Job Description**
3. Pick an **AI Provider**:
   - **Free** needs no setup — gives keyword + verb-strength tips
   - For Groq / Gemini / OpenAI / Claude, paste your API key into the **API Key** field and click **Save**
4. Click **✨ Tailor My Resume** — the rewritten resume appears below; click **📋 Copy** to copy it

### 5. Track applications
The **Tracker** tab logs jobs you've applied to. Add company, role, link, and current status; statuses are color-coded.

## Getting API keys (free tiers)

| Provider | Where | Free tier? |
|----------|-------|------------|
| Groq | https://console.groq.com | Yes, generous |
| Google Gemini | https://aistudio.google.com | Yes |
| OpenAI | https://platform.openai.com | Paid |
| Anthropic Claude | https://console.anthropic.com | Paid |

Keys are stored in `chrome.storage.local` on **your machine only** — they never leave your browser except to call the provider you selected.

## Privacy

- All data (profile, resume, API keys, job tracker entries) lives in `chrome.storage.local` in your Chrome profile
- Nothing is sent to any server except the AI provider you explicitly select when you click *Tailor My Resume*
- The Free provider runs 100% in your browser — no network calls at all
- This extension has no analytics, telemetry, or backend account system

## Troubleshooting

**The extension window closes when I pick a CV file (Linux)**
Fixed in the latest version — the window now opens as `type: 'normal'` instead of `'popup'` so it survives focus loss when the OS file picker opens. Reload the extension at `chrome://extensions`.

**Claude API returns a CORS error**
The extension sends `anthropic-dangerous-direct-browser-access: true` so user-provided keys work from the browser. If you still see CORS errors, make sure you reloaded the extension after the latest pull.

**"Fill This Page" does nothing**
The active tab must be a real web page (not `chrome://...` or a new-tab page). Try refreshing the job application page once, then click the extension's autofill button.

**Resume text wasn't extracted**
Some `.docx` files use compression features that aren't fully supported. The file is still saved for autofill — just paste the resume text manually into the **Your Resume Text** box.

## Project structure

```
resume-genius/
├── manifest.json          # MV3 manifest
├── background.js          # Service worker — opens the extension window
├── popup.html / .css / .js  # Main UI
├── scripts/content.js     # Injected into job pages for autofill
├── images/                # Icons (16/24/32/48/64/128 px)
└── backend/               # Optional FastAPI backend (not required for the extension)
```

The extension itself is fully client-side — the `backend/` folder is a separate FastAPI app and is not needed to use the extension.

## Tech

- Manifest V3 Chrome extension
- Vanilla JS + jQuery (jQuery used by the content script for DOM walking)
- `.docx` parsing done in-browser by reading the ZIP central directory and decompressing `word/document.xml` with the native `DecompressionStream` API

## License

MIT
