import json
import re
from textwrap import dedent
from kimina_client import AsyncKiminaClient
from inspect_ai.tool import tool
from inspect_ai.dataset import Sample
from inspect_ai.agent import Agent, AgentPrompt, agent, react
from inspect_ai.solver import TaskState
from inspect_ai.scorer import Score, Target, scorer, accuracy, stderr
from inspect_ai import Task, task

LEAN_HEADER = """
import Mathlib
import Aesop

set_option maxHeartbeats 0

open BigOperators Real Nat Topology Rat Set
"""

TOKEN_LIMIT = 20000


@tool
def check_lean_snippet():
    client = AsyncKiminaClient()

    async def execute(snippet: str) -> str:
        """
        Submit a Lean 4 code snippet to a running Kimina Lean Server instance
        and return the server’s verification result as JSON.

        Notes for use:
        - You should only submit the theorem declaration and proof. Do NOT add imports or options.
        - Imports and options are automatically prepended by the tool.
        - The server returns a JSON object. This object may contain a `messages` array, where each
          message contain the key `severity` with values such as `error`, `warning`, etc.
        - An empty object means the snippet is valid and contains no errors or warnings.

        Args:
            snippet (str): Lean 4 source code to check (a theorem or lemma with a full proof).

        Returns:
            str: JSON-encoded response object from Kimina containing diagnostics for the submitted snippet.
        """
        # Prepend common imports/options so the user snippet can focus on the proof.
        full_snippet = f"{LEAN_HEADER}\n\n{snippet}"
        response = await client.check(full_snippet)
        response = response.results[0].response
        return json.dumps(response)

    return execute


@agent
def lean_agent() -> Agent:
    PROMPT = dedent(
        """
        You are an expert Lean 4 programmer tasked with proving theorems.

        Instructions:
        - Before writing Lean code, strategize how to prove the theorem: decide on the main technique (e.g. induction, cases, rewriting, calculation) and identify any useful intermediate steps.
        - Always output a single Lean theorem with a complete proof.
        - Do not use placeholders such as `sorry` or `admit`.
        - Do NOT include imports or options; these are automatically added by the evaluation harness.
        - Keep the original theorem name and statement exactly as given; only provide a proof.
        - Prefer short, readable proofs using standard tactics and lemmas.
        - If helpful, write intermediate smaller lemmas inside the proof to simplify the argument. Do not add extra top-level declarations.
        - Use the `check_lean_snippet()` tool to validate your snippet. Iterate until there are no errors (the tool returns a JSON object; an empty object means the snippet is valid).
        - If the tool returns errors, carefully read them and revise your proof accordingly.
        - Once your proof is valid, submit it using the `submit()` tool.
        """
    )

    return react(
        prompt=AgentPrompt(instructions=PROMPT),
        tools=[check_lean_snippet()],
        truncation="auto",
    )


@scorer(metrics=[accuracy(), stderr()])
def lean_scorer():
    client = AsyncKiminaClient()

    async def score(state: TaskState, target: Target) -> Score:
        snippet: str | None = None

        if not state.output:
            return Score(value=0.0, max_value=1.0, explanation="No output from agent.")

        if not state.output.choices:
            return Score(value=0.0, max_value=1.0, explanation="No choices in output.")

        for choice in state.output.choices:
            message = choice.message

            if not message.tool_calls:
                continue

            for call in message.tool_calls:
                func = call.function
                args = call.arguments

                if func == "submit":
                    snippet = args.get("answer")

        if not snippet:
            return Score(value=0.0, max_value=1.0, explanation="No proof submitted.")

        # Disallow placeholders
        if re.search(r"\b(sorry|admit)\b", snippet):
            return Score(
                value=0.0,
                max_value=1.0,
                explanation="Proof uses 'sorry' or 'admit'.",
            )

        full_snippet = f"{LEAN_HEADER}\n\n{snippet}"
        response = await client.check(full_snippet)
        result = response.results[0].response
        messages = result.get("messages", [])

        if any(m.get("severity") == "error" for m in messages):
            return Score(value=0.0, max_value=1.0, explanation="Proof is invalid.")

        return Score(value=1.0, max_value=1.0, explanation="Proof is valid.")

    return score


def _load_lean_dataset(path: str) -> list[Sample]:
    with open(path, "r") as f:
        raw = f.read()

    samples: list[Sample] = []

    for theorem in raw.strip().split("theorem ")[1:]:
        name = theorem.strip().split()[0]
        statement = f"theorem {theorem.strip()}"
        samples.append(Sample(id=name, input=statement))

    return samples


@task
def prove_lean_theorems():
    samples = _load_lean_dataset("../data/simple_theorems.lean")
    return Task(
        dataset=samples,
        solver=lean_agent(),
        scorer=lean_scorer(),
        token_limit=TOKEN_LIMIT,
    )


@task
def prove_lean_theorems_hard():
    samples = _load_lean_dataset("../data/minif2f_theorems.lean")
    return Task(
        dataset=samples,
        solver=lean_agent(),
        scorer=lean_scorer(),
        token_limit=TOKEN_LIMIT,
    )
