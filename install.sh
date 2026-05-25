#!/bin/bash

# install.sh - Project OVERSEER Setup

echo "▲ INITIATING_OVERSEER_INSTALLATION..."

# 1. Set Permissions
chmod +x ~/Overseer/overseerd.sh
chmod +x ~/Overseer/overseer.py

# 2. Setup Aliases
if [[ $SHELL == *"zsh"* ]]; then
    PROFILE="$HOME/.zshrc"
elif [[ $SHELL == *"bash"* ]]; then
    PROFILE="$HOME/.bashrc"
fi

if ! grep -q "alias overseer=" "$PROFILE"; then
    echo "alias overseer='python3 ~/Overseer/overseer.py'" >> "$PROFILE"
    echo "▲ ALIAS_CREATED: 'overseer'"
fi

# 3. Start Daemon
pkill -f "overseerd.sh"
nohup ~/Overseer/overseerd.sh > /dev/null 2>&1 &
echo "▲ DAEMON_ACTIVE: PID $!"

echo "▲ INSTALLATION_COMPLETE. RESTART TERMINAL OR RUN 'source $PROFILE'."
