#!/usr/bin/env python3
"""
AI Intelligence Briefing Generator (NewsAPI Version)
Uses NewsAPI for reliable, date-filtered news search.

NewsAPI Free Tier: 100 requests/day, 1 month of articles
Get your free API key at: https://newsapi.org/register
"""

import subprocess
import json
import requests
from datetime import datetime, timedelta
from pathlib import Path
import sys
import time
import argparse
import os
import shutil

# =============================================================================
# CONFIGURATION
# =============================================================================

OUTPUT_DIR = Path("briefings")
NEWSAPI_KEY = os.environ.get("NEWSAPI_KEY", "")
ARTICLES_PER_QUERY = 10

# Search queries for NewsAPI
# These are optimized for NewsAPI's search - it handles natural language well
SEARCH_QUERIES = [
    "OpenAI GPT",
    "Anthropic Claude AI",
    "Google Gemini AI",
    "xAI Grok",
    "artificial intelligence regulation",
    "enterprise AI adoption",
    "AI safety",
    "AI startup funding",
    "open source LLM",
    "AI model release",
    "GitHub Copilot",
    "Meta Llama AI",
    "Microsoft Copilot",
    "machine learning breakthrough",
    "generative AI",
]

BRIEFING_PROMPT = """You are an AI industry analyst creating a comprehensive weekly intelligence briefing.

Based on the news articles provided, create a detailed briefing with these sections:

## 1. Critical Developments 🚨
Major model releases, regulatory changes, safety incidents. Flag truly critical items with 🚨.
Include: release dates, key capabilities, pricing if mentioned, source URLs.

## 2. Technical Advances
New capabilities, benchmark results, protocol updates (especially MCP), open source releases.
Compare to previous versions where relevant.

## 3. Business Impact
Enterprise adoption data, ROI metrics, vendor announcements, pricing changes.
Include specific numbers and percentages where available.

## 4. Practical Applications
New tools available to practitioners, integration options, accessibility updates.
Note which are generally available vs limited preview.

## 5. Industry Movements
Funding rounds (with amounts), acquisitions, partnerships, market shifts.

## 6. Looking Ahead
Upcoming releases, conferences, emerging trends to watch.

## 7. Training Topic Opportunities
Based on the developments, recommend 3-5 timely training topics:
- Why it's relevant now
- Suggested approach/curriculum
- Target audience

## 8. Three Things to Do This Week
Specific, actionable recommendations based on this week's developments.

---

Guidelines:
- Include specific dates and source URLs for all major items
- Keep descriptions to 2-3 sentences each
- Note uncertainty if information seems conflicting
- Prioritize developments with immediate practical implications

---

Here are the news articles to analyze:

{search_results}

---

Create the intelligence briefing now:"""

# =============================================================================
# NEWSAPI SEARCH
# =============================================================================

def search_newsapi(query: str, from_date: str, to_date: str, api_key: str) -> list[dict]:
    """Search NewsAPI for articles."""
    url = "https://newsapi.org/v2/everything"
    
    params = {
        "q": query,
        "from": from_date,
        "to": to_date,
        "language": "en",
        "sortBy": "relevancy",
        "pageSize": ARTICLES_PER_QUERY,
        "apiKey": api_key,
    }
    
    try:
        response = requests.get(url, params=params, timeout=30)
        data = response.json()
        
        if data.get("status") != "ok":
            error_msg = data.get("message", "Unknown error")
            if "apiKey" in error_msg.lower():
                print(f"  ⚠️  API key issue: {error_msg}")
            else:
                print(f"  ⚠️  NewsAPI error: {error_msg}")
            return []
        
        return data.get("articles", [])
    
    except requests.exceptions.RequestException as e:
        print(f"  ⚠️  Request failed: {e}")
        return []


