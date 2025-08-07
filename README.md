# Agentic AI Boilerplate

A modular and extensible boilerplate for building multi-agent AI systems using CrewAI framework.

## 🚀 Features

- **Multi-Agent System**: Support for multiple specialized agents with distinct roles and goals
- **Modular Architecture**: Easy to extend with new agents, tools, and memory systems
- **Memory Management**: Vector-based and JSON-based memory options
- **Built-in Tools**: File operations, web search, shell commands, and more
- **CLI Interface**: Command-line interface for easy interaction
- **Type Safety**: Full type hints throughout the codebase
- **Testing**: Comprehensive test suite included

## 📁 Project Structure

```
AgenticAI-Boilerplate/
├── agents/                 # Agent definitions
│   ├── __init__.py
│   ├── agent_base.py      # Base agent class
│   ├── researcher.py      # Research specialist agent
│   └── developer.py       # Development specialist agent
├── tools/                 # Tool implementations
│   ├── __init__.py
│   ├── tool_base.py       # Base tool class
│   ├── file_tool.py       # File operations
│   ├── web_search_tool.py # Web search capabilities
│   └── shell_tool.py      # Shell command execution
├── memory/                # Memory management
│   ├── __init__.py
│   ├── memory_base.py     # Base memory interface
│   ├── vector_memory.py   # Vector-based memory
│   └── json_memory.py     # JSON-based memory
├── config/                # Configuration files
│   ├── __init__.py
│   └── settings.py        # Application settings
├── tests/                 # Test suite
│   ├── __init__.py
│   ├── test_agents.py
│   ├── test_tools.py
│   └── test_memory.py
├── requirements.txt       # Python dependencies
├── pyproject.toml        # Poetry configuration
├── run.py                # Main entry point
└── README.md
```

## 🛠 Setup

### Option 1: Using Poetry (Recommended)

```bash
# Install poetry if you haven't already
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Activate virtual environment
poetry shell
```

### Option 2: Using pip and virtualenv

```bash
# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 🔧 Configuration

1. Copy `.env.example` to `.env` and configure your API keys:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your API keys:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   SERPER_API_KEY=your_serper_api_key_here
   ```

## 🚀 Usage

### Basic Usage

```bash
# Run with a simple goal
python run.py --goal "Research the latest trends in AI and create a summary report"

# Specify agent type
python run.py --goal "Build a Python web scraper" --agent-type developer

# Use specific memory type
python run.py --goal "Analyze user feedback" --memory-type vector

# Verbose output
python run.py --goal "Create a project plan" --verbose
```

### Advanced Usage

```python
from agents.researcher import ResearcherAgent
from tools.web_search_tool import WebSearchTool
from memory.vector_memory import VectorMemory

# Create custom agent setup
memory = VectorMemory()
tools = [WebSearchTool()]
agent = ResearcherAgent(memory=memory, tools=tools)

# Run specific task
result = agent.execute_goal("Research quantum computing applications")
```

## 🧪 Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_agents.py

# Run with coverage
pytest --cov=agents --cov=tools --cov=memory
```

## 📝 Adding New Components

### Adding a New Agent

1. Create a new file in `agents/` directory
2. Inherit from `AgentBase`
3. Implement required methods
4. Register in `agents/__init__.py`

### Adding a New Tool

1. Create a new file in `tools/` directory
2. Inherit from `ToolBase`
3. Implement the `_run` method
4. Register in `tools/__init__.py`

### Adding a New Memory System

1. Create a new file in `memory/` directory
2. Inherit from `MemoryBase`
3. Implement required methods
4. Register in `memory/__init__.py`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.
