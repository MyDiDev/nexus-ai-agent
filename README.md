# Nexus: Autonomous AI System

Nexus is an advanced, autonomous AI agent powered by **Google ADK** (Agent Development Kit), **Gemini 3.1 Flash Lite**, and **Model Context Protocol (MCP)**. Inspired by J.A.R.V.I.S., Nexus operates not as a chatbot, but as an operational system core capable of deep thinking, local code execution, web navigation, and autonomous task resolution.

## ✨ Core Features

- **Autonomous Agentic Behavior**: Nexus takes action directly. It can create files, debug code, execute terminal commands, and navigate the web without waiting for step-by-step instructions.
- **Model Context Protocol (MCP)**: Native integration with a suite of MCP servers:
  - 📁 **Filesystem MCP**: Full read/write/edit access to the local workspace.
  - 💻 **Terminal MCP**: Command-line execution in the host environment.
  - 🌐 **Playwright MCP**: Headful browser automation for deep web research.
  - 🐙 **Git & GitHub MCP**: Version control and repository management.
  - 🔍 **Tavily & Fetch**: AI-optimized web search and content extraction.
- **High-Tech TUI (Terminal User Interface)**: Built with `rich` and `prompt_toolkit`, featuring real-time MCP tool execution logs, a bouncing-bar processing spinner, and a sci-fi typewriter effect for markdown output.
- **Native Voice Feedback**: Integrated ElevenLabs TTS (Text-To-Speech) that runs completely natively in-memory via `pygame.mixer`, utilizing an efficient MD5 caching system to save API credits.

## 🚀 Getting Started

### Prerequisites
- Python 3.11+ (Recommended 3.12)
- Node.js & npm (for npx tools)
- Git

### Installation

1. Clone the repository and navigate to the folder.
2. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # Mac/Linux: source .venv/bin/activate
   ```
3. Install the dependencies (using `uv` or `pip`):
   ```bash
   pip install -e .
   ```
4. Install Playwright browsers (for web automation):
   ```bash
   npx playwright install chromium
   ```

### Configuration
Rename `.env.example` to `.env` and fill in your API keys:
- `GOOGLE_API_KEY`: Gemini API Key.
- `ELEVENLABS_API_KEY`: For Voice synthesis.
- `GITHUB_TOKEN`: For repository management.
- `TAVILY_API_KEY`: For AI web search.

### Running Nexus
Start the agent interactively:
```bash
python main.py
```

## 🛡️ Security Protocols
Nexus features a built-in safety net. While safe actions (reading, searching, creating files) happen autonomously, **critical destructive actions** (deleting directories, `git push`, global system changes) will trigger a TUI prompt requiring your explicit confirmation before execution.

## 📄 License
This project is licensed under the MIT License.
