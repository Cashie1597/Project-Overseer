<p align="center">
  <img src="assets/logo.svg" alt="Project OVERSEER Logo" width="800"/>
</p>

# Project OVERSEER

**The Autonomous Operating Layer // Rose Pine Specialist Console**

Project OVERSEER is a high-performance system optimization and tracking suite for macOS. It provides a pure CLI command environment for monitoring real-time vitals, performing dry-run storage purges, and analyzing disk sectors—all wrapped in a premium, calm "Rose Pine" aesthetic.

---

## ◉⟡ The Architecture
OVERSEER operates on three layers to ensure your Mac's performance is always optimized:

1. **The Brain (Daemon):** A background heuristic engine (`overseerd.sh`) that constantly monitors RAM and Storage. It logs telemetry and dynamically adjusts thresholds based on CPU load.
2. **The Tactical CLI:** A Python-based terminal tool (`overseer.py`) that serves as your Mission Control.
3. **The Data Bridge:** A zero-dependency JSON state repository (`data.json`) that keeps the daemon and the CLI in perfect sync.

## 🚀 Features
*   **Interactive Mission Control:** A robust, number-based menu to navigate the suite quickly.
*   **Live Status Board:** Real-time telemetry HUD featuring the **'Hog-Hunter'**—a live tracker of your top CPU/RAM-consuming processes.
*   **Safe-Strike Protocol:** Secure, surgical storage optimization. By default, it runs in "Observe Only" (dry-run) mode, scanning caches (Xcode, System Logs, Slack, Spotify, etc.) and calculating recoverable space without deleting anything.
*   **Sector Analysis (Deep Explorer):** An interactive terminal file manager. Run `overseer scan` to drill down into your Desktop, Disk, or custom paths to find exactly what is eating your space.
*   **Process Intervention:** Use `overseer kill` to surgically terminate runaway processes directly from the UI. Requires `sudo` verification.
*   **Lens Companion:** The interface features a subtle, animated startup scan from your terminal companion, Lens (`◉⟡`).

## 🛠️ Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/Cashie1597/Project-Overseer.git
   cd Project-Overseer
   ```
2. Run the installation script to set permissions, establish command aliases, and start the daemon:
   ```bash
   ./install.sh
   ```
3. Restart your terminal (or run `source ~/.zshrc`).

## 💻 Usage

Launch the interactive Main Menu:
```bash
overseer
```

### Direct Commands:
*   `overseer status` - Launch the live monitoring board.
*   `overseer strike` - Initiate deep-app cache cleanup scan (dry-run).
*   `overseer scan` - Recursive sector analysis (defaults to home dir).
*   `overseer kill [PID]` - Tactical process termination.
*   `overseer report` - Get an instant, one-shot telemetry readout.

## 🛡️ Security Promise
OVERSEER is built with safety first. Destructive commands (Cleanup, Kill) are gated behind strict system `sudo` verification. Cache purges default to 'Observe Only' mode, and no blind `rm -rf` commands are executed against unpredictable directories.

---
*Created for terminal dominance.*