# Inventra Development Standards

## Python conventions

- Use Python 3.12 as the development baseline unless the project manifest specifies otherwise.
- Use 4-space indentation and UTF-8 source files.
- Follow PEP 8 for layout and PEP 484-compatible type hints for public interfaces.
- Use `snake_case` for modules, functions, variables, and repository methods.
- Use `PascalCase` for classes.
- Use `UPPER_Snake_Case` for module constants.
- Keep public Qt classes and slots understandable, with descriptive names.
- Prefer small modules and functions with one clear responsibility.
- Avoid circular imports.

## File organization

- Place importable application code below `inventra`.
- Keep startup in `inventra/app` and support `python -m inventra`.
- Put Qt widgets under `inventra/presentation`.
- Put use cases under `inventra/application`.
- Put entities and domain rules under `domain`.
- Put database and repositories under `infrastructure`.
- Put tests under `tests`, mirroring source modules.
- Keep documentation under `docs`.
- Do not mix SQL, UI widgets, and business rules in the same module.

## Dependency management

- Declare runtime and development dependencies in `pyproject.toml` or a similarly single-source project manifest.
- Generate a lock or reproducible export only after the package workflow is approved.
- Do not rely on packages that exist only in the developer's global environment.
- Separate runtime dependencies from test and packaging dependencies.

## Error handling

- Use domain-specific exceptions for expected business failures.
- Do not suppress exceptions.
- Catch exceptions at the narrowest UI or infrastructure boundary.
- Roll back database transactions after any failed operation.
- Show the user concise recovery information.
- Log exceptions with enough context to diagnose the issue.
- Avoid broad `except Exception` blocks unless the boundary is documented and the exception is re-raised or handled explicitly.

## Logging

- Use Python's standard `logging` package.
- Use `DEBUG`, `INFO`, `WARNING`, `ERROR`, and `CRITICAL` consistently.
- Log startup, database lifecycle, migration, use-case failures, and unexpected exceptions.
- Never log passwords or unnecessary personal or sensitive data.
- Keep one application logging configuration rather than configuring it independently in modules.

## Database access

- Create SQLite connections through one infrastructure function or factory.
- Enable foreign key enforcement.
- Begin and commit/roll back transactions explicitly.
- Use repository interfaces in services.
- Keep SQL out of Qt widgets and domain entities.
- Use parameterized queries or ORM operations; never interpolate user input into SQL.
- Add schema migrations for every database change.
- Create backup data before migrations in the final desktop deployment strategy.
- Use migrations and transactions that can be tested.

## UI reuse

- Reuse existing components before creating new widgets.
- Create reusable components only after a repeated pattern is verified.
- Keep data loading and mutations in services, not widget constructors.
- Keep Qt signal wiring in UI classes.
- Separate screen layout from long-running operations.
- Use consistent labels, confirmations, validation messages, and status feedback.
- Do not block the UI thread with database work or expensive processing.

## Documentation

- Update architecture documentation when module boundaries change.
- Document public classes and non-obvious domain rules.
- Keep comments for intent or constraints, not routine code.
- Update feature and progress documents when implementation status changes.
- Mark unverified behavior explicitly.
- Do not claim feature completion without source and tests.

## Testing

- Use pytest and pytest-qt only as project-declared dependencies.
- Unit test domain rules and services.
- Integration test SQLite repositories and migrations.
- UI test navigation and critical form behavior.
- Use temporary databases and fixtures; do not test against real user data.
- Test success, validation, rollback, and edge cases.
- Keep tests deterministic and independent.
- Add a focused test with every behavior or bug fix.

## Version control

- Keep commits small and coherent.
- Do not commit `.venv`, databases, logs, build output, secrets, or local configuration.
- Add generated database files only if a documented fixture requires it.
- Use clear commit messages describing behavior or architecture.
