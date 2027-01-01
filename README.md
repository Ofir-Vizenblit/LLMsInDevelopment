# Course Assistant – MCP (Part 2)

A smart LLM-based course assistant that manages courses, assignments, deadlines, and notes in natural language. In Part 2, the 7 course-management tools are moved into a standalone **Model Context Protocol (MCP)** server so that any MCP-compatible client—a manual Python loop, a LangChain interactive chat agent, or Claude Desktop—can discover and invoke them.

## Project Structure

* `mcp_server.py` – The MCP server exposing the 7 tools (supports both `streamable-http` on port `8001` and `stdio` transports).
* `discover_tools.py` – Client that connects to the running MCP server and prints each tool's name, description, and JSON schema (Stage 2).
* `mcp_loop.py` – Manual tool-calling loop over MCP against the LLM API (Stage 3).
* `agent.py` – Interactive LangChain chat agent connected to the MCP server with conversation history (Stages 4–6).
* `data/courses.json` & `data/assignments.json` – Data files shared across all clients.
* `screenshots/` – Documentation screenshots (Stage 3 bug screenshot and Stage 6 Claude Desktop screenshots).
* `requirements.txt` – Python dependencies (including `mcp>=2,<3` and `langchain[mcp]>=1.4,<2`).
* `.gitignore` – Excludes `.env`, `.venv/`, `__pycache__/`, `data/notes.json`, and `.idea/`.
* `submission.pdf` – Part 1 submission sheet.
* `submission2.pdf` – Part 2 submission sheet (experiment results, bug documentation, and reflection questions).

## Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Ofir-Vizenblit/LLMsInDevelopment.git
   cd LLMsInDevelopment
   ```

2. **Create and activate a virtual environment:**
   ```bash
   py -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # Mac/Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   Verify the MCP installation:
   ```bash
   python -c "from mcp.server import MCPServer; from langchain.mcp import MCPAdapter; print('OK')"
   ```

4. **Configure your environment variables:**
   Create a `.env` file in the root directory (it is ignored by Git and never committed) and add your Google API key:
   ```env
   GOOGLE_API_KEY=your-key-here
   ```

## How to Run (in Order)

### Stages 1–3: `streamable-http` mode

1. **Start the MCP server (Terminal 1):**
   ```bash
   python mcp_server.py
   ```
   Keep this terminal running—the server listens on `http://localhost:8001/mcp`.

2. **Discover available tools (Terminal 2 – Stage 2):**
   ```bash
   python discover_tools.py
   ```

3. **Run the manual MCP tool-calling loop (Terminal 2 – Stage 3):**
   ```bash
   python mcp_loop.py
   ```

### Stages 4–6: Interactive LangChain Agent & `stdio` mode

4. **Run the LangChain interactive agent:**
   ```bash
   python agent.py
   ```
   Type `exit` to quit the chat loop.
   *(Note: In the final Stage 6a version, `agent.py` starts `mcp_server.py` automatically via `stdio`—make sure the manual HTTP server from Step 1 is stopped first.)*

5. **Connect to Claude Desktop (`stdio` – Stage 6b):**
   Open Claude Desktop → **Settings → Developer → Edit Config**, and add the following block to `claude_desktop_config.json` (updating the paths to match your machine):
   ```json
   {
     "mcpServers": {
       "courses": {
         "command": "C:\\...\\LLMsInDevelopment\\.venv\\Scripts\\python.exe",
         "args": ["C:\\...\\LLMsInDevelopment\\mcp_server.py", "stdio"]
       }
     }
   }
   ```
   *(On Mac/Linux, use `.venv/bin/python` as the command path.)*
   Fully quit and restart Claude Desktop to load the server.

## Authors
* Ofir Vizenblit
* Ori Schneider