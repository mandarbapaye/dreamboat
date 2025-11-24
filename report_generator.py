"""Markdown report generation for Reddit Signal Detector."""
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional
from models import Report, AnalyzedPost, SignalScore, Theme, ToolComparison
from claude_client import ClaudeClient
from prompts import get_theme_extraction_prompt, get_hypothesis_generation_prompt

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generates structured markdown reports from analysis results."""

    def __init__(self, claude_client: ClaudeClient):
        """Initialize report generator."""
        self.claude = claude_client

    def extract_themes(
        self,
        product_idea: str,
        high_signal_posts: list[AnalyzedPost]
    ) -> list[Theme]:
        """Extract common themes from high-signal posts using Claude."""
        if not high_signal_posts:
            return []

        try:
            # Prepare post summaries for theme extraction
            posts_data = [
                {
                    "title": p.post.title,
                    "insights": p.analysis.key_insights,
                    "need": p.analysis.underlying_need
                }
                for p in high_signal_posts
            ]

            prompt = get_theme_extraction_prompt(product_idea, posts_data)
            result = self.claude.generate_with_json_response(prompt, max_tokens=3000)

            if not result:
                logger.warning("Failed to extract themes")
                return []

            # Create Theme objects
            themes = []
            for theme_data in result:
                # Find supporting posts for this theme
                supporting_posts = []
                quotes = []

                for post in high_signal_posts:
                    # Simple keyword matching to find relevant posts
                    theme_keywords = theme_data["name"].lower().split()
                    post_text = (
                        post.post.title + " " +
                        post.post.body + " " +
                        " ".join(post.analysis.key_insights)
                    ).lower()

                    if any(keyword in post_text for keyword in theme_keywords):
                        supporting_posts.append(post.post.id)
                        # Add quotes from this post
                        if post.analysis.quotes:
                            quotes.append((post.analysis.quotes[0], post.post.permalink))

                theme = Theme(
                    name=theme_data["name"],
                    description=theme_data["description"],
                    underlying_need=theme_data.get("underlying_need", ""),
                    prevalence=len(supporting_posts),
                    supporting_posts=supporting_posts,
                    quotes=quotes[:3]  # Limit to top 3 quotes
                )
                themes.append(theme)

            logger.info(f"Extracted {len(themes)} themes")
            return themes

        except Exception as e:
            logger.error(f"Error extracting themes: {e}")
            return []

    def generate_hypotheses(
        self,
        product_idea: str,
        themes: list[Theme],
        insights: list[str]
    ) -> dict:
        """Generate hypotheses and research questions using Claude."""
        try:
            themes_data = [
                {
                    "name": t.name,
                    "description": t.description
                }
                for t in themes
            ]

            prompt = get_hypothesis_generation_prompt(product_idea, themes_data, insights)
            result = self.claude.generate_with_json_response(prompt, max_tokens=3000)

            if not result:
                logger.warning("Failed to generate hypotheses")
                return {
                    "hypotheses": [],
                    "opportunity_areas": [],
                    "research_questions": []
                }

            logger.info(
                f"Generated {len(result.get('hypotheses', []))} hypotheses, "
                f"{len(result.get('opportunity_areas', []))} opportunities"
            )

            return result

        except Exception as e:
            logger.error(f"Error generating hypotheses: {e}")
            return {
                "hypotheses": [],
                "opportunity_areas": [],
                "research_questions": []
            }

    def generate_tool_comparisons(
        self,
        analyzed_posts: list[AnalyzedPost],
        tool_counts: dict[str, int]
    ) -> list[ToolComparison]:
        """Generate tool comparison data from analyzed posts."""
        tool_comparisons = []

        for tool_name, count in list(tool_counts.items())[:10]:  # Top 10 tools
            # Find posts mentioning this tool
            relevant_posts = [
                p for p in analyzed_posts
                if tool_name in p.analysis.tool_mentions
            ]

            # Aggregate sentiment and complaints
            complaints = []
            switching_reasons = []

            for post in relevant_posts:
                for insight in post.analysis.key_insights:
                    if tool_name.lower() in insight.lower():
                        if any(word in insight.lower() for word in ["switch", "moved", "migrate"]):
                            switching_reasons.append(insight)
                        elif any(word in insight.lower() for word in ["issue", "problem", "bug", "frustrat"]):
                            complaints.append(insight)

            # Simple sentiment heuristic
            negative_keywords = ["bad", "worse", "issue", "problem", "frustrat", "disappoint"]
            positive_keywords = ["good", "better", "great", "love", "excellent"]

            sentiment_score = 0
            for post in relevant_posts:
                text = " ".join(post.analysis.key_insights).lower()
                sentiment_score += sum(1 for word in positive_keywords if word in text)
                sentiment_score -= sum(1 for word in negative_keywords if word in text)

            if sentiment_score > 0:
                sentiment = "Positive"
            elif sentiment_score < 0:
                sentiment = "Negative"
            else:
                sentiment = "Mixed"

            tool_comparison = ToolComparison(
                tool_name=tool_name,
                mentions=count,
                sentiment=sentiment,
                key_complaints="; ".join(complaints[:3]) if complaints else "None identified",
                switching_reasons="; ".join(switching_reasons[:3]) if switching_reasons else "None identified"
            )
            tool_comparisons.append(tool_comparison)

        logger.info(f"Generated comparisons for {len(tool_comparisons)} tools")
        return tool_comparisons

    def _format_markdown_report(self, report: Report) -> str:
        """Format report as markdown."""
        lines = []

        # Header
        lines.append(f"# Reddit Signal Report: {report.product_idea}")
        lines.append(f"Generated: {report.generated_at.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")

        # Executive Summary
        lines.append("## Executive Summary")
        lines.append(f"- Subreddits analyzed: {report.subreddits_analyzed}")
        lines.append(f"- Posts analyzed: {report.total_posts}")
        lines.append(f"- High-signal posts: {report.high_signal_count} ({report.high_signal_count / report.total_posts * 100:.1f}%)")
        lines.append(f"- Medium-signal posts: {report.medium_signal_count} ({report.medium_signal_count / report.total_posts * 100:.1f}%)")
        lines.append(f"- Key themes identified: {len(report.themes)}")
        lines.append(f"- Estimated API cost: ${report.api_cost_estimate:.2f}")
        lines.append("")

        # Top Themes
        if report.themes:
            lines.append("## Top Themes")
            lines.append("")

            for i, theme in enumerate(report.themes, 1):
                lines.append(f"### {i}. {theme.name}")
                lines.append(f"**Prevalence:** Mentioned in {theme.prevalence} posts")
                lines.append("")
                lines.append(f"**Description:** {theme.description}")
                lines.append("")

                if theme.quotes:
                    lines.append("**Supporting Evidence:**")
                    for quote, url in theme.quotes:
                        lines.append(f'- "{quote[:200]}..." - [{url}]({url})')
                    lines.append("")

                lines.append(f"**User Need:** {theme.underlying_need}")
                lines.append("")
                lines.append("---")
                lines.append("")

        # High-Signal Posts
        lines.append("## High-Signal Posts")
        lines.append("")

        for i, analyzed_post in enumerate(report.high_signal_posts, 1):
            post = analyzed_post.post
            analysis = analyzed_post.analysis

            lines.append(f"### {i}. {post.title}")
            lines.append(f"**Link:** [{post.permalink}]({post.permalink})")
            lines.append(f"**Subreddit:** r/{post.subreddit}")
            lines.append(f"**Score:** {post.score} upvotes, {post.num_comments} comments")
            lines.append(f"**Signal Reasoning:** {analysis.reasoning}")
            lines.append("")

            if analysis.key_insights:
                lines.append("**Key Insights:**")
                for insight in analysis.key_insights:
                    lines.append(f"- {insight}")
                lines.append("")

            if analysis.quotes:
                lines.append("**Notable Quotes:**")
                for quote in analysis.quotes:
                    lines.append(f'> "{quote}"')
                    lines.append("")

            lines.append(f"**User Context:** {analysis.workflow_context}")
            lines.append("")

            if analysis.tool_mentions:
                lines.append(f"**Tools Mentioned:** {', '.join(analysis.tool_mentions)}")
                lines.append("")

            lines.append("---")
            lines.append("")

        # Medium-Signal Posts Summary
        if report.medium_signal_posts:
            lines.append("## Medium-Signal Posts (Summary)")
            lines.append("")

            for analyzed_post in report.medium_signal_posts:
                post = analyzed_post.post
                lines.append(f"- [{post.title}]({post.permalink}) - r/{post.subreddit} ({post.score} upvotes)")

            lines.append("")
            lines.append("---")
            lines.append("")

        # Patterns & Hypotheses
        lines.append("## Patterns & Hypotheses")
        lines.append("")

        if report.patterns:
            lines.append("### Validated Patterns")
            for pattern in report.patterns:
                lines.append(f"- {pattern}")
            lines.append("")

        if report.hypotheses:
            lines.append("### Hypotheses to Test in User Interviews")
            for i, (hypothesis, test_question) in enumerate(report.hypotheses, 1):
                lines.append(f"{i}. {hypothesis}")
                lines.append(f"   - **Test with:** {test_question}")
            lines.append("")

        if report.opportunity_areas:
            lines.append("### Opportunity Areas")
            for i, (opportunity, evidence, risk) in enumerate(report.opportunity_areas, 1):
                lines.append(f"{i}. {opportunity}")
                lines.append(f"   - **Evidence:** {evidence}")
                lines.append(f"   - **Risk:** {risk}")
            lines.append("")

        if report.research_questions:
            lines.append("### Questions for User Research")
            for question in report.research_questions:
                lines.append(f"- {question}")
            lines.append("")

        lines.append("---")
        lines.append("")

        # Tool Comparison Matrix
        if report.tool_comparisons:
            lines.append("## Tool Comparison Matrix")
            lines.append("")
            lines.append("| Tool | Mentions | Sentiment | Key Complaints | Reasons for Switching |")
            lines.append("|------|----------|-----------|----------------|----------------------|")

            for tool in report.tool_comparisons:
                lines.append(
                    f"| {tool.tool_name} | {tool.mentions} | {tool.sentiment} | "
                    f"{tool.key_complaints[:100]}... | {tool.switching_reasons[:100]}... |"
                )

            lines.append("")
            lines.append("---")
            lines.append("")

        # Appendix
        lines.append("## Appendix: All Analyzed Posts")
        lines.append("")
        lines.append(f"Total posts analyzed: {len(report.all_post_ids)}")
        lines.append("")

        return "\n".join(lines)

    def generate_report(
        self,
        product_idea: str,
        analyzed_posts: list[AnalyzedPost],
        subreddits: list[str],
        tool_counts: dict[str, int],
        output_path: Optional[Path] = None
    ) -> Report:
        """Generate complete analysis report."""
        logger.info("Generating report...")

        # Separate by signal score
        high_signal = [p for p in analyzed_posts if p.analysis.signal_score == SignalScore.HIGH]
        medium_signal = [p for p in analyzed_posts if p.analysis.signal_score == SignalScore.MEDIUM]
        low_signal = [p for p in analyzed_posts if p.analysis.signal_score == SignalScore.LOW]

        # Extract themes from high-signal posts
        themes = self.extract_themes(product_idea, high_signal)

        # Get all insights
        insights = []
        for post in high_signal:
            insights.extend(post.analysis.key_insights)

        # Generate hypotheses
        hypothesis_data = self.generate_hypotheses(product_idea, themes, insights)

        # Generate tool comparisons
        tool_comparisons = self.generate_tool_comparisons(analyzed_posts, tool_counts)

        # Create report object
        report = Report(
            product_idea=product_idea,
            generated_at=datetime.now(),
            subreddits_analyzed=len(subreddits),
            total_posts=len(analyzed_posts),
            high_signal_count=len(high_signal),
            medium_signal_count=len(medium_signal),
            low_signal_count=len(low_signal),
            themes=themes,
            high_signal_posts=high_signal,
            medium_signal_posts=medium_signal,
            tool_comparisons=tool_comparisons,
            hypotheses=[
                (h["hypothesis"], h["test_question"])
                for h in hypothesis_data.get("hypotheses", [])
            ],
            opportunity_areas=[
                (o["opportunity"], o["evidence"], o["risk"])
                for o in hypothesis_data.get("opportunity_areas", [])
            ],
            research_questions=hypothesis_data.get("research_questions", []),
            all_post_ids=[p.post.id for p in analyzed_posts],
            api_cost_estimate=self.claude.get_estimated_cost()
        )

        # Save to file if path provided
        if output_path:
            markdown_content = self._format_markdown_report(report)
            output_path.write_text(markdown_content)
            logger.info(f"Report saved to: {output_path}")

        logger.info("Report generation complete")
        return report
