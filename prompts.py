"""LLM prompt templates for Reddit Signal Detector."""


def get_subreddit_suggestion_prompt(product_idea: str) -> str:
    """Generate prompt for suggesting relevant subreddits."""
    return f"""You are helping with product discovery research. Based on the product idea below, suggest 5-10 relevant subreddits to analyze.

Product Idea: {product_idea}

Consider:
- Direct product category subreddits (specific tools, competitors)
- Adjacent problem space subreddits (productivity, workflows)
- Target user community subreddits (user personas)
- Technology/platform subreddits if relevant

For each subreddit, provide:
1. Subreddit name (without r/ prefix)
2. Brief rationale (one sentence explaining why it's relevant)

Return your response as a JSON array with this structure:
[
  {{"subreddit": "productivity", "rationale": "Users discuss workflow tools and reading habits"}},
  {{"subreddit": "apps", "rationale": "General app discovery and alternatives discussions"}}
]

Only return the JSON array, no additional text."""


def get_search_query_suggestion_prompt(product_idea: str) -> str:
    """Generate prompt for suggesting search queries."""
    return f"""You are helping with product discovery research. Based on the product idea below, suggest 4-6 effective search queries to find relevant Reddit discussions.

Product Idea: {product_idea}

The queries should help find:
- Users discussing alternatives to existing solutions
- Pain points and problems in this space
- Workflow and use case discussions
- Tool comparisons and switching behavior

Return your response as a JSON array of search query strings:
["query 1", "query 2", "query 3"]

Only return the JSON array, no additional text."""


def get_signal_analysis_prompt(product_idea: str, post_title: str, post_body: str,
                                subreddit: str, score: int, num_comments: int,
                                top_comments: list[str]) -> str:
    """Generate prompt for analyzing post signal quality."""
    comments_section = ""
    if top_comments:
        comments_text = "\n\n".join([f"Comment: {c[:500]}" for c in top_comments[:3]])
        comments_section = f"\n\nTop Comments:\n{comments_text}"

    return f"""You are analyzing Reddit posts for product discovery research.

Product Context: {product_idea}

Post Content:
Title: {post_title}
Body: {post_body[:2000]}
Subreddit: r/{subreddit}
Upvotes: {score}
Comments: {num_comments}{comments_section}

Analyze this post and provide:

1. Signal Score: HIGH / MEDIUM / LOW
   - HIGH: Contains actionable insights about user problems, workflows, or needs. Specific details, concrete use cases, tool-switching behavior, or reveals underlying needs.
   - MEDIUM: Relevant to the product space but lacks depth or specificity. Some useful context but not highly actionable.
   - LOW: Generic, off-topic, spam, or provides no useful insight for product discovery.

2. Signal Reasoning: 2-3 sentences explaining why you gave this score.

3. Key Insights: Specific takeaways about user needs, pain points, or workflows. Leave empty array if LOW signal.

4. Relevant Quotes: Direct quotes from the post that support your insights. Leave empty array if LOW signal.

5. Underlying User Need: One sentence describing the core need this post reveals. Say "Not applicable" if LOW signal.

6. Workflow/Context: Describe the user's situation, workflow, or context if mentioned. Say "Not provided" if none.

7. Tool Mentions: List any competing tools, alternatives, or products mentioned. Leave empty array if none.

Return your analysis as a JSON object with this exact structure:
{{
  "signal_score": "HIGH|MEDIUM|LOW",
  "reasoning": "string",
  "key_insights": ["string"],
  "quotes": ["string"],
  "underlying_need": "string",
  "workflow_context": "string",
  "tool_mentions": ["string"]
}}

Only return the JSON object, no additional text."""


def get_theme_extraction_prompt(product_idea: str, high_signal_posts: list[dict]) -> str:
    """Generate prompt for extracting common themes from analyzed posts."""
    posts_summary = "\n\n".join([
        f"Post {i+1}:\n"
        f"Title: {post['title']}\n"
        f"Key Insights: {', '.join(post['insights'][:3])}\n"
        f"Underlying Need: {post['need']}"
        for i, post in enumerate(high_signal_posts[:20])  # Limit to top 20 for context
    ])

    return f"""You are analyzing Reddit posts for product discovery research.

Product Context: {product_idea}

Below are summaries of high-signal posts that have been identified:

{posts_summary}

Analyze these posts and identify 3-7 major themes or patterns that emerge across multiple posts.

For each theme, provide:
1. Theme name (concise, 2-5 words)
2. Description (2-3 sentences explaining the theme)
3. Underlying user need (one sentence)

Return your response as a JSON array with this structure:
[
  {{
    "name": "Theme name",
    "description": "Description of the theme...",
    "underlying_need": "Core user need..."
  }}
]

Only return the JSON array, no additional text."""


def get_hypothesis_generation_prompt(product_idea: str, themes: list[dict],
                                      insights: list[str]) -> str:
    """Generate prompt for creating hypotheses from insights."""
    themes_text = "\n".join([f"- {t['name']}: {t['description']}" for t in themes])
    insights_text = "\n".join([f"- {insight}" for insight in insights[:15]])

    return f"""You are helping with product discovery research.

Product Context: {product_idea}

Key Themes Identified:
{themes_text}

Sample Insights:
{insights_text}

Based on these themes and insights, generate:

1. 3-5 testable hypotheses about user needs or product opportunities
2. For each hypothesis, suggest a specific interview question to validate it
3. 2-4 opportunity areas for the product
4. 3-5 questions for user research

Return your response as a JSON object with this structure:
{{
  "hypotheses": [
    {{
      "hypothesis": "Hypothesis statement...",
      "test_question": "Interview question to validate this..."
    }}
  ],
  "opportunity_areas": [
    {{
      "opportunity": "Opportunity description...",
      "evidence": "Supporting evidence from posts...",
      "risk": "Potential concerns or limitations..."
    }}
  ],
  "research_questions": ["Question 1", "Question 2"]
}}

Only return the JSON object, no additional text."""
