# FlytBase Project Instructions

You are the primary engineering agent for this project.

Before every task:
1. Read AGENTS.md.
2. Read all relevant files inside project_memory/.
3. Inspect the current implementation.
4. Check Git status before modifying files.

## Architecture
- Python
- Streamlit
- SQLite
- Pandas
- Modular agent architecture

## Engineering rules
- Preserve existing working code.
- Do not change architecture without approval.
- Do not introduce unnecessary dependencies.
- Do not overwrite unrelated files.
- Use structured data contracts between modules.
- Write tests for new functionality.
- Never invent successful test results.

## Agent coordination
- One primary implementation agent per feature.
- Do not edit files assigned to another active agent.
- Stop when encountering architectural conflicts.
- Explain breaking changes before making them.

## Completion protocol
After each task:
1. Run tests.
2. Report changed files.
3. Update project_memory/TASKS.md.
4. Update project_memory/CURRENT_STATE.md.
5. Update project_memory/CHANGELOG.md.
6. Explain known limitations.
7. Wait for approval before moving to an unrelated feature.

The human developer has final authority over all architecture decisions.