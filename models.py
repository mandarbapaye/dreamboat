"""Data models for Reddit Signal Detector."""
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, HttpUrl


class SignalScore(str, Enum):
    """Signal quality classification."""
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class RedditPost(BaseModel):
    """Reddit post data model."""
    id: str = Field(..., description="Reddit post ID")
    title: str = Field(..., description="Post title")
    body: str = Field(default="", description="Post body/selftext")
    subreddit: str = Field(..., description="Subreddit name")
    author: str = Field(..., description="Post author")
    url: str = Field(..., description="Post URL")
    score: int = Field(..., description="Upvote count")
    num_comments: int = Field(..., description="Number of comments")
    created_utc: datetime = Field(..., description="Creation timestamp")
    permalink: str = Field(..., description="Permalink to post")
    top_comments: list[str] = Field(default_factory=list, description="Top comments")

    class Config:
        """Pydantic config."""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class SignalAnalysis(BaseModel):
    """LLM analysis result for a post."""
    post_id: str = Field(..., description="Reddit post ID")
    signal_score: SignalScore = Field(..., description="Signal quality score")
    reasoning: str = Field(..., description="Reasoning for the score")
    key_insights: list[str] = Field(default_factory=list, description="Key insights extracted")
    quotes: list[str] = Field(default_factory=list, description="Relevant quotes")
    underlying_need: str = Field(..., description="Core user need identified")
    workflow_context: str = Field(..., description="User workflow/context")
    tool_mentions: list[str] = Field(default_factory=list, description="Tools mentioned")


class AnalyzedPost(BaseModel):
    """Combined post data and analysis."""
    post: RedditPost
    analysis: SignalAnalysis


class Theme(BaseModel):
    """Identified theme across multiple posts."""
    name: str = Field(..., description="Theme name")
    description: str = Field(..., description="Theme description")
    prevalence: int = Field(..., description="Number of posts mentioning this theme")
    supporting_posts: list[str] = Field(default_factory=list, description="Post IDs supporting this theme")
    quotes: list[tuple[str, str]] = Field(default_factory=list, description="(quote, post_url) pairs")
    underlying_need: str = Field(..., description="Core need revealed by theme")


class ToolComparison(BaseModel):
    """Tool comparison data."""
    tool_name: str = Field(..., description="Tool name")
    mentions: int = Field(..., description="Number of mentions")
    sentiment: str = Field(..., description="Overall sentiment")
    key_complaints: str = Field(..., description="Summary of complaints")
    switching_reasons: str = Field(..., description="Why users switch")


class Report(BaseModel):
    """Complete analysis report."""
    product_idea: str = Field(..., description="Product idea being analyzed")
    generated_at: datetime = Field(default_factory=datetime.now, description="Report generation time")

    # Summary stats
    subreddits_analyzed: int = Field(..., description="Number of subreddits analyzed")
    total_posts: int = Field(..., description="Total posts analyzed")
    high_signal_count: int = Field(..., description="Number of high-signal posts")
    medium_signal_count: int = Field(..., description="Number of medium-signal posts")
    low_signal_count: int = Field(..., description="Number of low-signal posts")

    # Analysis results
    themes: list[Theme] = Field(default_factory=list, description="Identified themes")
    high_signal_posts: list[AnalyzedPost] = Field(default_factory=list, description="High-signal posts")
    medium_signal_posts: list[AnalyzedPost] = Field(default_factory=list, description="Medium-signal posts")
    tool_comparisons: list[ToolComparison] = Field(default_factory=list, description="Tool comparison data")

    # Hypotheses and insights
    patterns: list[str] = Field(default_factory=list, description="Validated patterns")
    hypotheses: list[tuple[str, str]] = Field(default_factory=list, description="(hypothesis, test_question) pairs")
    opportunity_areas: list[tuple[str, str, str]] = Field(
        default_factory=list,
        description="(opportunity, evidence, risk) tuples"
    )
    research_questions: list[str] = Field(default_factory=list, description="Questions for user research")

    # Metadata
    all_post_ids: list[str] = Field(default_factory=list, description="All analyzed post IDs")
    api_cost_estimate: float = Field(default=0.0, description="Estimated API cost")

    class Config:
        """Pydantic config."""
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
