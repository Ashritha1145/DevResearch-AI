# DevResearch AI

An AI-powered software engineering and repository intelligence platform designed to help developers understand, analyze and explore complex software repositories.

## Key Features

- GitHub repository analysis
- Automated source code extraction
- Interactive repository knowledge graphs
- Function call and dependency mapping
- AI-powered semantic code search
- Local generative AI assistant
- Static software verification
- Potential bug detection
- Code improvement suggestions
- Downloadable analysis reports
- Professional web dashboard

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | HTML, CSS, JavaScript |
| Code Analysis | Tree-sitter, Python AST |
| Embedding Model | MiniLM-L6-v2 |
| Generative AI | Qwen 2.5 Coder |
| AI Runtime | Ollama |
| Integration | GitHub REST API |

## System Architecture

GitHub Repository → Source Code Extraction → Static Analysis → Knowledge Graph → Semantic Search → Generative AI Assistant

## Getting Started

After installing the required dependencies, configuring GitHub authentication and setting up Ollama, start the backend from the `backend` directory:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001
```

Dashboard:

http://127.0.0.1:8001/api/repository/demo

API Documentation:

http://127.0.0.1:8001/docs

## Project Status

Functional MVP tested with multiple public Python repositories.

## Future Enhancements

- Autonomous bug fixing
- Automated test execution
- Multi-language support
- Persistent vector database
- Cloud deployment
- Advanced AI reasoning

## Limitations

Static analysis findings require manual review. AI-generated explanations may contain inaccuracies. This prototype is not a complete security audit or proof of software correctness.

## Vision

To build an intelligent software engineering platform that helps developers understand, maintain and improve software through artificial intelligence.

## Application Screenshots

### Repository Intelligence Dashboard

![Dashboard](dashboard.png)

### Interactive Knowledge Graph

![Knowledge Graph](knowledge-graph.png)

### Generative AI Assistant

![AI Assistant](ai-assistant.png)
## 🌐 Project Links

- [Project Website](https://ashritha1145.github.io/DevResearch-AI/)
- [GitHub Repository](https://github.com/Ashritha1145/DevResearch-AI)
- [Local AI Dashboard](http://127.0.0.1:8001/api/repository/demo)

> The AI dashboard requires the backend to be
> running locally. It is not hosted publicly.

