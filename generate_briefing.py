#!/usr/bin/env python3
"""
AI Intelligence Briefing Generator
Automatically generates weekly AI industry briefings using Claude with web search.
"""

import anthropic
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

# Configuration
MODEL = "claude-sonnet-4-20250514"  # Good balance of capability and cost
MAX_TOKENS = 16000
OUTPUT_DIR = Path("briefings")

BRIEFING_PROMPT = """Create a comprehensive AI intelligence briefing covering the last 7-14 days. 

Structure the briefing with these sections:

## 1. Critical Developments 🚨
Major model releases, regulatory changes, safety incidents. Flag truly critical items with 🚨.

## 2. Technical Advances
New capabilities, benchmark results, protocol updates (especially MCP), open source releases.

## 3. Business Impact
Enterprise adoption data, ROI metrics, vendor announcements, pricing changes.

## 4. Practical Applications
New tools available to practitioners, integration options, accessibility updates.

## 5. Industry Movements
Funding rounds, acquisitions, partnerships, market shifts.

## 6. Looking Ahead
Upcoming releases, conferences, emerging trends to watch.

## 7. Training Topic Opportunities
Based on the developments above, recommend 3-5 training topics that would be timely and valuable. For each:
- Why it's relevant now
- Suggested approach/curriculum outline
- Target audience

## 8. Three Things to Do This Week
Specific, actionable recommendations based on this week's developments.

---

**Guidelines:**
- Include specific dates and source links for all major items
- Keep descriptions to 2-3 sentences each
- Prioritize developments with immediate practical implications
- Include pricing where relevant for enterprise planning
- Note any security concerns or incidents
- Focus on: OpenAI, Anthropic, Google, xAI, Meta, Microsoft, plus significant open source

Search comprehensively across AI news, company blogs, research papers, and industry analysis."""


def generate_briefing() -> str:
    """Generate the AI intelligence briefing using Claude with web search."""
    
    client = anthropic.Anthropic()  # Uses ANTHROPIC_API_KEY env var
    
    today = datetime.now().strftime("%B %d, %Y")
    week_ago = (datetime.now() - timedelta(days=7)).strftime("%B %d, %Y")
    
    print(f"Generating AI Intelligence Briefing for {today}...")
    print(f"Coverage period: {week_ago} to {today}")
    print("This may take 2-3 minutes as Claude searches and synthesizes information...\n")
    
    response = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        tools=[{
            "type": "web_search_20250305",
            "name": "web_search"
        }],
        messages=[{
            "role": "user",
            "content": f"Today is {today}. {BRIEFING_PROMPT}"
        }]
    )
    
    # Extract text content from response
    briefing_content = ""
    for block in response.content:
        if hasattr(block, 'text'):
            briefing_content += block.text
    
    return briefing_content


def save_briefing(content: str) -> Path:
    """Save the briefing to a markdown file."""
    
    OUTPUT_DIR.mkdir(exist_ok=True)
    
    date_str = datetime.now().strftime("%Y-%m-%d")
    filename = f"AI_Intelligence_Briefing_{date_str}.md"
    filepath = OUTPUT_DIR / filename
    
    # Add header with metadata
    header = f"""# AI Intelligence Briefing
**Generated:** {datetime.now().strftime("%B %d, %Y at %H:%M UTC")}  
**Coverage:** Previous 7-14 days  
**Model:** {MODEL}

---

"""
    
    full_content = header + content
    filepath.write_text(full_content)
    
    print(f"✅ Briefing saved to: {filepath}")
    return filepath


def main():
    """Main entry point."""
    
    # Check for API key
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("❌ Error: ANTHROPIC_API_KEY environment variable not set")
        sys.exit(1)
    
    try:
        # Generate the briefing
        content = generate_briefing()
        
        # Save to file
        filepath = save_briefing(content)
        
        # Print summary
        print(f"\n{'='*60}")
        print("BRIEFING GENERATION COMPLETE")
        print(f"{'='*60}")
        print(f"Output: {filepath}")
        print(f"Length: {len(content):,} characters")
        
        # Set GitHub Actions output if running in CI
        github_output = os.environ.get("GITHUB_OUTPUT")
        if github_output:
            with open(github_output, "a") as f:
                f.write(f"briefing_path={filepath}\n")
                f.write(f"briefing_date={datetime.now().strftime('%Y-%m-%d')}\n")
        
        return 0
        
    except anthropic.APIError as e:
        print(f"❌ Anthropic API Error: {e}")
        return 1
    except Exception as e:
        print(f"❌ Error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
