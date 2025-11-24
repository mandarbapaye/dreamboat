"""Signal analysis engine using Claude."""
import logging
from typing import Optional
from models import RedditPost, SignalAnalysis, SignalScore, AnalyzedPost
from claude_client import ClaudeClient
from prompts import get_signal_analysis_prompt

logger = logging.getLogger(__name__)


class SignalAnalyzer:
    """Analyzes Reddit posts for signal quality using Claude."""

    def __init__(self, claude_client: ClaudeClient):
        """Initialize signal analyzer."""
        self.claude = claude_client

    def analyze_post(
        self,
        post: RedditPost,
        product_idea: str
    ) -> Optional[AnalyzedPost]:
        """Analyze a single Reddit post for signal quality."""
        try:
            # Generate analysis prompt
            prompt = get_signal_analysis_prompt(
                product_idea=product_idea,
                post_title=post.title,
                post_body=post.body,
                subreddit=post.subreddit,
                score=post.score,
                num_comments=post.num_comments,
                top_comments=post.top_comments
            )

            # Get analysis from Claude
            result = self.claude.generate_with_json_response(prompt)

            if not result:
                logger.warning(f"Failed to analyze post {post.id}")
                return None

            # Create SignalAnalysis object
            analysis = SignalAnalysis(
                post_id=post.id,
                signal_score=SignalScore(result["signal_score"]),
                reasoning=result["reasoning"],
                key_insights=result.get("key_insights", []),
                quotes=result.get("quotes", []),
                underlying_need=result.get("underlying_need", "Not identified"),
                workflow_context=result.get("workflow_context", "Not provided"),
                tool_mentions=result.get("tool_mentions", [])
            )

            logger.info(
                f"Analyzed post {post.id}: {analysis.signal_score.value} "
                f"({len(analysis.key_insights)} insights)"
            )

            return AnalyzedPost(post=post, analysis=analysis)

        except Exception as e:
            logger.error(f"Error analyzing post {post.id}: {e}")
            return None

    def analyze_posts_batch(
        self,
        posts: list[RedditPost],
        product_idea: str,
        progress_callback=None
    ) -> list[AnalyzedPost]:
        """Analyze multiple posts with optional progress tracking."""
        analyzed_posts = []

        for i, post in enumerate(posts):
            analyzed = self.analyze_post(post, product_idea)

            if analyzed:
                analyzed_posts.append(analyzed)

            # Call progress callback if provided
            if progress_callback:
                progress_callback(i + 1, len(posts))

        logger.info(
            f"Batch analysis complete: {len(analyzed_posts)}/{len(posts)} posts analyzed"
        )

        return analyzed_posts

    def filter_by_signal_score(
        self,
        analyzed_posts: list[AnalyzedPost],
        score: SignalScore
    ) -> list[AnalyzedPost]:
        """Filter analyzed posts by signal score."""
        filtered = [p for p in analyzed_posts if p.analysis.signal_score == score]
        logger.info(f"Filtered {len(filtered)} posts with {score.value} signal")
        return filtered

    def get_all_insights(self, analyzed_posts: list[AnalyzedPost]) -> list[str]:
        """Extract all insights from analyzed posts."""
        insights = []
        for post in analyzed_posts:
            insights.extend(post.analysis.key_insights)
        return insights

    def get_all_tool_mentions(self, analyzed_posts: list[AnalyzedPost]) -> dict[str, int]:
        """Get frequency count of all tool mentions."""
        tool_counts = {}

        for post in analyzed_posts:
            for tool in post.analysis.tool_mentions:
                tool_counts[tool] = tool_counts.get(tool, 0) + 1

        # Sort by frequency
        sorted_tools = dict(sorted(tool_counts.items(), key=lambda x: x[1], reverse=True))
        logger.info(f"Found {len(sorted_tools)} unique tools mentioned")

        return sorted_tools
