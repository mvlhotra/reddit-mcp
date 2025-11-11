# Reddit Insight MCP

A Claude MCP (Model Context Protocol) server that connects to the Reddit API via RedditWarp to analyze real user discussions for health and lifestyle pain points.

## 🔍 What It Does

- Authenticates using your Reddit Client ID and Secret
- Pulls live data from Reddit (posts + comments)
- Automatically groups insights into:
  - Recurring Frustrations
  - Failed Solutions
  - Wish Lists
  - Breaking Points
  - Hidden Friction

This MCP is designed for Claude Desktop, enabling direct research queries inside Claude conversations.

## ⚙️ Installation

1. Clone the repo:

```bash
git clone https://github.com/<your-username>/reddit-mcp.git
cd reddit-mcp
```

2. Create and activate a Python environment:

```bash
python3.12 -m venv venv
source venv/bin/activate
```

3. Install dependencies:

```bash
pip install fastmcp redditwarp python-dotenv
```

4. Create a `.env` file in the project root:

```env
REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret
```

5. Run the MCP server:

```bash
python server.py
```

If it starts silently and waits, the server is running correctly.

## 💡 Integrate with Claude Desktop

Open:

```bash
open "~/Library/Application Support/Claude/claude_desktop_config.json"
```

Add this under `mcpServers`:

```json
{
  "mcpServers": {
    "reddit_insight": {
      "command": "/Users/nik/reddit-mcp/venv/bin/python3.12",
      "args": ["/Users/nik/reddit-mcp/server.py"]
    }
  }
}
```

Restart Claude Desktop.

Go to Settings → Developer → MCP Servers and confirm:

**reddit_insight** — Connected

## 🧠 Example Claude Prompt

Use `reddit_insight.reddit_research` to analyze `r/AskWomenOver30`, `r/menopause`, and `r/postpartum` for the keywords `["fatigue", "energy", "libido"]`.

Summarize emotional pain points, failed solutions, and hidden friction.

## 🧰 Project Structure

```
reddit-mcp/
├── server.py          # MCP server logic (RedditWarp + FastMCP)
├── .env               # Private Reddit credentials (not committed)
├── .gitignore         # Excludes venv and secrets
└── venv/              # Virtual environment
```

## 🛡️ Security

- Your `.env` file is excluded via `.gitignore`
- Never commit credentials or access tokens
- Only the Reddit app's public client ID and secret are needed for read-only access

## 📝 License

MIT License © 2025