def gather_search_results(api_key: str) -> str:
    """Run all search queries via NewsAPI."""
    today = datetime.now()
    week_ago = today - timedelta(days=7)
    
    from_date = week_ago.strftime("%Y-%m-%d")
    to_date = today.strftime("%Y-%m-%d")
    
    all_results = []
    seen_urls = set()
    
    print(f"\n📡 Searching NewsAPI for AI news...")
    print(f"   Coverage: {week_ago.strftime('%B %d')} - {today.strftime('%B %d, %Y')}\n")
    
    for i, query in enumerate(SEARCH_QUERIES, 1):
        print(f"  [{i}/{len(SEARCH_QUERIES)}] {query}...")
        
        articles = search_newsapi(query, from_date, to_date, api_key)
        
        for article in articles:
            url = article.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_results.append({
                    "title": article.get("title", ""),
                    "url": url,
                    "source": article.get("source", {}).get("name", ""),
                    "published": article.get("publishedAt", "")[:10],  # Date only
                    "description": article.get("description", ""),
                    "content": article.get("content", ""),  # Truncated by NewsAPI
                })
        
        time.sleep(0.2)  # Be nice to the API
    
    print(f"\n✅ Found {len(all_results)} unique articles from the past week\n")
    
    if len(all_results) < 10:
        print("⚠️  Warning: Few results. You may be hitting API limits.")
    
    # Format for LLM
    formatted = f"# AI News Articles - Past Week\n"
    formatted += f"# Retrieved: {today.strftime('%B %d, %Y')}\n"
    formatted += f"# Coverage: {week_ago.strftime('%B %d')} to {today.strftime('%B %d, %Y')}\n"
    formatted += f"# Source: NewsAPI\n\n"
    
    for i, article in enumerate(all_results, 1):
        formatted += f"## [{i}] {article['title']}\n"
        formatted += f"Source: {article['source']}\n"
        formatted += f"Date: {article['published']}\n"
        formatted += f"URL: {article['url']}\n"
        formatted += f"{article['description']}\n"
        if article['content']:
            # NewsAPI truncates content with "[+N chars]" - clean it up
            content = article['content'].split("[+")[0].strip()
            if content and content != article['description']:
                formatted += f"{content}\n"
        formatted += "\n"
    
    return formatted


# =============================================================================
# CLAUDE CLI
# =============================================================================

def find_claude_cli() -> str:
    """Find the Claude CLI executable."""
    claude_path = shutil.which("claude")
    if claude_path:
        return claude_path
    
    for path in [
        os.path.expanduser("~/.npm-global/bin/claude"),
        "/usr/local/bin/claude",
        os.path.expanduser("~/node_modules/.bin/claude"),
    ]:
        if os.path.exists(path):
            return path
    
    raise FileNotFoundError(
        "Claude CLI not found. Install with: npm install -g @anthropic-ai/claude-code"
    )


