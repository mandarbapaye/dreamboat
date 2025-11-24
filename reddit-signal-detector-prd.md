# Product Requirements Document: Reddit Signal Detector

## Overview

A command-line tool that automates product discovery research by scraping Reddit, filtering for high-signal posts, and generating structured insights to inform product hypothesis formation.

## Problem Statement

Product discovery requires analyzing user discussions to identify pain points and opportunities. Manually scanning Reddit is time-consuming and prone to missing important signals buried in noise. This tool automates the signal detection process, allowing product teams to focus their time on high-value posts and user interviews.

## Target User

Product managers, founders, and product strategists conducting early-stage product discovery and competitive research across multiple product ideas.

## Success Metrics

- **Time saved:** Reduce manual Reddit research from 2-3 hours to 30 minutes of review time
- **Signal quality:** 70%+ of flagged posts are actually useful for hypothesis generation
- **Coverage:** Identifies 80%+ of high-signal posts that manual review would catch
- **Reusability:** Tool can be applied to different product domains without code changes

---

## Core Features

### 1. Intelligent Subreddit Suggestion

**Input:** Product idea description (free text)

**Behavior:**
- User provides a brief description of their product idea (e.g., "A read-it-later app competitor to Pocket")
- Tool uses LLM to suggest 5-10 relevant subreddits based on:
  - Direct product category relevance (e.g., r/Pocket, r/apps)
  - Adjacent problem spaces (e.g., r/productivity, r/PKMS)
  - Target user communities (e.g., r/getdisciplined, r/software)
- Returns suggested subreddits with brief rationale for each
- User can accept suggestions, modify list, or add custom subreddits

**Output Example:**
```
Based on "read-it-later app competitor":

Suggested Subreddits:
✓ r/productivity - Users discuss workflow tools and reading habits
✓ r/Pocket - Direct competitor user base
✓ r/apps - General app discovery and alternatives discussions
✓ r/PKMS - Personal knowledge management users (power users)
✓ r/software - Software recommendation threads
✓ r/getdisciplined - Users managing information overload
✓ r/Bear - Note-taking app users (adjacent behavior)

Accept all? (y/n) or customize:
```

### 2. Configurable Search Parameters

**User configures:**

- **Target subreddits** (from suggestions or manual input)
  - Format: List of subreddit names
  
- **Search queries** (list of strings)
  - Example: ["Pocket alternative", "read later app", "article saving tool", "reading backlog problem"]
  - Tool should suggest initial queries based on product idea
  
- **Time window**
  - Options: 1 month, 3 months, 6 months, 1 year, all time
  - Default: 6 months (balances recency with volume)
  
- **Minimum engagement threshold**
  - Posts with at least X upvotes OR Y comments
  - Default: 5 upvotes or 3 comments
  - Rationale: Filters out dead threads while keeping niche discussions

### 3. LLM-Powered Signal Detection

**Classification Criteria:**

For each Reddit post/comment, the LLM evaluates:

**High Signal Indicators:**
- ✅ Describes specific workflow, use case, or context
- ✅ Mentions tool-switching behavior ("I moved from X to Y because...")
- ✅ Contains concrete details (numbers, frequency, specific scenarios)
- ✅ Reveals underlying needs beyond stated feature requests
- ✅ Shows genuine frustration or pain (not just casual complaints)
- ✅ Describes workarounds or hacks users have built
- ✅ Includes comparisons between multiple tools

**Low Signal Indicators:**
- ❌ Generic complaints without context ("this app sucks")
- ❌ Feature requests without explaining the underlying problem
- ❌ One-word responses, memes, or off-topic content
- ❌ Pure promotional content or spam
- ❌ Duplicate complaints with no new information

**LLM Classification Prompt:**

```
You are analyzing Reddit posts for product discovery research.

Product Context: {product_idea}

Post Content:
Title: {title}
Body: {body}
Subreddit: {subreddit}
Upvotes: {score}
Comments: {num_comments}

Analyze this post and provide:

1. Signal Score: HIGH / MEDIUM / LOW
   - HIGH: Contains actionable insights about user problems, workflows, or needs
   - MEDIUM: Relevant but lacks depth or specificity
   - LOW: Generic, off-topic, or provides no useful insight

2. Signal Reasoning: (2-3 sentences explaining the score)

3. Key Insights: (bullet points of specific takeaways, or "None" if LOW signal)

4. Relevant Quotes: (direct quotes that support insights, or "None" if LOW signal)

5. Underlying User Need: (one sentence describing the core need, or "Not applicable" if LOW signal)

6. Workflow/Context: (describe user's situation if mentioned, or "Not provided")

7. Tool Mentions: (list any competing tools or alternatives mentioned, or "None")

Output as JSON:
{
  "signal_score": "HIGH|MEDIUM|LOW",
  "reasoning": "string",
  "key_insights": ["string"],
  "quotes": ["string"],
  "underlying_need": "string",
  "workflow_context": "string",
  "tool_mentions": ["string"]
}
```

**Processing Logic:**
- Analyze post title and body together
- For threads with many comments, sample top 5-10 comments for additional insights
- Flag posts where comments reveal more insight than the original post
- Deduplicate similar complaints across threads

### 4. Structured Output Report

**Format:** Markdown file

**Structure:**

