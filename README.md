# Reddit Signal Detector

A command-line tool that automates product discovery research by scraping Reddit, filtering for high-signal posts, and generating structured insights to inform product hypothesis formation.

## Overview

Product discovery requires analyzing user discussions to identify pain points and opportunities. Manually scanning Reddit is time-consuming and prone to missing important signals. This tool:

- 🎯 Suggests relevant subreddits based on your product idea
- 🔍 Scrapes Reddit for high-engagement posts
- 🤖 Uses Claude AI to classify posts by signal quality
- 📊 Generates structured markdown reports with insights
- 💡 Identifies themes, patterns, and testable hypotheses

## Features

- **Intelligent Subreddit Suggestion**: AI-powered suggestions based on your product idea
- **LLM-Powered Signal Detection**: Classifies posts as HIGH/MEDIUM/LOW signal
- **Structured Reports**: Markdown reports with themes, insights, and hypotheses
- **Tool Comparison Analysis**: Identifies competing tools and user sentiment
- **Cost Tracking**: Estimates API costs for transparency
- **Progress Tracking**: Real-time progress bars for all operations

## Installation

### Prerequisites

- Python 3.10 or higher
- Reddit API credentials
- Anthropic Claude API key

### Setup Steps

1. **Clone or navigate to the project directory**

```bash
cd /path/to/reddit-signal-detector
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Set up Reddit API credentials**

You need to create a Reddit application to get API credentials:

#### Step-by-Step Reddit API Setup:

1. Go to https://www.reddit.com/prefs/apps
2. Log in with your Reddit account
3. Scroll down and click "create another app..." or "create app"
4. Fill in the form:
   - **Name**: `Reddit Signal Detector` (or any name you prefer)
   - **App type**: Select "script"
   - **Description**: (optional) "Product discovery research tool"
   - **About URL**: (optional, can leave blank)
   - **Redirect URI**: `http://localhost:8080` (required, but not used)
5. Click "create app"
6. You'll see your new app listed. Note down:
   - **client_id**: The string under "personal use script" (looks like: `a1b2c3d4e5f6g7`)
   - **client_secret**: The string labeled "secret" (looks like: `x1y2z3a4b5c6d7e8f9g0`)

#### Reddit User Agent:

Create a user agent string in this format:
```
RedditSignalDetector/1.0 by YourRedditUsername
```
Replace `YourRedditUsername` with your actual Reddit username.

4. **Set up Anthropic Claude API key**

1. Go to https://console.anthropic.com/
2. Sign up or log in to your account
3. Navigate to "API Keys" section
4. Click "Create Key"
5. Copy your API key (starts with `sk-ant-...`)

5. **Create your .env file**

Copy the example environment file and fill in your credentials:

```bash
cp .env.example .env
```

Edit `.env` with your favorite text editor and add your credentials:

```env
# Reddit API Credentials
REDDIT_CLIENT_ID=your_client_id_here
REDDIT_CLIENT_SECRET=your_client_secret_here
REDDIT_USER_AGENT=RedditSignalDetector/1.0 by YourRedditUsername

# Anthropic Claude API
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Optional: Configuration (defaults shown)
CLAUDE_MODEL=claude-3-5-sonnet-20241022
MIN_UPVOTES=5
MIN_COMMENTS=3
TIME_WINDOW=6months
MAX_RETRIES=3
```

## Usage

### Basic Usage

Run the tool with a product idea:

```bash
python main.py --product "A read-it-later app competitor to Pocket"
```

The tool will:
1. Suggest relevant subreddits (you can accept or customize)
2. Suggest search queries (you can accept or customize)
3. Scrape Reddit for matching posts
4. Analyze posts with Claude AI
5. Generate a detailed markdown report

### Command-Line Options

```bash
python main.py [OPTIONS]
```

**Options:**
- `--product, -p TEXT`: Product idea description (required, or will prompt)
- `--limit, -l INTEGER`: Max posts per query (default: 50)
- `--output, -o PATH`: Output file path (default: auto-generated)

### Examples

**Example 1: Basic usage**
```bash
python main.py --product "Project management tool for remote teams"
```

**Example 2: Custom limit and output**
```bash
python main.py \
  --product "Note-taking app with AI features" \
  --limit 100 \
  --output my_research.md
```

**Example 3: Interactive mode**
```bash
python main.py
# Will prompt for product idea and guide you through the process
```

## Output

The tool generates a comprehensive markdown report with:

### Report Sections

1. **Executive Summary**
   - Total posts analyzed
   - Signal quality breakdown
   - Estimated API cost

2. **Top Themes**
   - Common patterns across posts
   - Supporting evidence with quotes
   - Underlying user needs

3. **High-Signal Posts**
   - Detailed analysis of each post
   - Key insights and quotes
   - Tool mentions and user context

4. **Medium-Signal Posts**
   - Summary list with links

5. **Patterns & Hypotheses**
   - Validated patterns
   - Testable hypotheses
   - Suggested interview questions
   - Opportunity areas

