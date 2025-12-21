#!/usr/bin/env python3
"""
AI Intelligence Briefing Generator
Uses Claude Code SDK with OAuth - works with Claude Max subscription.
No API keys or credits required!
"""

import asyncio
from claude_code_sdk import query, query_with_oauth, ClaudeCodeOptions
from claude_code_sdk.types import AssistantMessage, TextBlock, ResultMessage
from duckduckgo_search import DDGS
from datetime import datetime, timedelta
from pathlib import Path
import sys
import time
import argparse
import os

# =============================================================================
# CONFIGURATION
# =============================================================================

OUTPUT_DIR = Path("briefings")
SEARCH_RESULTS_PER_QUERY = 8

# Use OAuth by default (Claude Max), fall back to API key if available
USE_OAUTH = os.environ.get("USE_API_KEY", "").lower() != "true"

# Search queries for comprehensive AI news coverage
SEARCH_QUERIES = [
    "AI model releases this week {date_range}",
    "OpenAI GPT announcement news {date_range}",
    "Anthropic Claude update release {date_range}",
    "Google Gemini DeepMind news {date_range}",
    "xAI Grok release update {date_range}",
    "AI regulation policy government law {date_range}",
    "enterprise AI adoption business {date_range}",
    "AI safety incident concerns {date_range}",
    "AI startup funding round investment {date_range}",
    "open source AI LLM model release {date_range}",
    "MCP model context protocol {date_range}",
    "AI benchmark results evaluation {date_range}",
    "AI coding tools GitHub Copilot Cursor {date_range}",
    "Meta AI Llama release {date_range}",
    "Microsoft AI Copilot Azure news {date_range}",
]

# =============================================================================
# SEARCH FUNCTIONS
# =============================================================================

def search_web(query: str, max_results: int = SEARCH_RESULTS_PER_QUERY) -> list[dict]:
    """Search using DuckDuckGo."""
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
            return results
    except Exception as e:
        print(f"  ⚠️  Search failed: {e}")
        return []


def gather_search_results() -> str:
    """Run all search queries and compile results."""
    
    today = datetime.now()
    week_ago = today - timedelta(days=7)
    date_range = f"{week_ago.strftime('%B %d')} to {today.strftime('%B %d, %Y')}"
    
    all_results = []
    seen_urls = set()
    
    print(f"\n📡 Searching for AI news ({date_range})...\n")
    
    for i, query_template in enumerate(SEARCH_QUERIES, 1):
        query = query_template.format(date_range=date_range)
        print(f"  [{i}/{len(SEARCH_QUERIES)}] {query[:55]}...")
        
        results = search_web(query)
        
        for r in results:
            url = r.get('href', '')
            if url and url not in seen_urls:
                seen_urls.add(url)
                all_results.append({
                    'title': r.get('title', ''),
                    'url': url,
                    'snippet': r.get('body', '')
                })
        
        time.sleep(0.3)
    
    print(f"\n✅ Found {len(all_results)} unique articles\n")
    
    # Format for LLM
    formatted = "# Web Search Results\n\n"
    for i, r in enumerate(all_results, 1):
        formatted += f"## [{i}] {r['title']}\n"
        formatted += f"URL: {r['url']}\n"
        formatted += f"{r['snippet']}\n\n"
    
    return formatted


# =============================================================================
# LLM GENERATION WITH CLAUDE CODE SDK
# =============================================================================

BRIEFING_PROMPT = """You are an AI industry analyst creating a comprehensive weekly intelligence briefing.

Based on the search results provided, create a detailed briefing with these sections:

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

**Guidelines:**
- Include specific dates and source URLs for all major items
- Keep descriptions to 2-3 sentences each
- Note uncertainty if information seems conflicting
- Prioritize developments with immediate practical implications
- Focus on: OpenAI, Anthropic, Google, xAI, Meta, Microsoft, plus significant open source

---

Here are the search results to analyze:

{search_results}

---

Create the intelligence briefing now:"""


