#!/bin/bash
#
# Setup script for AI Briefing with Claude Code SDK (Claude Max)
#
# This sets up:
# 1. Claude Code CLI and authentication
# 2. Python dependencies
# 3. GitHub Actions self-hosted runner
#

set -e

echo "=============================================="
echo "AI Intelligence Briefing Setup"
echo "(Claude Code SDK - Uses your Claude Max subscription)"
echo "=============================================="
echo ""

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# -----------------------------------------------------------------------------
# Step 1: Check Node.js
# -----------------------------------------------------------------------------
echo "Step 1: Checking Node.js..."

if ! command -v node &> /dev/null; then
    echo "❌ Node.js not found"
    echo ""
    echo "Install Node.js first:"
    echo "  macOS:   brew install node"
    echo "  Ubuntu:  sudo apt install nodejs npm"
    echo "  Windows: Download from https://nodejs.org"
    exit 1
fi

NODE_VERSION=$(node --version)
echo "✅ Node.js installed: $NODE_VERSION"
echo ""

# -----------------------------------------------------------------------------
# Step 2: Install Claude Code CLI
# -----------------------------------------------------------------------------
echo "Step 2: Installing Claude Code CLI..."

if command -v claude &> /dev/null; then
    CLAUDE_VERSION=$(claude --version 2>/dev/null || echo "unknown")
    echo "✅ Claude Code already installed: $CLAUDE_VERSION"
else
    echo "Installing Claude Code CLI globally..."
    npm install -g @anthropic-ai/claude-code
    echo "✅ Claude Code installed"
fi
echo ""

# -----------------------------------------------------------------------------
# Step 3: Authenticate with Claude Max
# -----------------------------------------------------------------------------
echo "Step 3: Claude Authentication..."
echo ""
echo "Claude Code authenticates automatically on first use."
echo "It will open a browser for OAuth login when needed."
echo ""

# Check if already authenticated by running a simple command
echo "Checking current authentication status..."

# Try to run claude with a simple prompt to trigger auth if needed
if claude --version &>/dev/null; then
    echo "✅ Claude CLI is accessible"
    echo ""
    echo "Running a test to verify/trigger authentication..."
    echo "(This may open a browser window for login)"
    echo ""
    
    # Run a minimal test - this will trigger OAuth if not authenticated
    TEST_OUTPUT=$(claude --print -p "Say 'auth ok' and nothing else" 2>&1) || true
    
    if echo "$TEST_OUTPUT" | grep -qi "auth ok\|authenticated\|success"; then
        echo "✅ Authentication successful!"
    elif echo "$TEST_OUTPUT" | grep -qi "error\|unauthorized\|login"; then
        echo ""
        echo "⚠️  Authentication may be required."
        echo "   The browser should have opened for OAuth login."
        echo "   If not, try running: claude -p 'hello'"
        echo ""
    else
        echo "✅ Claude responded - authentication appears to be working"
    fi
else
    echo "❌ Claude CLI not responding correctly"
    echo "   Try running: claude --version"
fi
echo ""

# -----------------------------------------------------------------------------
# Step 4: Python setup
# -----------------------------------------------------------------------------
echo "Step 4: Setting up Python environment..."

if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found"
    exit 1
fi

# Create virtual environment
VENV_DIR="$SCRIPT_DIR/.venv"
if [ ! -d "$VENV_DIR" ]; then
    python3 -m venv "$VENV_DIR"
fi

source "$VENV_DIR/bin/activate"
pip install --upgrade pip -q
pip install -r "$SCRIPT_DIR/requirements-minimal.txt" -q

echo "✅ Python environment ready"
echo ""

# -----------------------------------------------------------------------------
# Step 5: Test the setup
# -----------------------------------------------------------------------------
echo "Step 5: Testing setup..."
echo ""

read -p "Run a test briefing generation? [Y/n]: " RUN_TEST
RUN_TEST="${RUN_TEST:-Y}"

