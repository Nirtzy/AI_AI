# AI Agent System - Multi-Agent Code Generation Pipeline

An intelligent multi-agent system inspired by AgentMesh that takes high-level software requirements and produces complete, tested, and reviewed code modules using GPT-4.

## 🚀 Features

- **4-Agent Pipeline**: Planner → Coder → Debugger → Reviewer
- **Intelligent Task Breakdown**: Automatically splits complex requirements into manageable subtasks
- **Code Generation**: Produces working Python code for each subtask
- **Automated Debugging**: Analyzes code for syntax errors, logical issues, and improvements
- **Quality Review**: Provides comprehensive code quality assessment and scoring
- **File Management**: Automatically saves generated code with proper naming
- **Dependency Tracking**: Generates requirements.txt for all needed packages

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Planner       │    │     Coder       │    │   Debugger      │    │   Reviewer      │
│   Agent         │───▶│     Agent       │───▶│     Agent       │───▶│     Agent       │
│                 │    │                 │    │                 │    │                 │
│ Breaks down     │    │ Writes Python   │    │ Finds bugs &    │    │ Reviews code    │
│ high-level      │    │ code for each   │    │ suggests fixes  │    │ quality &       │
│ requirements    │    │ subtask         │    │                 │    │ best practices  │
└─────────────────┘    └─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📦 Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd AI_AGENT
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

## 🔑 Configuration

Create a `.env` file in the project root:

```env
# OpenAI API Key - get this from https://platform.openai.com/api-keys
OPENAI_API_KEY=your_openai_api_key_here
```

## 🎯 Usage

### Basic Usage

```bash
python main.py "Build a Flask API for managing tasks"
```

### Example Commands

```bash
# Web Applications
python main.py "Create a simple blog with user authentication"

# Games
python main.py "Build a tic-tac-toe game with AI opponent"

# APIs
python main.py "Design a REST API for inventory management"

# Data Processing
python main.py "Create a CSV data processor with validation"
```

### Sample Output

```
🚀 Starting AgentMesh Pipeline
Task: Build a Flask API for managing tasks

📋 Phase 1: Planning
✅ Planning completed!
Generated 8 subtasks:
  1. Set up project structure with Flask application
  2. Create Task model with SQLAlchemy
  3. Implement CRUD API endpoints
  ...

💻 Phase 2: Coding
✅ Coding completed!
Generated code for 8 subtasks

🔍 Phase 3: Debugging
✅ Debugging completed!
Average code quality: 7.7/10

📝 Phase 4: Review
✅ Review completed!
Final assessment: Production-ready code with minor improvements suggested

Save generated code to files? (y/N): y
```

## 📁 Project Structure

```
AI_AGENT/
├── main.py                 # Main entry point
├── requirements.txt        # Python dependencies
├── .env                   # Environment variables (not tracked)
├── .gitignore            # Git ignore rules
├── README.md             # This file
├── agents/               # Agent implementations
│   ├── __init__.py
│   ├── planner_agent.py  # Task breakdown agent
│   ├── coder_agent.py    # Code generation agent
│   ├── debugger_agent.py # Code analysis agent
│   └── reviewer_agent.py # Code review agent
└── generated_code/       # Output directory
    ├── *.py             # Generated Python files
    ├── requirements_generated.txt
    ├── debug_report.txt
    └── review_report.txt
```

## 🤖 Agent Details

### 🧠 Planner Agent
- Analyzes high-level requirements
- Breaks down complex tasks into manageable subtasks
- Provides structured roadmap for implementation

### 💻 Coder Agent
- Generates clean, working Python code
- Follows best practices and PEP 8 standards
- Creates modular, well-documented functions and classes

### 🔍 Debugger Agent
- Performs static code analysis
- Identifies syntax errors, logical issues, and potential bugs
- Suggests improvements and fixes
- Provides quality scoring (1-10 scale)

### 📝 Reviewer Agent
- Comprehensive code quality assessment
- Reviews architecture, readability, and maintainability
- Suggests optimizations and best practices
- Provides final production-readiness evaluation

## 🛠️ Technologies Used

- **Python 3.12+** - Core programming language
- **OpenAI GPT-4** - Large Language Model for code generation
- **python-dotenv** - Environment variable management
- **Modular Architecture** - Clean, maintainable agent system

## 📊 Generated Project Examples

The system has successfully generated complete projects including:

- **Flask APIs** with CRUD operations, database models, and testing
- **Tic-Tac-Toe Games** with AI opponents using minimax algorithm  
- **Task Management Systems** with user authentication and data persistence
- **Web Scrapers** with error handling and data validation

## 🔄 Development Workflow

1. **Input**: Provide high-level requirement
2. **Planning**: System breaks down into subtasks
3. **Coding**: Generate Python code for each subtask
4. **Debugging**: Analyze and score code quality
5. **Review**: Final assessment and recommendations
6. **Output**: Complete project files ready for use

## 🎯 Use Cases

- **Rapid Prototyping**: Quickly generate MVP applications
- **Learning Tool**: Study well-structured code examples
- **Code Review Training**: Learn from AI-generated quality assessments
- **Project Scaffolding**: Generate boilerplate code for new projects
- **Portfolio Development**: Create diverse coding examples

## 🚀 Future Enhancements

- [ ] Integration with more LLM providers (Claude, Gemini)
- [ ] Web UI for easier interaction
- [ ] Code execution and testing automation
- [ ] Version control integration
- [ ] Custom agent configurations
- [ ] Multi-language support (JavaScript, Java, etc.)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👤 Author

**Danil Karpov** - *Backend Python Developer*

- Demonstrated expertise in AI agent orchestration
- Multi-agent system architecture
- LLM integration and prompt engineering
- Clean code generation and automated quality assessment

## 🙏 Acknowledgments

- Inspired by the AgentMesh framework
- Powered by OpenAI GPT-4
- Built as a portfolio project demonstrating middle+ level Python development skills

---

*This project showcases advanced Python development skills including AI integration, system architecture, and automated code generation - perfect for demonstrating capabilities to potential employers in 2025.*