async def generate_with_claude_code(search_results: str, use_oauth: bool = True) -> str:
    """Generate briefing using Claude Code SDK."""
    
    auth_method = "OAuth (Claude Max)" if use_oauth else "API Key"
    print(f"🤖 Generating briefing with Claude Code SDK...")
    print(f"   Authentication: {auth_method}")
    print()
    
    prompt = BRIEFING_PROMPT.format(search_results=search_results)
    
    options = ClaudeCodeOptions(
        system_prompt="You are an expert AI industry analyst creating weekly intelligence briefings.",
        max_turns=1,
    )
    
    start_time = time.time()
    response_text = ""
    
    try:
        # Choose query function based on authentication method
        query_func = query_with_oauth if use_oauth else query
        
        async for message in query_func(prompt=prompt, options=options):
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        response_text += block.text
            elif isinstance(message, ResultMessage):
                elapsed = time.time() - start_time
                cost = getattr(message, 'cost_usd', 0) or 0
                print(f"✅ Generation complete in {elapsed:.1f}s")
                if cost > 0:
                    print(f"   Cost: ${cost:.4f}")
        
        return response_text
    
    except Exception as e:
        print(f"❌ Error during generation: {e}")
        raise


# =============================================================================
# OUTPUT
# =============================================================================

def save_briefing(content: str, search_results: str, use_oauth: bool) -> Path:
    """Save briefing and search data."""
    
    OUTPUT_DIR.mkdir(exist_ok=True)
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    auth_method = "Claude Max (OAuth)" if use_oauth else "API Key"
    
    # Save briefing
    briefing_file = OUTPUT_DIR / f"AI_Intelligence_Briefing_{date_str}.md"
    header = f"""# AI Intelligence Briefing
**Generated:** {datetime.now().strftime("%B %d, %Y at %H:%M")}  
**Coverage:** Previous 7 days  
**Model:** Claude via Claude Code SDK  
**Authentication:** {auth_method}  
**Search:** DuckDuckGo

---

"""
    briefing_file.write_text(header + content)
    print(f"✅ Briefing: {briefing_file}")
    
    # Save search results
    search_file = OUTPUT_DIR / f"search_results_{date_str}.md"
    search_file.write_text(search_results)
    print(f"✅ Search data: {search_file}")
    
    return briefing_file


# =============================================================================
# MAIN
# =============================================================================

async def async_main(args):
    """Async main function."""
    
    print("=" * 60)
    print("AI INTELLIGENCE BRIEFING GENERATOR")
    print("(Claude Code SDK - Works with Claude Max!)")
    print("=" * 60)
    print(f"Date: {datetime.now().strftime('%B %d, %Y %H:%M')}")
    print(f"Auth: {'OAuth (Claude Max)' if args.oauth else 'API Key'}")
    print("=" * 60)
    
    # Search
    if args.skip_search:
        search_files = sorted(OUTPUT_DIR.glob("search_results_*.md"), reverse=True)
        if not search_files:
            print("❌ No cached search results found")
            return 1
        search_results = search_files[0].read_text()
        print(f"📄 Using cached: {search_files[0]}")
    else:
        search_results = gather_search_results()
    
    # Generate
    briefing = await generate_with_claude_code(search_results, use_oauth=args.oauth)
    
    if not briefing:
        print("❌ No content generated")
        return 1
    
    # Save
    output_path = save_briefing(briefing, search_results, args.oauth)
    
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


def main():
    parser = argparse.ArgumentParser(
        description="Generate AI Intelligence Briefing using Claude Code SDK"
    )
    parser.add_argument(
        "--oauth", 
        action="store_true", 
        default=True,
        help="Use OAuth authentication (default, requires Claude Max)"
    )
    parser.add_argument(
        "--api-key",
        action="store_true",
        help="Use API key authentication instead of OAuth"
    )
    parser.add_argument(
        "--skip-search", 
        action="store_true", 
        help="Reuse cached search results"
    )
    args = parser.parse_args()
    
    # Handle auth flags
    if args.api_key:
        args.oauth = False
    
    return asyncio.run(async_main(args))


if __name__ == "__main__":
    sys.exit(main())