6. **Tool Comparison Matrix**
   - Competing tools mentioned
   - User sentiment analysis
   - Reasons for switching

7. **Appendix**
   - Complete list of analyzed posts

### Sample Report Output

```markdown
# Reddit Signal Report: Read-it-later app competitor to Pocket
Generated: 2025-01-23 14:32:15

## Executive Summary
- Subreddits analyzed: 5
- Posts analyzed: 247
- High-signal posts: 34 (13.8%)
- Medium-signal posts: 89 (36.0%)
- Key themes identified: 5
- Estimated API cost: $4.23

## Top Themes

### 1. Offline Access Frustration
**Prevalence:** Mentioned in 12 posts

**Description:** Users frequently express frustration with unreliable offline access...

[... rest of report]
```

## Understanding Signal Quality

### High Signal (13-20% typical)
Posts that contain:
- Specific workflow or use case descriptions
- Tool-switching behavior with reasoning
- Concrete details and numbers
- Underlying needs beyond feature requests
- Genuine frustration with specific context

### Medium Signal (30-40% typical)
Posts that are:
- Relevant but lack depth
- General complaints without context
- Feature requests without problem explanation

### Low Signal (40-50% typical)
Posts that are:
- Generic or off-topic
- One-word responses or memes
- Spam or promotional content

## Cost Estimation

Typical costs for a standard analysis:

- **100 posts**: ~$2-3
- **250 posts**: ~$4-6
- **500 posts**: ~$8-12

Costs depend on:
- Number of posts analyzed
- Post length and comments
- Claude model used (default: claude-3-5-sonnet)

## Configuration

### Environment Variables

All configuration is done via the `.env` file:

| Variable | Description | Default |
|----------|-------------|---------|
| `REDDIT_CLIENT_ID` | Reddit API client ID | Required |
| `REDDIT_CLIENT_SECRET` | Reddit API secret | Required |
| `REDDIT_USER_AGENT` | Reddit API user agent | Required |
| `ANTHROPIC_API_KEY` | Claude API key | Required |
| `CLAUDE_MODEL` | Claude model to use | `claude-3-5-sonnet-20241022` |
| `MIN_UPVOTES` | Minimum upvotes threshold | `5` |
| `MIN_COMMENTS` | Minimum comments threshold | `3` |
| `TIME_WINDOW` | Search time window | `6months` |
| `MAX_RETRIES` | Max API retry attempts | `3` |

### Time Windows

Valid time window options:
- `hour` - Last hour
- `day` - Last 24 hours
- `week` - Last week
- `month` - Last month
- `6months` - Last 6 months (default)
- `year` - Last year
- `all` - All time

## Troubleshooting

### "Missing Reddit API credentials"

Make sure your `.env` file exists and contains valid Reddit credentials. See the Reddit API Setup section above.

### "Missing Anthropic API key"

Ensure `ANTHROPIC_API_KEY` is set in your `.env` file with a valid key from console.anthropic.com.

### "Subreddit not accessible"

Some subreddits are private or don't exist. The tool will warn you and skip them automatically.

### "Rate limiting errors"

Reddit and Claude APIs have rate limits. The tool implements exponential backoff, but if you hit limits:
- Reduce the `--limit` parameter
- Wait a few minutes before retrying
- Check your API quotas

### "No high-signal posts found"

This can happen if:
- Your search queries are too specific
- The subreddits don't discuss this topic
- The time window is too narrow

Try:
- Broadening your search queries
- Adding more subreddits
- Increasing the time window in `.env`

## Development

### Project Structure

```
reddit-signal-detector/
├── main.py                  # CLI entry point
├── config.py                # Configuration management
├── models.py                # Data models
├── reddit_scraper.py        # Reddit API integration
├── claude_client.py         # Claude API integration
├── prompts.py               # LLM prompt templates
├── analyzer.py              # Signal analysis logic
├── report_generator.py      # Report generation
├── requirements.txt         # Python dependencies
├── .env.example             # Environment template
├── .gitignore              # Git ignore rules
└── README.md               # This file
```

### Logging

Logs are written to `reddit_signal_detector.log` in the current directory. Check this file for detailed debugging information.

## License

This project is provided as-is for product discovery research purposes.

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review the log file (`reddit_signal_detector.log`)
3. Ensure all API credentials are valid and have sufficient quota

## Success Metrics

This tool is successful if:
- ✅ Reduces manual research time by 60%+ while maintaining insight quality
- ✅ 70%+ of identified high-signal posts are actually useful in user interviews
- ✅ Tool is reusable across different product domains without modification
- ✅ Costs less than $10 in API fees for typical analysis (500 posts)

## Next Steps After Running

1. **Review the Report**: Focus on high-signal posts and themes
2. **Design User Interviews**: Use the hypotheses as a starting point
3. **Explore Opportunities**: Investigate the opportunity areas identified
4. **Validate Findings**: Use the research questions in user interviews
5. **Iterate**: Run the tool on different product ideas or adjacent spaces
