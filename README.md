# AI Intelligence Briefing Automation

Automated weekly AI industry intelligence briefings powered by Claude with web search.

## What It Does

Every Monday at 8:00 AM UTC (or on-demand), this workflow:

1. **Searches** the web for AI developments from the past 7-14 days
2. **Generates** a structured briefing covering:
   - Critical developments (model releases, regulations, safety incidents)
   - Technical advances (benchmarks, protocols, open source)
   - Business impact (enterprise adoption, ROI data, pricing)
   - Practical applications (new tools, integrations)
   - Industry movements (funding, acquisitions, partnerships)
   - Training topic opportunities
   - Three actionable recommendations
3. **Commits** the briefing to the `briefings/` directory
4. **Optionally** sends email and/or Slack notifications

## Quick Setup (5 minutes)

### 1. Create Repository

```bash
# Clone or copy this directory to a new repo
git init ai-briefing
cd ai-briefing
# Copy all files from this package
git add .
git commit -m "Initial setup"
git push -u origin main
```

### 2. Add Anthropic API Key

1. Go to your repo → **Settings** → **Secrets and variables** → **Actions**
2. Click **New repository secret**
3. Name: `ANTHROPIC_API_KEY`
4. Value: Your API key from [console.anthropic.com](https://console.anthropic.com/)

### 3. Enable GitHub Actions

1. Go to repo → **Actions** tab
2. Click **"I understand my workflows, go ahead and enable them"**

### 4. Test It

1. Go to **Actions** → **Weekly AI Intelligence Briefing**
2. Click **Run workflow** → **Run workflow**
3. Wait ~2-3 minutes for completion
4. Check the `briefings/` directory for your first report

## Configuration Options

### Change Schedule

Edit `.github/workflows/ai-briefing.yml`:

```yaml
schedule:
  # Current: Monday 8 AM UTC
  - cron: '0 8 * * 1'
  
  # Examples:
  # Every day at 9 AM UTC:     '0 9 * * *'
  # Tue/Fri at 7 AM UTC:       '0 7 * * 2,5'
  # First Monday of month:     '0 8 1-7 * 1'
```

### Change Model

Edit `generate_briefing.py`:

```python
# Options (as of Dec 2025):
MODEL = "claude-sonnet-4-20250514"      # Default - good balance
MODEL = "claude-opus-4-5-20250514"      # More thorough, higher cost
MODEL = "claude-haiku-4-5-20251001"     # Faster, lower cost
```

### Customize the Prompt

Edit the `BRIEFING_PROMPT` variable in `generate_briefing.py` to adjust:
- Sections and structure
- Focus areas
- Output length
- Specific companies or topics to track

## Optional: Email Notifications

### Using SendGrid

1. Create a [SendGrid account](https://sendgrid.com/) (free tier: 100 emails/day)
2. Create an API key with "Mail Send" permission
3. Add secrets and variables to your repo:

   **Secrets:**
   - `SENDGRID_API_KEY`: Your SendGrid API key

   **Variables** (Settings → Secrets and variables → Actions → Variables):
   - `SENDGRID_ENABLED`: `true`
   - `EMAIL_TO`: `your@email.com`
   - `EMAIL_FROM`: `briefings@yourdomain.com` (must be verified in SendGrid)

## Optional: Slack Notifications

1. Create a [Slack Incoming Webhook](https://api.slack.com/messaging/webhooks)
2. Add to your repo:

   **Secrets:**
   - `SLACK_WEBHOOK_URL`: Your webhook URL

   **Variables:**
   - `SLACK_ENABLED`: `true`

## Local Development

Run the briefing generator locally:

```bash
# Install dependencies
pip install -r requirements.txt

# Set your API key
export ANTHROPIC_API_KEY="your-key-here"

# Generate a briefing
python generate_briefing.py

# Output appears in briefings/
```

## Cost Estimate

Using Claude Sonnet with web search:
- **Per briefing:** ~$0.15-0.30 (depending on search depth)
- **Weekly:** ~$0.60-1.20/month
- **Daily:** ~$4.50-9.00/month

Using Claude Opus for more thorough analysis:
- **Per briefing:** ~$1.00-2.00
- **Weekly:** ~$4-8/month

## Troubleshooting

### "API key not found"
- Verify `ANTHROPIC_API_KEY` is set in repository secrets
- Check the secret name matches exactly (case-sensitive)

### "Rate limit exceeded"
- Web search has rate limits; try again in a few minutes
- Consider using Haiku for lower priority runs

### Workflow not running on schedule
- GitHub may delay scheduled workflows by up to 15 minutes
- Scheduled workflows don't run on forks
- Check Actions tab for any disabled workflows

### Empty or short briefing
- Web search may have timed out; re-run the workflow
- Check Anthropic status page for API issues

## File Structure

```
.
├── .github/
│   └── workflows/
│       └── ai-briefing.yml    # GitHub Actions workflow
├── briefings/                  # Generated briefings (auto-created)
│   └── AI_Intelligence_Briefing_YYYY-MM-DD.md
├── generate_briefing.py        # Main generation script
├── send_email.py              # Optional email sender
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## License

MIT - Use freely for personal or commercial purposes.
