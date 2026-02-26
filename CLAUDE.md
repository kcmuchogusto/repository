# CLAUDE.md

This file provides guidance for AI assistants (including Claude) working in this repository.

## Repository Overview

- **Repository**: `kcmuchogusto/repository`
- **Status**: Newly initialized project
- **Last updated**: 2026-02-26

## Project Structure

This repository is in its initial setup phase. As the project evolves, this section should be updated to reflect the directory layout, key modules, and architectural decisions.

```
repository/
├── CLAUDE.md          # AI assistant guidance (this file)
└── ...                # Project files to be added
```

## Development Workflow

### Getting Started

1. Clone the repository
2. Check out or create your feature branch
3. Install dependencies (update this section once a package manager is chosen)
4. Make changes and test locally
5. Commit with clear, descriptive messages
6. Push and open a pull request

### Branch Naming

- Feature branches: `feature/<description>`
- Bug fixes: `fix/<description>`
- Documentation: `docs/<description>`
- AI-generated branches: `claude/<description>-<session-id>`

### Commit Messages

- Use imperative mood (e.g., "Add feature" not "Added feature")
- Keep the subject line under 72 characters
- Provide a body for non-trivial changes explaining the "why"
- Reference issue numbers when applicable (e.g., "Fix #123")

## Conventions for AI Assistants

### General Principles

- **Read before writing**: Always read existing files before modifying them to understand context and conventions
- **Minimal changes**: Only make changes that are directly requested or clearly necessary
- **No over-engineering**: Keep solutions simple; avoid adding features, abstractions, or "improvements" beyond what was asked
- **Preserve style**: Match the existing code style, formatting, and patterns in the project
- **Test your changes**: Run any available test suites after making changes

### Code Quality

- Follow existing linter and formatter configurations when present
- Do not introduce new dependencies without clear justification
- Write self-documenting code; add comments only where logic is non-obvious
- Do not add type annotations, docstrings, or comments to code you did not change

### Safety

- Never commit secrets, API keys, or credentials
- Do not modify CI/CD pipelines, deployment configs, or infrastructure without explicit approval
- Avoid destructive git operations (force push, hard reset) unless explicitly requested
- Be cautious with operations that affect shared state (pushing, creating PRs, modifying issues)

### File Operations

- Prefer editing existing files over creating new ones
- Do not create documentation files unless explicitly requested
- Clean up temporary or generated files before committing

## Testing

_Update this section once a testing framework is configured._

- Run the full test suite before pushing changes
- Add tests for new functionality
- Ensure existing tests still pass after modifications

## Build & Run

_Update this section once build tooling is configured._

## Dependencies

_Update this section once a package manager and dependency file are added._

## Environment Setup

_Update this section with environment variable requirements, `.env` file patterns, and any required external services._

## Key Files Reference

| File | Purpose |
|------|---------|
| `CLAUDE.md` | AI assistant guidance and project documentation |

_Expand this table as the project grows._
