# TokenZero

TokenZero is a small, deterministic command-line toolkit for preparing text and structured JSON before sending it to an AI model. Its first version has two explicit transforms: collapse adjacent identical log lines with a visible repeat marker, and retain selected dotted paths from a JSON object. It also measures UTF-8 size and can optionally count tokens with `tiktoken`.

## Why it exists

Large logs and tool responses often repeat the same lines or contain fields that are irrelevant to a specific task. TokenZero gives developers inspectable filters that run locally and do not call an AI service. Every transform reports byte counts; the tool does not claim semantic equivalence or a guaranteed token reduction.

## Install

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install .
```

Optional tokenizer counts:

```bash
pip install '.[tokens]'
```

## Quick start

```bash
cat application.log | tokenzero compact
tokenzero pick-json request.json model messages
cat request.json | tokenzero pick-json model messages.0.content
tokenzero measure request.json
```

`compact` only collapses adjacent byte-identical lines. It inserts a visible marker with the number of omitted occurrences; it is intended for context preparation, not archival or machine input that cannot accept markers. `pick-json` keeps only the requested object paths and errors on missing paths. Review transformed content before relying on it.

## Example

Input:

```text
retrying request
retrying request
retrying request
connected
```

Output:

```text
retrying request
[TOKENZERO: previous line repeated 2 more times]
connected
```

## Compatibility

| Target | Status |
|---|---|
| Python CLI and shell pipelines | Implemented; covered by local unit tests |
| Claude Code, Codex, Cursor, Copilot, Gemini CLI | Can be invoked as a local CLI; no native extension or agent integration has been tested |

## Testing

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

Tests use local strings only. They make no network calls and do not measure provider token billing. Token counting is optional and tokenizer-specific.

## Limitations and privacy

- These transforms are not guaranteed to preserve meaning. Use the original input for records and audit trails.
- Only adjacent identical lines are collapsed, preserving ordering between different lines.
- Dotted JSON paths support object keys; array indexing is not implemented.
- Token counts depend on the selected tokenizer and may differ from a provider's billing counter.
- Files are processed locally. TokenZero does not upload content or collect telemetry.

## License

MIT. See [LICENSE](LICENSE).
