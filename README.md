# Second Brain KMS

The Second Brain Knowledge Management System is an automated workflow that ingests, chunks, and extracts high-density insights from raw notes and transcripts using AI, then embeds and stores those insights in a Supabase pgvector database.

This repository also contains a Model Context Protocol (MCP) Server (`mcp_server.py`) that allows any AI agent (like Claude Code, Cursor, or Antigravity) to semantically search your Second Brain.

## Using the MCP Server on Another Machine

You can easily connect AI agents on other computers (like a laptop or an Ubuntu Single-Board Computer like a KickPi K2B) to your Second Brain. You only need the Python script, the dependencies, and your Supabase credentials.

### 1. Clone the Repository
Clone this repo onto the target machine:
```bash
git clone https://github.com/matteo1123/SecondBrainKMS.git
cd SecondBrainKMS
```

### 2. Set Up the Python Environment
Create a virtual environment and install the required dependencies:
```bash
# On Ubuntu/Linux/macOS
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

*(Note: The first time you run the search, it will take 15-30 seconds to download the 80MB `all-MiniLM-L6-v2` embedding model from HuggingFace to your local cache. Subsequent searches will be instant.)*

### 3. Add Your Supabase Credentials
Create a `.env` file in the root of the `SecondBrainKMS` folder with your credentials. **(This file is gitignored and will stay securely on your local machine).**
```env
SUPABASE_URL=your_project_url
SUPABASE_KEY=your_service_role_or_anon_key
```

### 4. Configure Your AI Agent
Add the MCP server to your agent's configuration file.
- **Antigravity:** `~/.gemini/antigravity/mcp_config.json`
- **Claude Code:** `~/.claude/claude_code_config.json`
- **Cursor:** `.cursor/mcp.json` (or via the Cursor GUI)

Here is the configuration block for **Linux/macOS**:
```json
{
  "mcpServers": {
    "second-brain-kms": {
      "command": "/absolute/full/path/to/SecondBrainKMS/venv/bin/python",
      "args": [
        "/absolute/full/path/to/SecondBrainKMS/mcp_server.py"
      ],
      "env": {}
    }
  }
}
```

*For Windows, use the `venv\\Scripts\\python.exe` path instead.*

Once configured, the agent will have a `search_second_brain` tool available to dynamically seek and retrieve insights from your database!