if [[ "$RUN_TEST" =~ ^[Yy] ]]; then
    echo ""
    echo "Running test generation..."
    python "$SCRIPT_DIR/generate_briefing_cli.py"
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "✅ Test successful! Check the briefings/ directory."
    else
        echo ""
        echo "⚠️  Test had issues. Check the error messages above."
    fi
fi
echo ""

# -----------------------------------------------------------------------------
# Step 6: GitHub Actions Runner (Optional)
# -----------------------------------------------------------------------------
echo "=============================================="
echo "Step 6: GitHub Actions Self-Hosted Runner"
echo "=============================================="
echo ""
echo "To automate weekly briefings via GitHub Actions, you need a"
echo "self-hosted runner on this machine (where Claude is authenticated)."
echo ""

read -p "Set up GitHub Actions runner? [y/N]: " SETUP_RUNNER
SETUP_RUNNER="${SETUP_RUNNER:-N}"

if [[ "$SETUP_RUNNER" =~ ^[Yy] ]]; then
    echo ""
    read -p "Enter your GitHub repo (format: owner/repo): " REPO
    
    RUNNER_DIR="$HOME/actions-runner-claude"
    mkdir -p "$RUNNER_DIR"
    cd "$RUNNER_DIR"
    
    # Detect OS
    OS=$(uname -s | tr '[:upper:]' '[:lower:]')
    ARCH=$(uname -m)
    case "$ARCH" in
        x86_64) ARCH="x64" ;;
        aarch64|arm64) ARCH="arm64" ;;
    esac
    
    # Download runner
    RUNNER_VERSION="2.311.0"
    echo "Downloading GitHub Actions runner..."
    
    if [ "$OS" = "linux" ]; then
        curl -sO -L "https://github.com/actions/runner/releases/download/v${RUNNER_VERSION}/actions-runner-linux-${ARCH}-${RUNNER_VERSION}.tar.gz"
        tar xzf "actions-runner-linux-${ARCH}-${RUNNER_VERSION}.tar.gz"
    elif [ "$OS" = "darwin" ]; then
        curl -sO -L "https://github.com/actions/runner/releases/download/v${RUNNER_VERSION}/actions-runner-osx-${ARCH}-${RUNNER_VERSION}.tar.gz"
        tar xzf "actions-runner-osx-${ARCH}-${RUNNER_VERSION}.tar.gz"
    fi
    
    rm -f *.tar.gz
    
    echo ""
    echo "Now you need to configure the runner."
    echo ""
    echo "1. Go to: https://github.com/$REPO/settings/actions/runners/new"
    echo "2. Copy the token from the 'Configure' section"
    echo ""
    
    read -p "Paste your runner token: " RUNNER_TOKEN
    
    ./config.sh --url "https://github.com/$REPO" \
                --token "$RUNNER_TOKEN" \
                --labels "self-hosted,claude-code" \
                --name "claude-max-runner" \
                --unattended
    
    echo ""
    echo "✅ Runner configured!"
    echo ""
    
    read -p "Install runner as a service? [Y/n]: " INSTALL_SVC
    INSTALL_SVC="${INSTALL_SVC:-Y}"
    
    if [[ "$INSTALL_SVC" =~ ^[Yy] ]]; then
        sudo ./svc.sh install
        sudo ./svc.sh start
        echo "✅ Runner service installed and started"
    else
        echo ""
        echo "Start the runner manually with:"
        echo "  cd $RUNNER_DIR && ./run.sh"
    fi
fi

echo ""
echo "=============================================="
echo "Setup Complete!"
echo "=============================================="
echo ""
echo "To generate a briefing manually:"
echo "  cd $SCRIPT_DIR"
echo "  source .venv/bin/activate"
echo "  python generate_briefing_cli.py"
echo ""
echo "Your Claude Max subscription will be used - no API costs!"
echo ""
if [[ "$SETUP_RUNNER" =~ ^[Yy] ]]; then
    echo "GitHub Actions will run automatically every Monday at 8 AM UTC."
    echo ""
fi
