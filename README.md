# AI Intelligence Briefing (Claude Code SDK)

**Use your Claude Max subscription for automated AI briefings - no API credits needed!**

This version uses the [Claude Code SDK](https://github.com/arthurcolle/claude-code-sdk-python) which supports OAuth authentication with your Claude Max subscription.

## Why This Version?

| Approach | Cost | Quality | Setup |
|----------|------|---------|-------|
| **This (Claude Max)** | **$0** (included in subscription) | Excellent (Claude) | OAuth login |
| Anthropic API | ~$0.20-1.50/week | Excellent | API key |
| Ollama Local | $0 (electricity) | Good | Hardware needed |

If you have a Claude Max subscription ($100/month), you already have access to Claude - this lets you use it programmatically without additional API costs.

## How It Works

```
┌─────────────────────────────────────────────────────────────┐
│                    Your Machine                              │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────────┐  │
│  │ Claude Code │    │ DuckDuckGo  │    │    Python       │  │
│  │    SDK      │◄───│   Search    │◄───│   Script        │  │
│  │  (OAuth)    │    │  (free)     │    │                 │  │
│  └──────┬──────┘    └─────────────┘    └────────┬────────┘  │
│         │                                        │           │
│         ▼                                        │           │
│    Claude Max ◄──────────────────────────────────┘           │
│   (your subscription)                                        │
└─────────────────────────────────────────────────────────────┘
```

1. DuckDuckGo searches for recent AI news (free, no API key)
2. Claude Code SDK sends the search results to Claude for analysis
3. Claude (via your Max subscription) generates the briefing
4. Output is saved as markdown

## Quick Start

### Prerequisites

- **Claude Max subscription** ($100/month plan)
- **Node.js** (for Claude Code CLI)
- **Python 3.10+**

### Setup (5 minutes)

```bash
# 1. Clone/download this repo
cd ai-briefing-claude-code

# 2. Run setup script
chmod +x setup.sh
./setup.sh
```

The setup script will:
1. Install Claude Code CLI
2. Authenticate with your Claude Max account (opens browser)
3. Set up Python environment
4. Run a test generation
5. Optionally configure GitHub Actions automation

### Manual Setup

If you prefer manual steps:

```bash
# 1. Install Claude Code CLI
npm install -g @anthropic-ai/claude-code

# 2. Trigger authentication (opens browser on first use)
claude -p "hello"
# Follow the browser prompts to log in with your Claude Max account

# 3. Verify it's working
claude -p "say 'auth ok'"

# 4. Set up Python
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-minimal.txt

# 5. Generate a briefing
python generate_briefing_cli.py
```

## Usage

### Generate a Briefing

**Option 1: CLI Version (Recommended - Simpler)**
```bash
source .venv/bin/activate
python generate_briefing_cli.py
```

**Option 2: SDK Version**
```bash
source .venv/bin/activate
python generate_briefing.py
```

The CLI version directly invokes the `claude` command and is more reliable.
The SDK version uses the Python SDK which provides more programmatic control.

### Use API Key Instead of OAuth

If you prefer to use an API key:

```bash
export ANTHROPIC_API_KEY="your-key"
python generate_briefing.py --api-key
```

### Reuse Cached Search Results

To regenerate with cached search data:

```bash
python generate_briefing.py --skip-search
```

## Automating with GitHub Actions

Since OAuth tokens are stored locally, you need a **self-hosted runner** on the machine where you authenticated.

### Option 1: Setup Script (Recommended)

The `setup.sh` script includes runner setup:

```bash
./setup.sh
# Select "y" when asked about GitHub Actions runner
```

### Option 2: Manual Runner Setup

1. Go to your repo → **Settings** → **Actions** → **Runners** → **New self-hosted runner**

2. Follow GitHub's instructions, adding labels: `self-hosted,claude-code`
   ```bash
   ./config.sh --url https://github.com/YOUR/REPO \
               --token YOUR_TOKEN \
               --labels self-hosted,claude-code
   ```

3. Install as a service:
   ```bash
   sudo ./svc.sh install
   sudo ./svc.sh start
   ```

4. Push this repo to GitHub - the workflow will run on your machine

### Schedule

By default, runs every Monday at 8:00 AM UTC. Edit `.github/workflows/ai-briefing.yml` to change:

```yaml
schedule:
  - cron: '0 8 * * 1'  # Monday 8 AM UTC
```

## Authentication Details

### How OAuth Works

1. When you first run `claude`, it opens a browser for Anthropic OAuth
2. After login, tokens are stored locally in `~/.claude/` or similar
3. The Claude CLI uses these tokens automatically
4. Tokens refresh automatically as needed

### Keeping Authentication Active

- Tokens persist across reboots
- They refresh automatically when used
- If you see authentication errors, run `claude -p "hello"` to re-authenticate

### Security Notes

- OAuth tokens are stored in your home directory
- Only your user account can access them
- For self-hosted runners, ensure the runner runs as your user (or a user with the tokens)

## Output

Briefings are saved to `briefings/`:

```
briefings/
├── AI_Intelligence_Briefing_2025-12-15.md   # The briefing
└── search_results_2025-12-15.md              # Raw search data
```

## Troubleshooting

### "Claude Code CLI not found"

```bash
npm install -g @anthropic-ai/claude-code
```

### "Authentication failed" or "Not logged in"

```bash
claude-auth login
# Follow browser prompts
claude-auth status  # Verify
```

### "Module not found: claude_code_sdk"

```bash
pip install claude-code-sdk
# Or reinstall requirements
pip install -r requirements.txt
```

### Workflow not running on schedule

- Self-hosted runner must be online at scheduled time
- Check runner status: `sudo ./svc.sh status`
- View runner logs: `journalctl -u actions.runner.*`

### Empty or short briefing

- Check DuckDuckGo search is working (view `search_results_*.md`)
- Try running manually to see any errors
- Verify Claude authentication is working

## Comparison to Other Versions

| Feature | This Version | API Version | Ollama Version |
|---------|-------------|-------------|----------------|
| Model | Claude (Sonnet/Opus) | Claude (Sonnet/Opus) | Mistral/Llama (7B) |
| Quality | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| Cost | $0 extra | ~$0.20-1.50/week | $0 |
| Requires | Claude Max sub | API credits | Local GPU |
| Speed | ~2-3 min | ~1-2 min | ~10-20 min |
| Search | DuckDuckGo | Claude native | DuckDuckGo |

## File Structure

```
.
├── .github/workflows/
│   └── ai-briefing.yml      # GitHub Actions (self-hosted)
├── briefings/                # Generated output
├── generate_briefing.py      # Main script
├── requirements.txt          # Python dependencies
├── setup.sh                  # Setup script
└── README.md
```

## Credits

- [Claude Code SDK](https://github.com/arthurcolle/claude-code-sdk-python) by Arthur Colle
- Based on Anthropic's Claude Code

## License

MIT
