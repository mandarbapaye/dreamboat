"""Reddit scraping functionality using PRAW."""
import logging
from datetime import datetime
from typing import Optional
import praw
from praw.models import Submission, Comment
from config import RedditConfig, SearchConfig
from models import RedditPost

logger = logging.getLogger(__name__)


class RedditScraper:
    """Scraper for Reddit posts and comments."""

    def __init__(self, reddit_config: RedditConfig, search_config: SearchConfig):
        """Initialize Reddit scraper."""
        self.config = search_config
        self.reddit = praw.Reddit(
            client_id=reddit_config.client_id,
            client_secret=reddit_config.client_secret,
            user_agent=reddit_config.user_agent
        )
        logger.info("Reddit scraper initialized")

    def validate_subreddit(self, subreddit_name: str) -> bool:
        """Check if a subreddit exists and is accessible."""
        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            # Try to access the display name to check if it exists
            _ = subreddit.display_name
            return True
        except Exception as e:
            logger.warning(f"Subreddit r/{subreddit_name} not accessible: {e}")
            return False

    def _convert_time_window(self, time_window: str) -> str:
        """Convert time window format to PRAW format."""
        # Handle "6months" -> "year", etc.
        if "month" in time_window:
            months = int(time_window.replace("months", "").replace("month", ""))
            if months >= 6:
                return "year"
            elif months >= 3:
                return "year"  # PRAW doesn't have 3-month option
            else:
                return "month"
        return time_window

    def _get_top_comments(self, submission: Submission, limit: int = 5) -> list[str]:
        """Extract top comments from a submission."""
        try:
            submission.comments.replace_more(limit=0)  # Don't expand "more comments"
            comments = []

            for comment in submission.comments.list()[:limit]:
                if isinstance(comment, Comment) and len(comment.body) > 50:
                    comments.append(comment.body)

            return comments
        except Exception as e:
            logger.warning(f"Error fetching comments for post {submission.id}: {e}")
            return []

    def _submission_to_post(self, submission: Submission) -> RedditPost:
        """Convert PRAW submission to RedditPost model."""
        return RedditPost(
            id=submission.id,
            title=submission.title,
            body=submission.selftext or "",
            subreddit=submission.subreddit.display_name,
            author=str(submission.author) if submission.author else "[deleted]",
            url=submission.url,
            score=submission.score,
            num_comments=submission.num_comments,
            created_utc=datetime.fromtimestamp(submission.created_utc),
            permalink=f"https://reddit.com{submission.permalink}",
            top_comments=self._get_top_comments(submission)
        )

    def _meets_engagement_threshold(self, submission: Submission) -> bool:
        """Check if post meets minimum engagement requirements."""
        return (
            submission.score >= self.config.min_upvotes or
            submission.num_comments >= self.config.min_comments
        )

    def search_subreddit(
        self,
        subreddit_name: str,
        query: str,
        limit: Optional[int] = None
    ) -> list[RedditPost]:
        """Search a subreddit for posts matching a query."""
        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            time_filter = self._convert_time_window(self.config.time_window)

            logger.info(
                f"Searching r/{subreddit_name} for '{query}' "
                f"(time: {time_filter}, limit: {limit})"
            )

            results = []
            search_results = subreddit.search(
                query,
                time_filter=time_filter,
                limit=limit
            )

            for submission in search_results:
                if self._meets_engagement_threshold(submission):
                    post = self._submission_to_post(submission)
                    results.append(post)
                    logger.debug(
                        f"Found post: {post.title[:50]}... "
                        f"({post.score} upvotes, {post.num_comments} comments)"
                    )

            logger.info(f"Found {len(results)} posts in r/{subreddit_name} for '{query}'")
            return results

        except Exception as e:
            logger.error(f"Error searching r/{subreddit_name} for '{query}': {e}")
            return []

    def search_multiple_subreddits(
        self,
        subreddits: list[str],
        queries: list[str],
        limit_per_query: int = 50
    ) -> list[RedditPost]:
        """Search multiple subreddits with multiple queries."""
        all_posts = []
        seen_post_ids = set()

        for subreddit in subreddits:
            if not self.validate_subreddit(subreddit):
                logger.warning(f"Skipping invalid subreddit: r/{subreddit}")
                continue

            for query in queries:
                posts = self.search_subreddit(subreddit, query, limit_per_query)

                # Deduplicate by post ID
                for post in posts:
                    if post.id not in seen_post_ids:
                        all_posts.append(post)
                        seen_post_ids.add(post.id)

        logger.info(f"Total unique posts found: {len(all_posts)}")
        return all_posts

    def get_hot_posts(
        self,
        subreddit_name: str,
        limit: int = 25
    ) -> list[RedditPost]:
        """Get hot posts from a subreddit (useful for general exploration)."""
        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            results = []

            for submission in subreddit.hot(limit=limit):
                if self._meets_engagement_threshold(submission):
                    post = self._submission_to_post(submission)
                    results.append(post)

            logger.info(f"Found {len(results)} hot posts in r/{subreddit_name}")
            return results

        except Exception as e:
            logger.error(f"Error fetching hot posts from r/{subreddit_name}: {e}")
            return []
