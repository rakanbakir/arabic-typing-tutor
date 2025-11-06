# Contributing to Arabic Typing Tutor

Thank you for your interest in contributing to the Arabic Typing Tutor! We welcome contributions from the community.

## Ways to Contribute

### 🐛 Bug Reports
- Use the [GitHub issue tracker](https://github.com/rakanbakir/arabic-typing-tutor/issues)
- Include detailed steps to reproduce the bug
- Include system information (OS, Python version, etc.)
- Include error logs if available

### 💡 Feature Requests
- Use the [GitHub issue tracker](https://github.com/rakanbakir/arabic-typing-tutor/issues)
- Provide detailed use case descriptions
- Include mockups or examples when possible

### 🛠️ Code Contributions
- Fork the repository
- Create a feature branch from `main`
- Make your changes
- Test thoroughly
- Submit a pull request

## Development Setup

1. **Clone and setup**:
   ```bash
   git clone https://github.com/rakanbakir/arabic-typing-tutor.git
   cd arabic-typing-tutor
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Run tests** (if available):
   ```bash
   python -m pytest
   ```

3. **Run the application**:
   ```bash
   python main.py
   ```

## Code Style Guidelines

### Python Style
- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) style guidelines
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions small and focused

### Commit Messages
- Use clear, descriptive commit messages
- Start with a verb (Add, Fix, Update, etc.)
- Keep the first line under 50 characters
- Add detailed description if needed

Example:
```
Add Arabic keyboard layout validation

- Add input validation for Arabic characters
- Improve error handling for invalid keystrokes
- Update keyboard widget to show validation feedback
```

## Testing

- Test your changes on multiple platforms if possible
- Ensure the application starts without errors
- Test core functionality (typing, progress saving, analytics)
- Check for performance regressions

## Documentation

- Update README.md if you add new features
- Add docstrings to new functions
- Update comments in code changes
- Keep documentation current

## Areas for Contribution

### Content Development
- Add more Arabic lesson content
- Create specialized lessons (business, academic, etc.)
- Include regional dialect variations

### Feature Enhancements
- Additional keyboard layouts
- Advanced statistics and insights
- Cloud synchronization
- Multi-language UI support

### Technical Improvements
- Unit test coverage
- Performance optimizations
- Cross-platform compatibility
- Mobile/web versions

## Code Review Process

1. All pull requests will be reviewed by maintainers
2. Reviewers may request changes
3. Once approved, your PR will be merged
4. Your contribution will be acknowledged

## License

By contributing to this project, you agree that your contributions will be licensed under the same MIT License that covers the project.

## Questions?

Feel free to open an issue or discussion if you have questions about contributing!