def test_claude_cli(claude_path: str) -> bool:
    """Test that Claude CLI is working properly."""
    print("🧪 Testing Claude CLI...")
    
    try:
        result = subprocess.run(
            [claude_path, "--print", "-p", "Respond with exactly: CLAUDE_OK"],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if "CLAUDE_OK" in result.stdout:
            print("✅ Claude CLI is working")
            return True
        
        if "avx" in result.stderr.lower() or "bun" in result.stderr.lower():
            print("⚠️  Bun warning detected, but continuing...")
            # Check if we still got output
            if result.stdout.strip():
                print("✅ Claude CLI is working (despite warnings)")
                return True
        
        print(f"❌ Claude CLI test failed")
        print(f"   stdout: {result.stdout[:200] if result.stdout else '(empty)'}")
        return False
        
    except subprocess.TimeoutExpired:
        print("❌ Claude CLI test timed out")
        return False
    except Exception as e:
        print(f"❌ Claude CLI test error: {e}")
        return False


def generate_with_claude_cli(search_results: str) -> str:
    """Generate briefing using Claude CLI directly."""
    
    print("🤖 Generating briefing with Claude CLI...")
    print("   (Using your Claude Max subscription)\n")
    
    claude_path = find_claude_cli()
    prompt = BRIEFING_PROMPT.format(search_results=search_results)
    
    start_time = time.time()
    
    try:
        result = subprocess.run(
            [
                claude_path,
                "--print",
                "--output-format", "text",
                "-p", prompt
            ],
            capture_output=True,
            text=True,
            timeout=300
        )
        
        elapsed = time.time() - start_time
        
        # Filter out known harmless warnings
        if result.stderr:
            stderr_lines = result.stderr.strip().split('\n')
            real_errors = [
                line for line in stderr_lines 
                if not any(ignore in line.lower() for ignore in [
                    'avx support', 'bun', 'baseline', 'warn:',
                ])
            ]
            if real_errors:
                print(f"⚠️  Warnings: {'; '.join(real_errors)}")
        
        if result.stdout and result.stdout.strip():
            print(f"✅ Generation complete in {elapsed:.1f}s")
            return result.stdout
        
        if result.returncode != 0:
            print(f"❌ Claude CLI exited with code {result.returncode}")
            raise RuntimeError(f"Claude CLI failed with exit code {result.returncode}")
        
        print("⚠️  Claude CLI returned no output")
        return ""
    
    except subprocess.TimeoutExpired:
        print("❌ Claude CLI timed out after 5 minutes")
        raise
    except FileNotFoundError:
        print("❌ Claude CLI not found")
        raise


# =============================================================================
# OUTPUT
# =============================================================================

def save_briefing(content: str, search_results: str) -> Path:
    """Save briefing and search data."""
    
    OUTPUT_DIR.mkdir(exist_ok=True)
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    briefing_file = OUTPUT_DIR / f"AI_Intelligence_Briefing_{date_str}.md"
    header = f"""# AI Intelligence Briefing
**Generated:** {datetime.now().strftime("%B %d, %Y at %H:%M")}  
**Coverage:** Previous 7 days  
**Model:** Claude (via Claude Code CLI)  
**Authentication:** Claude Max (OAuth)  
**News Source:** NewsAPI

---

"""
    briefing_file.write_text(header + content)
    print(f"✅ Briefing: {briefing_file}")
    
    search_file = OUTPUT_DIR / f"search_results_{date_str}.md"
    search_file.write_text(search_results)
    print(f"✅ Search data: {search_file}")
    
    return briefing_file


# =============================================================================
# MAIN
# =============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Generate AI Briefing using NewsAPI + Claude CLI"
    )
    parser.add_argument(
        "--skip-search",
        action="store_true",
        help="Reuse cached search results"
    )
    parser.add_argument(
        "--skip-test",
        action="store_true",
        help="Skip Claude CLI test"
    )
    parser.add_argument(
        "--api-key",
        help="NewsAPI key (or set NEWSAPI_KEY env var)"
    )
    args = parser.parse_args()
    
    print("=" * 60)
    print("AI INTELLIGENCE BRIEFING GENERATOR")
    print("(NewsAPI + Claude CLI)")
    print("=" * 60)
    print(f"Date: {datetime.now().strftime('%B %d, %Y %H:%M')}")
    print("=" * 60)
    
    # Get API key
    api_key = args.api_key or NEWSAPI_KEY
    if not api_key and not args.skip_search:
        print("")
        print("❌ NewsAPI key required!")
        print("")
        print("Get a free API key at: https://newsapi.org/register")
        print("Then either:")
        print("  1. Set environment variable: export NEWSAPI_KEY=your_key")
        print("  2. Pass as argument: --api-key your_key")
        print("  3. Create .env file with: NEWSAPI_KEY=your_key")
        print("")
        return 1
    
    # Load .env file if present
    env_file = Path(__file__).parent / ".env"
    if env_file.exists() and not api_key:
        for line in env_file.read_text().splitlines():
            if line.startswith("NEWSAPI_KEY="):
                api_key = line.split("=", 1)[1].strip().strip('"\'')
                break
    
    # Verify Claude CLI
    try:
        claude_path = find_claude_cli()
        print(f"✅ Claude CLI: {claude_path}")
    except FileNotFoundError as e:
        print(f"❌ {e}")
        return 1
    
    # Test Claude CLI
    if not args.skip_test:
        if not test_claude_cli(claude_path):
            print("")
            print("=" * 60)
            print("CLAUDE CLI IS NOT WORKING")
            print("=" * 60)
            print("Common fixes:")
            print("1. Reinstall Bun: curl -fsSL https://bun.sh/install | bash")
            print("2. Reinstall Claude: npm install -g @anthropic-ai/claude-code")
            print("3. Re-authenticate: claude -p 'hello'")
            return 1
    
    # Search
    if args.skip_search:
        search_files = sorted(OUTPUT_DIR.glob("search_results_*.md"), reverse=True)
        if not search_files:
            print("❌ No cached search results")
            return 1
        search_results = search_files[0].read_text()
        print(f"📄 Using cached: {search_files[0]}")
    else:
        search_results = gather_search_results(api_key)
    
    # Verify we got results
    if "## [1]" not in search_results:
        print("❌ No search results found")
        print("   Check your API key and internet connection")
        return 1
    
    # Generate
    try:
        briefing = generate_with_claude_cli(search_results)
    except Exception as e:
        print(f"❌ Generation failed: {e}")
        return 1
    
    # Verify we got actual content
    if not briefing or len(briefing.strip()) < 100:
        print("❌ Claude returned empty or very short response")
        print(f"   Response length: {len(briefing) if briefing else 0} chars")
        return 1
    
    # Save
    output_path = save_briefing(briefing, search_results)
    
    print("\n" + "=" * 60)
    print("COMPLETE")
    print("=" * 60)
    print(f"Output: {output_path}")
    
    # GitHub Actions output
    if gh_output := os.environ.get("GITHUB_OUTPUT"):
        with open(gh_output, "a") as f:
            f.write(f"briefing_path={output_path}\n")
            f.write(f"briefing_date={datetime.now().strftime('%Y-%m-%d')}\n")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
