# Inspect Lean Microbenchmark

Small benchmark showing how to use [Inspect](https://inspect.aisi.org.uk/) to evaluate LLM-generated [Lean 4](https://lean-lang.org/) proofs with a deterministic verifier ([Kimina Lean server](https://github.com/project-numina/kimina-lean-server/)). The goal is to demonstrate Inspect usage end-to-end on a compact dataset of simple theorems.

## Requirements

* Python 3.12+
* Podman or Docker (for Kimina)
* One LLM provider key (e.g., OpenAI/Anthropic/Google/Mistral/HF).
* For the dependencies, run `uv sync` (includes `inspect-ai` and `kimina-client`).
- [just](https://github.com/casey/just) (for command shortcuts).

## Quick start

1. **Start a Lean REPL server (Kimina)**

```bash
just serve-kimina        # if you use Podman
just serve-kimina docker # if you use Docker
```

2. **Install Python deps**

```bash
uv sync
```

3. **Set your model**

```make
model := "..." # (in justfile)
```

4. **Run the benchmark**

```bash
just eval
```

## Details

- `check_lean_snippet` is a tool that exposes a function that posts a Lean snippet to the Kimina server and returns diagnostics.
- `lean_agent` defines an Inspect agent that uses an LLM to generate a proof snippet using `check_lean_snippet` as a tool.
- `lean_scorer` extracts pass/fail from the diagnostics returned by the Kimina server. This is used to score the LLM-generated proofs and is deterministic.
- `data/theorems.lean` contains the Lean statements to prove.

## Limitations

- The dataset is small and simple, designed for demonstration and learning purposes.
- The LLM may cheat by generating a simpler statement. Currently, this is not checked, but could be mitigated by verifying the original statement is present in the response.