```markdown
# Reddit Signal Report: [Product Idea]
Generated: [timestamp]

## Executive Summary
- Subreddits analyzed: [count]
- Posts analyzed: [total]
- High-signal posts: [count] ([percentage]%)
- Medium-signal posts: [count] ([percentage]%)
- Key themes identified: [count]

## Top Themes

### Theme 1: [Name]
**Prevalence:** Mentioned in X posts

**Description:** [2-3 sentence summary]

**Supporting Evidence:**
- "[Quote from post]" - [link]
- "[Quote from post]" - [link]

**User Need:** [Underlying need revealed]

---

### Theme 2: [Name]
[Same structure]

---

## High-Signal Posts

### Post 1: [Title]
**Link:** [Reddit URL]
**Subreddit:** r/[name]
**Score:** [upvotes] upvotes, [comments] comments
**Signal Reasoning:** [Why this is high signal]

**Key Insights:**
- [Bullet point]
- [Bullet point]

**Notable Quotes:**
> "[Direct quote from post]"

**User Context:** [Workflow/situation described]

**Tools Mentioned:** [List if any]

---

[Repeat for each high-signal post]

---

## Medium-Signal Posts (Summary)

[Brief list with links, less detail than high-signal]

---

## Patterns & Hypotheses

### Validated Patterns
1. [Pattern observed across multiple posts]
2. [Pattern observed across multiple posts]

### Hypotheses to Test in User Interviews
1. [Hypothesis based on Reddit insights]
   - **Test with:** [Suggested interview question]
2. [Hypothesis based on Reddit insights]
   - **Test with:** [Suggested interview question]

### Opportunity Areas
1. [Potential product opportunity]
   - **Evidence:** [Summary of supporting posts]
   - **Risk:** [Potential concerns or limitations]

### Questions for User Research
- [Question to validate findings]
- [Question to explore gaps]

---

## Tool Comparison Matrix

| Tool | Mentions | Sentiment | Key Complaints | Reasons for Switching |
|------|----------|-----------|----------------|----------------------|
| [Tool] | X | Positive/Negative/Mixed | [Summary] | [Summary] |

---

## Appendix: All Analyzed Posts

[Complete list with links for reference]

```
---

## Edge Cases & Error Handling

### Edge Cases

1. **No high-signal posts found**
   - Report should still generate with summary
   - Suggest broader search queries or different subreddits

2. **Reddit API rate limiting**
   - Implement exponential backoff
   - Display progress to user
   - Save partial results

3. **LLM API failures**
   - Retry failed requests (max 3 attempts)
   - Skip posts that consistently fail
   - Log errors for debugging

4. **Duplicate posts across subreddits**
   - Detect duplicates by content similarity
   - Include only once in report, note cross-posting

5. **Very large threads (1000+ comments)**
   - Sample top comments only (by score)
   - Don't analyze entire thread (cost/time prohibitive)

6. **Subreddit doesn't exist or is private**
   - Validate subreddit names before scraping
   - Warn user and skip invalid subreddits

### Error Messages

- Clear, actionable error messages
- Suggest fixes for common issues (missing API keys, invalid config)
- Log detailed errors to file for debugging

---

## Acceptance Criteria

**Must Have (V1):**
- ✅ Suggests relevant subreddits based on product idea
- ✅ Scrapes Reddit using provided parameters
- ✅ Classifies posts as HIGH/MEDIUM/LOW signal using LLM
- ✅ Generates structured markdown report with all required sections
- ✅ Handles API rate limits gracefully
- ✅ Completes analysis of 100 posts in under 10 minutes
- ✅ Costs less than $10 in API fees for typical analysis (500 posts)

**Should Have (V1):**
- ✅ Deduplicates similar posts
- ✅ Suggests initial search queries based on product idea
- ✅ Provides progress updates during execution
- ✅ Saves results incrementally (resume if interrupted)
- ✅ Export to CSV/JSON formats

---

## Success Definition

This tool is successful if:
1. It reduces manual research time by 60%+ while maintaining insight quality
2. Product managers use it for multiple product discovery exercises
3. 70%+ of identified high-signal posts are actually useful in user interviews
4. The tool is reusable across different product domains without modification

The tool has failed if:
- It flags too many false positives (user trust erodes)
- It misses obvious high-signal posts (defeats the purpose)
- It costs more in time/money than manual research
- Users abandon it after first use

---

## Appendix: Example Usage

**Scenario:** Exploring a Pocket competitor

```bash
python main.py --product "read-it-later app competitor to Pocket"
```

**Output (Console):**
```
🔍 Analyzing product idea: "read-it-later app competitor to Pocket"

📍 Suggested Subreddits:
  1. r/productivity
  2. r/Pocket
  3. r/apps
  4. r/PKMS
  5. r/software

Accept suggestions? (y/n): y

🔎 Suggested Search Queries:
  1. "Pocket alternative"
  2. "read later app"
  3. "article saving"
  4. "reading backlog"

Accept suggestions? (y/n): y

⚙️ Configuration:
  - Subreddits: 5
  - Queries: 4
  - Time window: 6 months
  - Min engagement: 5 upvotes or 3 comments

🚀 Starting analysis...

[====================] 100% (247 posts analyzed)

✅ Analysis complete!

📊 Results:
  - High-signal posts: 34 (13.8%)
  - Medium-signal posts: 89 (36.0%)
  - Low-signal posts: 124 (50.2%)
  - Top themes: 5

📄 Report saved to: reddit_signal_report_20250523.md

💰 API Cost: ~$4.23
```

**Generated Report:** See OUTPUT section for detailed structure.

---

