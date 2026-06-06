# Goal Creator

Goal Creator is a Codex skill for turning prompt-like requests into durable goals with clear completion criteria.

It helps define:

- the desired final state
- the evidence needed to verify completion
- constraints and boundaries
- an iteration policy
- a clear blocked stop condition

## Files

- `SKILL.md`: skill instructions and examples
- `scripts/validate_goal_length.py`: validates that a goal is below Codex's character limit
- `agents/openai.yaml`: basic interface metadata

## Validation

```bash
python3 scripts/validate_goal_length.py 'Finish the migration, verified by tests.'
```
