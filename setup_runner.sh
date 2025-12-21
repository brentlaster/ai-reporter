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
