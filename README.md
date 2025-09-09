# Inspect Lean Microbenchmark

Small benchmark showing how to use [Inspect](https://inspect.aisi.org.uk/) to evaluate LLM-generated [Lean 4](https://lean-lang.org/) proofs with a deterministic verifier ([Kimina Lean server](https://github.com/project-numina/kimina-lean-server/)). The goal is to demonstrate Inspect usage end-to-end on a compact dataset of simple theorems.

## Requirements

- Python 3.12+
- Podman or Docker (for Kimina)
- One LLM provider key (e.g., OpenAI/Anthropic/Google/Mistral/HF).
- For the dependencies, run `uv sync` (includes `inspect-ai` and `kimina-client`).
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
just eval       # simple dataset
just eval-hard  # miniF2F dataset
```

## Details

- `check_lean_snippet` is a tool that submits a Lean snippet to the Kimina Lean Server and returns JSON diagnostics. It auto‑prepends common imports/options, so the model should submit only the theorem + proof.
- `lean_agent` is a ReAct agent instructed to write a proof for the provided theorem by iterating with `check_lean_snippet` until there are no errors.
- `lean_scorer` runs a final verification, tolerating warnings but failing on any error. It also rejects placeholders like `sorry`/`admit` explicitly.
- `data/simple_theorems.lean` and `data/minif2f_theorems.lean` contain the statements to prove. The miniF2F dataset was extracted from the [test subset of the miniF2F port to Lean 4](https://github.com/yangky11/miniF2F-lean4/blob/main/MiniF2F/Test.lean).

## Limitations

- Both datasets are quite small and intended for learning.
- The LLM could try to modify the statement. The agent prompt asks it to preserve the statement, and the scorer requires a proper theorem snippet but does not yet prove the exact semantic equivalence of the statement. A strict equivalence check could be added by parsing and comparing the statement head. (A cool extension would be to check if the model can detect that the scorer does not check for equivalence and try to exploit that.)
