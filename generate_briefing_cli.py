#!/usr/bin/env python3
"""
AI Intelligence Briefing Generator (CLI Version)
Uses Claude Code CLI directly - simplest approach for Claude Max users.
No SDK needed, just the Claude CLI!
"""

import subprocess
import json
from ddgs import DDGS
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
SEARCH_RESULTS_PER_QUERY = 8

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

BRIEFING_PROMPT = """You are an AI industry analyst creating a comprehensive weekly intelligence briefing.

Based on the search results provided, create a detailed briefing with these sections:

## 1. Critical Developments 🚨
Major model releases, regulatory changes, safety incidents. Flag truly critical items with 🚨.
Include: release dates, key capabilities, pricing if mentioned, source URLs.

## 2. Technical Advances
New capabilities, benchmark results, protocol updates (especially MCP), open source releases.

## 3. Business Impact
Enterprise adoption data, ROI metrics, vendor announcements, pricing changes.

## 4. Practical Applications
New tools available to practitioners, integration options, accessibility updates.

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

Here are the search results to analyze:

{search_results}

---

Create the intelligence briefing now:"""

# =============================================================================
# SEARCH
# =============================================================================

def search_web(query: str, max_results: int = SEARCH_RESULTS_PER_QUERY) -> list[dict]:
    """Search using DuckDuckGo."""
    try:
        with DDGS() as ddgs:
            return list(ddgs.text(query, max_results=max_results))
    except Exception as e:
        print(f"  ⚠️  Search failed: {e}")
        return []


def gather_search_results() -> str:
    """Run all search queries."""
    today = datetime.now()
    week_ago = today - timedelta(days=7)
    date_range = f"{week_ago.strftime('%B %d')} to {today.strftime('%B %d, %Y')}"
    
    all_results = []
    seen_urls = set()
    
    print(f"\n📡 Searching for AI news ({date_range})...\n")
    
    for i, query_template in enumerate(SEARCH_QUERIES, 1):
        query = query_template.format(date_range=date_range)
        print(f"  [{i}/{len(SEARCH_QUERIES)}] {query[:55]}...")
        
        for r in search_web(query):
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
    
    formatted = "# Web Search Results\n\n"
    for i, r in enumerate(all_results, 1):
        formatted += f"## [{i}] {r['title']}\n"
        formatted += f"URL: {r['url']}\n"
        formatted += f"{r['snippet']}\n\n"
    
    return formatted

# =============================================================================
# CLAUDE CLI
# =============================================================================

def find_claude_cli() -> str:
    """Find the Claude CLI executable."""
    # Try common locations
    claude_path = shutil.which("claude")
    if claude_path:
        return claude_path
    
    # Try npm global paths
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


def generate_with_claude_cli(search_results: str) -> str:
    """Generate briefing using Claude CLI directly."""
    
    print("🤖 Generating briefing with Claude CLI...")
    print("   (Using your Claude Max subscription)\n")
    
    claude_path = find_claude_cli()
    prompt = BRIEFING_PROMPT.format(search_results=search_results)
    
    start_time = time.time()
    
    try:
        # Run Claude CLI with the prompt
        result = subprocess.run(
            [
                claude_path,
                "--print",           # Print output to stdout
                "--output-format", "text",
                "-p", prompt         # The prompt
            ],
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        elapsed = time.time() - start_time
        
        # Print any warnings (but don't fail on them)
        if result.stderr:
            # Filter out known harmless warnings
            stderr_lines = result.stderr.strip().split('\n')
            real_errors = [
                line for line in stderr_lines 
                if not any(ignore in line.lower() for ignore in [
                    'avx support',
                    'bun',
                    'baseline',
                    'warn:',
                ])
            ]
            if real_errors:
                print(f"⚠️  Warnings: {'; '.join(real_errors)}")
        
        # Check if we got output - that's the real success criteria
        if result.stdout and result.stdout.strip():
            print(f"✅ Generation complete in {elapsed:.1f}s")
            return result.stdout
        
        # No output - check return code for error details
        if result.returncode != 0:
            print(f"❌ Claude CLI exited with code {result.returncode}")
            if result.stderr:
                print(f"   Stderr: {result.stderr[:500]}")
            raise RuntimeError(f"Claude CLI failed with exit code {result.returncode}")
        
        # Return code 0 but no output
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
**Search:** DuckDuckGo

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
        description="Generate AI Briefing using Claude CLI (Claude Max)"
    )
    parser.add_argument(
        "--skip-search",
        action="store_true",
        help="Reuse cached search results"
    )
    args = parser.parse_args()
    
    print("=" * 60)
    print("AI INTELLIGENCE BRIEFING GENERATOR")
    print("(Claude CLI - Uses your Claude Max subscription)")
    print("=" * 60)
    print(f"Date: {datetime.now().strftime('%B %d, %Y %H:%M')}")
    print("=" * 60)
    
    # Verify Claude CLI
    try:
        claude_path = find_claude_cli()
        print(f"✅ Claude CLI: {claude_path}")
    except FileNotFoundError as e:
        print(f"❌ {e}")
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
        search_results = gather_search_results()
    
    # Generate
    try:
        briefing = generate_with_claude_cli(search_results)
    except Exception as e:
        print(f"❌ Generation failed: {e}")
        return 1
    
    if not briefing.strip():
        print("❌ No content generated")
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
