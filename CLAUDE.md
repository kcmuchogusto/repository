# CLAUDE.md

This file provides guidance for AI assistants (including Claude) working in this repository.

## Repository Overview

- **Repository**: `kcmuchogusto/repository`
- **Status**: Newly initialized project (no application code, build system, or dependencies yet)
- **Default branch**: `master`
- **Last updated**: 2026-03-13

## Project Structure

The repository is in its initial setup phase. Currently it contains only this guidance file.

```
repository/
└── CLAUDE.md          # AI assistant guidance (this file)
```

As the project grows, update this section to reflect the directory layout, key modules, and architectural decisions.

## Development Workflow

### Getting Started

1. Clone the repository
2. Check out or create your feature branch
3. Make changes and test locally
4. Commit with clear, descriptive messages
5. Push and open a pull request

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

_No testing framework is configured yet._ When one is added, update this section with:

- How to run the test suite
- Test file naming conventions
- Coverage requirements

General rules:
- Run the full test suite before pushing changes
- Add tests for new functionality
- Ensure existing tests still pass after modifications

## Build & Run

_No build tooling is configured yet._ Update this section once a build system, language runtime, or framework is chosen.

## Dependencies

_No package manager or dependency file exists yet._ Update this section once dependencies are introduced.

## Environment Setup

_No environment configuration is required yet._ Update this section with environment variable requirements, `.env` file patterns, and any required external services as they are added.

## Key Files Reference

| File | Purpose |
|------|---------|
| `CLAUDE.md` | AI assistant guidance and project documentation |

_Expand this table as the project grows._
