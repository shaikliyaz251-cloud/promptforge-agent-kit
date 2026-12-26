# PromptForge Agent Kit

A small, local Python toolkit for creating, reviewing and comparing structured AI agent prompts.

Agent instructions often start as scattered text and become difficult to review, version or reuse. PromptForge Agent Kit turns a developer-authored JSON specification into a readable, model-independent system prompt. It is inspired by practical enterprise agent development and is implemented independently of any proprietary CRM or agent platform.

## Features

- A structured specification for roles, goals, instructions, examples and task-specific guardrails.
- Deterministic compilation into plain-text or Markdown-formatted system instructions.
- Explicit text, Markdown or JSON output contracts (including optional JSON Schema instructions).
- Static completeness suggestions and readable comparisons between prompt versions.
- No API keys, external dependencies or network access required to build or review prompts.

## Quick start

Requires Python 3.10 or newer. Run from the repository root:

```bash
python -m promptforge build examples/support_agent.json
python -m promptforge audit examples/support_agent.json
python -m promptforge build examples/documentation_agent.json -o documentation-prompt.md
python -m promptforge compare examples/support_agent.json examples/documentation_agent.json
python -m unittest discover -s tests -v
```

Optional local installation: `python -m pip install .`. Then the `promptforge` command is available.

## Build your own specification

Save as `my-agent.json`:

```json
{
  "role": "Documentation assistant",
  "objective": "Produce accurate documentation from supplied notes.",
  "audience": "Engineering teams",
  "context": "All drafts are reviewed before publication.",
  "instructions": ["Explain usage", "Identify missing information"],
  "guardrails": ["Do not invent API behavior"],
  "output_format": "markdown",
  "clarify_missing": true
}
```

Run `python -m promptforge build my-agent.json -o my-prompt.md`. Use the generated text as your model's system instructions, and send end-user messages separately.

## Python API

```python
from promptforge import PromptSpec, compile_prompt, audit_spec

spec = PromptSpec.from_dict({
    "role": "Support assistant",
    "objective": "Draft a reply for human review",
    "guardrails": ["Do not promise refunds"],
})
print(compile_prompt(spec))
print(audit_spec(spec))
```

## Limitations

This MVP compiles and reviews prompts; it does not generate prompts using an LLM, call a model provider, perform automated LLM evaluation, enforce JSON Schema, or guarantee prompt-injection resistance. Static review checks are heuristics, not model quality or security scores. Review generated instructions and validate model outputs separately before production use. Do not include credentials, private customer data or proprietary instructions in public examples.

## Roadmap

- Optional model-provider adapters for prompt suggestions.
- Test fixtures and runtime output validation.
- Evaluation datasets and repeatable experiments with different models.
- A wider library of reusable agent templates.

Contributions and constructive issue reports are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT. See [LICENSE](LICENSE).
