#!/usr/bin/env python3
"""Reddit Signal Detector - Main CLI application."""
import sys
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional
import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.prompt import Confirm, Prompt
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

from config import Config
from reddit_scraper import RedditScraper
from claude_client import ClaudeClient
from analyzer import SignalAnalyzer
from report_generator import ReportGenerator
from prompts import get_subreddit_suggestion_prompt, get_search_query_suggestion_prompt
from models import SignalScore

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('reddit_signal_detector.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

console = Console()


def get_subreddit_suggestions(claude: ClaudeClient, product_idea: str) -> list[dict]:
    """Get subreddit suggestions from Claude."""
    console.print("\n[cyan]Analyzing product idea and suggesting subreddits...[/cyan]")

    prompt = get_subreddit_suggestion_prompt(product_idea)
    result = claude.generate_with_json_response(prompt)

    if not result:
        console.print("[red]Failed to get subreddit suggestions[/red]")
        return []

    return result


def get_query_suggestions(claude: ClaudeClient, product_idea: str) -> list[str]:
    """Get search query suggestions from Claude."""
    console.print("\n[cyan]Generating search query suggestions...[/cyan]")

    prompt = get_search_query_suggestion_prompt(product_idea)
    result = claude.generate_with_json_response(prompt)

    if not result:
        console.print("[red]Failed to get query suggestions[/red]")
        return []

    return result


def display_subreddit_suggestions(suggestions: list[dict]) -> list[str]:
    """Display subreddit suggestions and get user confirmation."""
    console.print("\n[bold]Suggested Subreddits:[/bold]")

    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("#", style="dim", width=3)
    table.add_column("Subreddit", style="cyan")
    table.add_column("Rationale")

    for i, suggestion in enumerate(suggestions, 1):
        table.add_row(
            str(i),
            f"r/{suggestion['subreddit']}",
            suggestion['rationale']
        )

    console.print(table)

    # Ask user if they want to accept all suggestions
    if Confirm.ask("\nAccept all suggestions?", default=True):
        return [s['subreddit'] for s in suggestions]

    # Manual selection
    console.print("\n[yellow]Enter subreddit numbers to include (comma-separated), or 'all' for all:[/yellow]")
    selection = Prompt.ask("Selection")

    if selection.lower() == 'all':
        return [s['subreddit'] for s in suggestions]

    try:
        indices = [int(x.strip()) - 1 for x in selection.split(',')]
        return [suggestions[i]['subreddit'] for i in indices if 0 <= i < len(suggestions)]
    except (ValueError, IndexError):
        console.print("[red]Invalid selection, using all suggestions[/red]")
        return [s['subreddit'] for s in suggestions]


def display_query_suggestions(suggestions: list[str]) -> list[str]:
    """Display query suggestions and get user confirmation."""
    console.print("\n[bold]Suggested Search Queries:[/bold]")

    for i, query in enumerate(suggestions, 1):
        console.print(f"  {i}. \"{query}\"")

    if Confirm.ask("\nAccept all suggestions?", default=True):
        return suggestions

    # Manual input
    console.print("\n[yellow]Enter your own queries (comma-separated):[/yellow]")
    custom_queries = Prompt.ask("Queries")
    return [q.strip() for q in custom_queries.split(',')]


@click.command()
@click.option(
    '--product',
    '-p',
    help='Product idea description',
    prompt='Product idea'
)
@click.option(
    '--limit',
    '-l',
    default=50,
    help='Max posts per query (default: 50)'
)
@click.option(
    '--output',
    '-o',
    type=click.Path(),
    help='Output file path (default: auto-generated)'
)
def main(product: str, limit: int, output: Optional[str]):
    """Reddit Signal Detector - Automate product discovery research."""
    console.print(Panel.fit(
        "[bold cyan]Reddit Signal Detector[/bold cyan]\n"
        "Automating product discovery research",
        border_style="cyan"
    ))

    try:
        # Load configuration
        console.print("\n[cyan]Loading configuration...[/cyan]")
        config = Config.load()
        console.print("[green]Configuration loaded successfully[/green]")

    except ValueError as e:
        console.print(f"[red]Configuration error: {e}[/red]")
        console.print("\n[yellow]Please check your .env file. See .env.example for required variables.[/yellow]")
        sys.exit(1)

    # Initialize clients
    claude = ClaudeClient(config.claude)
    scraper = RedditScraper(config.reddit, config.search)
    analyzer = SignalAnalyzer(claude)
    report_gen = ReportGenerator(claude)

    # Get subreddit suggestions
    subreddit_suggestions = get_subreddit_suggestions(claude, product)
    selected_subreddits = display_subreddit_suggestions(subreddit_suggestions)

    if not selected_subreddits:
        console.print("[red]No subreddits selected. Exiting.[/red]")
        sys.exit(1)

    # Get query suggestions
    query_suggestions = get_query_suggestions(claude, product)
    selected_queries = display_query_suggestions(query_suggestions)

    if not selected_queries:
        console.print("[red]No queries provided. Exiting.[/red]")
        sys.exit(1)

    # Display configuration
    console.print("\n[bold]Configuration Summary:[/bold]")
    config_table = Table(show_header=False, box=None)
    config_table.add_column("Key", style="cyan")
    config_table.add_column("Value", style="white")
    config_table.add_row("Subreddits", str(len(selected_subreddits)))
    config_table.add_row("Queries", str(len(selected_queries)))
    config_table.add_row("Time window", config.search.time_window)
    config_table.add_row("Min engagement", f"{config.search.min_upvotes} upvotes or {config.search.min_comments} comments")
    config_table.add_row("Limit per query", str(limit))
    console.print(config_table)

    if not Confirm.ask("\n[bold]Start analysis?[/bold]", default=True):
        console.print("[yellow]Analysis cancelled.[/yellow]")
        sys.exit(0)

    # Scrape Reddit
    console.print("\n[bold cyan]Scraping Reddit...[/bold cyan]")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console
    ) as progress:
        scrape_task = progress.add_task(
            "[cyan]Fetching posts...",
            total=len(selected_subreddits) * len(selected_queries)
        )

        posts = scraper.search_multiple_subreddits(
            selected_subreddits,
            selected_queries,
            limit_per_query=limit
        )

        progress.update(scrape_task, completed=len(selected_subreddits) * len(selected_queries))

    if not posts:
        console.print("[red]No posts found. Try different subreddits or queries.[/red]")
        sys.exit(1)

    console.print(f"[green]Found {len(posts)} unique posts[/green]")

    # Analyze posts
    console.print("\n[bold cyan]Analyzing posts with Claude...[/bold cyan]")

    analyzed_posts = []

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console
    ) as progress:
        analysis_task = progress.add_task(
            "[cyan]Analyzing posts...",
            total=len(posts)
        )

        def update_progress(current, total):
            progress.update(analysis_task, completed=current)

        analyzed_posts = analyzer.analyze_posts_batch(
            posts,
            product,
            progress_callback=update_progress
        )

    # Get statistics
    high_signal = analyzer.filter_by_signal_score(analyzed_posts, SignalScore.HIGH)
    medium_signal = analyzer.filter_by_signal_score(analyzed_posts, SignalScore.MEDIUM)
    low_signal = analyzer.filter_by_signal_score(analyzed_posts, SignalScore.LOW)

    # Display results
    console.print("\n[bold green]Analysis Complete![/bold green]")

    results_table = Table(show_header=True, header_style="bold magenta")
    results_table.add_column("Signal Level", style="cyan")
    results_table.add_column("Count", justify="right")
    results_table.add_column("Percentage", justify="right")

    total = len(analyzed_posts)
    results_table.add_row("High", str(len(high_signal)), f"{len(high_signal)/total*100:.1f}%")
    results_table.add_row("Medium", str(len(medium_signal)), f"{len(medium_signal)/total*100:.1f}%")
    results_table.add_row("Low", str(len(low_signal)), f"{len(low_signal)/total*100:.1f}%")
    results_table.add_row("[bold]Total[/bold]", f"[bold]{total}[/bold]", "[bold]100%[/bold]")

    console.print(results_table)

    # Generate report
    console.print("\n[cyan]Generating report...[/cyan]")

    tool_counts = analyzer.get_all_tool_mentions(analyzed_posts)

    # Determine output path
    if output:
        output_path = Path(output)
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = config.output_dir / f"reddit_signal_report_{timestamp}.md"

    report = report_gen.generate_report(
        product_idea=product,
        analyzed_posts=analyzed_posts,
        subreddits=selected_subreddits,
        tool_counts=tool_counts,
        output_path=output_path
    )

    # Final summary
    console.print("\n[bold green]Report Generated Successfully![/bold green]")
    console.print(f"\n[cyan]Report saved to:[/cyan] {output_path}")
    console.print(f"[cyan]High-signal posts:[/cyan] {report.high_signal_count}")
    console.print(f"[cyan]Themes identified:[/cyan] {len(report.themes)}")
    console.print(f"[cyan]Estimated API cost:[/cyan] ${report.api_cost_estimate:.2f}")

    console.print("\n[bold]Next Steps:[/bold]")
    console.print("1. Review the high-signal posts in the report")
    console.print("2. Use the hypotheses to design user interviews")
    console.print("3. Explore the opportunity areas identified")


if __name__ == '__main__':
    main()
