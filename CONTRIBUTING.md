# Contributing Guidelines — A.E.G.I.S. Hyperion

Thank you for your interest in contributing to A.E.G.I.S. Hyperion!

## 1. Code Standards
- Python code must comply with **PEP 8** style guidelines.
- Use strict type annotations (*Type Hints*) on all functions, methods, and return values.
- Follow SOLID design principles and single-responsibility modularity.
- Include PEP 257 docstrings for all new modules, classes, and tool functions.

## 2. Agent Development
New agents must inherit from `core.agent_base.BaseAgent` and register tools dynamically using `self.register_tool(...)`.

## 3. Testing
- All new features and bug fixes must include unit tests in `tests/unit/` or integration tests in `tests/integration/`.
- Run the full test suite before opening a Pull Request:
  ```bash
  python3 -m unittest discover -s tests -p "test_*.py" -v
  ```

## 4. Pull Request Workflow
1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/agent-enhancement`).
3. Commit changes using semantic commit messages (`git commit -m "feat(core): enhance event bus throughput"`).
4. Push your branch (`git push origin feature/agent-enhancement`).
5. Open a Pull Request detailing the changes, motivation, and test verification.
