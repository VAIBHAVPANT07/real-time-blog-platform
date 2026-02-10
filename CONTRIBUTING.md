# Contributing to Real-Time Blog Platform

Thank you for your interest in contributing! Here's how you can help.

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Help others learn and grow

## Getting Started

1. **Fork the repository**
```bash
git clone https://github.com/yourusername/blog-platform.git
cd blog-platform
```

2. **Create a feature branch**
```bash
git checkout -b feature/your-feature-name
```

3. **Set up development environment**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

4. **Make your changes**
- Write clean, readable code
- Follow PEP 8 style guide
- Add docstrings to functions and classes
- Write tests for new features

5. **Run tests**
```bash
python manage.py test
coverage run --source='.' manage.py test
coverage report
```

6. **Commit changes**
```bash
git add .
git commit -m "Clear description of changes"
```

7. **Push to your fork**
```bash
git push origin feature/your-feature-name
```

8. **Create a Pull Request**
- Provide a clear description
- Reference any related issues
- Include before/after screenshots if applicable

## Development Guidelines

### Code Style
- Use meaningful variable names
- Keep functions small and focused
- Add comments for complex logic
- Follow Django best practices

### Database
- Always use migrations for schema changes
- Test migrations on clean database
- Keep migrations small and focused

### API Design
- Use RESTful principles
- Consistent naming conventions
- Proper HTTP status codes
- Adequate error messages

### Testing
- Unit tests for models
- Integration tests for APIs
- Test edge cases
- Aim for >80% coverage

## Feature Requests

1. Check existing issues first
2. Provide clear use case
3. Include examples/mockups
4. Describe expected behavior

## Bug Reports

1. Describe the issue clearly
2. Provide reproduction steps
3. Include error messages/logs
4. Mention your environment (OS, Python version, etc.)

## Documentation

- Update README for major features
- Add docstrings to code
- Include API examples
- Document database schema changes

## Performance Guidelines

- Optimize database queries
- Use indexes appropriately
- Cache expensive operations
- Avoid N+1 queries

## Security

- Don't store secrets in code
- Validate all user inputs
- Use parametrized queries
- Report security issues privately

## Release Notes

When submitting a PR, include a brief note for release notes:
```
**Feature**: New analytics dashboard
- Added real-time data visualization
- Improved mobile responsiveness
```

## Questions?

- Create a GitHub Discussion
- Open an Issue with [QUESTION] tag
- Check existing documentation

---

**Thank you for contributing to make this project better! 🎉**
