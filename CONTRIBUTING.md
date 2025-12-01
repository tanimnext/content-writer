# Contributing to Ez Writer

First off, thank you for considering contributing to Ez Writer! It's people like you that make Ez Writer such a great tool.

## Code of Conduct

This project and everyone participating in it is governed by our Code of Conduct. By participating, you are expected to uphold this code.

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check the existing issues as you might find out that you don't need to create one. When you are creating a bug report, please include as many details as possible:

* **Use a clear and descriptive title**
* **Describe the exact steps to reproduce the problem**
* **Provide specific examples to demonstrate the steps**
* **Describe the behavior you observed after following the steps**
* **Explain which behavior you expected to see instead and why**
* **Include screenshots if possible**
* **Include your environment details** (OS, Python version, etc.)

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, please include:

* **Use a clear and descriptive title**
* **Provide a step-by-step description of the suggested enhancement**
* **Provide specific examples to demonstrate the steps**
* **Describe the current behavior and explain which behavior you expected to see instead**
* **Explain why this enhancement would be useful**

### Pull Requests

* Fill in the required template
* Do not include issue numbers in the PR title
* Follow the Python style guide (PEP 8)
* Include thoughtful comments in your code
* End all files with a newline
* Update documentation as needed

## Development Process

### Setting Up Your Development Environment

1. **Fork the repository**
   ```bash
   git clone https://github.com/yourusername/ez-writer.git
   cd ez-writer
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r ez_writer/requirements.txt
   ```

4. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

### Making Changes

1. **Write clean, readable code**
   - Follow PEP 8 style guide
   - Use meaningful variable and function names
   - Add docstrings to functions and classes
   - Keep functions focused and small

2. **Test your changes**
   - Test manually through the web interface
   - Ensure existing functionality still works
   - Test edge cases

3. **Commit your changes**
   ```bash
   git add .
   git commit -m "Add feature: description of your feature"
   ```

### Commit Message Guidelines

* Use the present tense ("Add feature" not "Added feature")
* Use the imperative mood ("Move cursor to..." not "Moves cursor to...")
* Limit the first line to 72 characters or less
* Reference issues and pull requests liberally after the first line

Examples:
```
Add support for custom AI prompts
Fix WordPress authentication issue
Update documentation for API configuration
```

### Submitting a Pull Request

1. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```

2. **Open a Pull Request**
   - Go to the original repository
   - Click "New Pull Request"
   - Select your fork and branch
   - Fill in the PR template with details

3. **Wait for review**
   - Respond to feedback
   - Make requested changes
   - Push updates to your branch

## Code Style

### Python

* Follow PEP 8
* Use 4 spaces for indentation
* Maximum line length: 100 characters
* Use type hints where appropriate
* Add docstrings to all functions

Example:
```python
def generate_article(keyword: str, word_count: int = 1500) -> dict:
    """
    Generate an article based on the given keyword.
    
    Args:
        keyword: The main topic keyword
        word_count: Target word count for the article
        
    Returns:
        Dictionary containing article content and metadata
    """
    # Implementation here
    pass
```

### HTML/CSS/JavaScript

* Use 2 spaces for indentation
* Use meaningful class and ID names
* Keep JavaScript modular
* Comment complex logic

## Adding New Features

### Adding a New Article Type

1. **Create a new module** in `ez_writer/`
   ```python
   # ez_writer/new_article_type.py
   def generate_articles(keywords, ...):
       # Implementation
       pass
   ```

2. **Add route in app.py**
   ```python
   @app.route('/new_article_type')
   def new_article_type_page():
       return render_template('new_article_type.html')
   ```

3. **Create template** in `templates/`
   ```html
   <!-- templates/new_article_type.html -->
   {% extends "base.html" %}
   {% block content %}
   <!-- Your content -->
   {% endblock %}
   ```

4. **Add navigation link** in `base.html`

5. **Update documentation** in README.md and CLAUDE.MD

### Adding a New AI Provider

1. **Add configuration** in `load_config()` function
2. **Implement provider logic** in `generate_ai_content()` function
3. **Add UI controls** in `settings.html`
4. **Update documentation**

## Testing

Currently, testing is manual through the web interface. When contributing:

1. Test your changes thoroughly
2. Test on different browsers if UI changes
3. Test with different AI providers
4. Test WordPress integration
5. Check for console errors
6. Verify logs are informative

## Documentation

* Update README.md for user-facing changes
* Update CLAUDE.MD for technical details
* Add inline comments for complex logic
* Update docstrings when changing function signatures

## Questions?

Feel free to open an issue with the "question" label if you have any questions about contributing!

## Recognition

Contributors will be recognized in the project README and release notes.

Thank you for contributing to Ez Writer! 🎉
