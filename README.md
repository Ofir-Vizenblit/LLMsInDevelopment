# Course Assistant – Tool Calling (Part 1)

A smart LLM-based course assistant that manages courses, assignments, deadlines, and notes in natural language using Tool Calling and LangChain.

## Project Structure

* `tools.py` – Defines the 7 tools (Python functions decorated with `@tool`, including type hints, docstrings, and deterministic validation).
* `manual_loop.py` – Manual implementation of the tool-calling loop against the LLM API.
* `agent.py` – Main LangChain agent that binds all tools and handles natural language requests.
* `data/courses.json` & `data/assignments.json` – Initial data files.
* `requirements.txt` – Python dependencies.
* `.gitignore` – Excludes `.env`, `.venv/`, `__pycache__/`, `data/notes.json`, and `.idea/`.
* `submission.pdf` – Completed submission sheet (experiment results, bug documentation, and reflection questions).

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

4. **Configure your environment variables:**
   Create a `.env` file in the root directory (it is ignored by Git and never committed) and add your API key:
   ```env
   ANTHROPIC_API_KEY=your-key-here
   ```
   *(If you are using a different provider/model, set the corresponding API key in `.env`.)*

## How to Run

* **Run tools directly (Stage 1 verification):**
  ```bash
  python tools.py
  ```

* **Run the manual tool-calling loop (Stage 2):**
  ```bash
  python manual_loop.py
  ```

* **Run the LangChain agent (Stages 3–6):**
  ```bash
  python agent.py
  ```

## Authors
* Ofir Vizenblit
* Ori Schneider
