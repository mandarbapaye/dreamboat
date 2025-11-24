# Quick Start Guide

Get up and running with Reddit Signal Detector in 5 minutes.

## 1. Install Dependencies

```bash
pip install -r requirements.txt
```

## 2. Get Reddit API Credentials

1. Visit: https://www.reddit.com/prefs/apps
2. Click "create another app"
3. Fill in:
   - Name: `Reddit Signal Detector`
   - Type: Select "script"
   - Redirect URI: `http://localhost:8080`
4. Click "create app"
5. Save your **client_id** (under "personal use script") and **client_secret**

## 3. Get Claude API Key

1. Visit: https://console.anthropic.com/
2. Sign up or log in
3. Go to "API Keys" and create a new key
4. Copy your API key (starts with `sk-ant-...`)

## 4. Create .env File

```bash
cp .env.example .env
```

Edit `.env` and add your credentials:

```env
REDDIT_CLIENT_ID=your_client_id_here
REDDIT_CLIENT_SECRET=your_client_secret_here
REDDIT_USER_AGENT=RedditSignalDetector/1.0 by YourRedditUsername
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

## 5. Run Your First Analysis

```bash
python main.py --product "your product idea here"
```

Example:
```bash
python main.py --product "A note-taking app with AI features"
```

## 6. Review Your Report

The tool will:
1. Suggest subreddits (accept or customize)
2. Suggest search queries (accept or customize)
3. Scrape and analyze Reddit posts
4. Generate a markdown report in the `reports/` directory

Check `reports/reddit_signal_report_*.md` for your results!

## What to Expect

- **Time**: 5-10 minutes for ~100 posts
- **Cost**: ~$2-5 in API fees
- **Output**: Comprehensive markdown report with insights, themes, and hypotheses

## Next Steps

Read the full [README.md](README.md) for:
- Detailed configuration options
- Understanding signal quality
- Troubleshooting tips
- Cost optimization strategies
