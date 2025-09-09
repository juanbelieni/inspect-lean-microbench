import json
from textwrap import dedent
from kimina_client import AsyncKiminaClient
from inspect_ai.tool import tool
from inspect_ai.dataset import Sample
from inspect_ai.agent import Agent, agent, react
from inspect_ai.solver import TaskState
from inspect_ai.scorer import Score, Target, scorer, accuracy, stderr
from inspect_ai import Task, task

LEAN_HEADER = """
import Mathlib
import Aesop

set_option maxHeartbeats 0

open BigOperators Real Nat Topology Rat Set
"""


@tool
def check_lean_snippet():
    client = AsyncKiminaClient()

    async def execute(snippet: str) -> str:
        """
        Submit a Lean 4 code snippet to a running Kimina Lean Server instance
        and return the server’s verification result as JSON.

        The snippet should be a self-contained Lean fragment (e.g. a lemma with
        a proof). The server invokes a persistent Lean REPL to elaborate the
        snippet, then responds with diagnostics. A empty response indicates that
        Lean accepted the snippet without errors; error messages are included otherwise.

        Args:
            snippet (str): Lean 4 source code to check.

        Returns:
            str: JSON-encoded response object from Kimina containing diagnostics
            and error messages for the submitted snippet.
        """
        response = await client.check(snippet)
        response = response.results[0].response
        return json.dumps(response)

    return execute


@agent
def lean_agent() -> Agent:
    PROMPT = dedent("""
    You are an expert Lean 4 programmer. Your task is to prove Lean 4 theorems.
    Use the check_lean_snippet tool to submit code to the Lean server and interpret the results.
    Imports will be automatically added, so you only need to submit the theorem declaration and proof.
    """)

    return react(
        description="Expert Lean 4 programmer",
        prompt=PROMPT,
        tools=[check_lean_snippet()],
    )


@scorer(metrics=[accuracy(), stderr()])
def lean_scorer():
    client = AsyncKiminaClient()

    async def score(state: TaskState, target: Target) -> Score:
        snippet = None

        for choice in state.output.choices:
            for call in choice.message.tool_calls:
                if call.function == "submit":
                    snippet = call.arguments.get("answer")

        if snippet is None:
            return Score(
                value=0.0,
                max_value=1.0,
                explanation="No proof submitted.",
            )

        snippet = f"{LEAN_HEADER}\n\n{snippet}"

        response = await client.check(snippet)

        for message in response.results[0].response.get("messages", []):
            if message.get("severity") in ["error", "warning"]:
                return Score(
                    value=0.0,
                    max_value=1.0,
                    explanation="Proof contains errors.",
                )

        return Score(
            value=1.0,
            max_value=1.0,
            explanation="Proof is valid.",
        )

    return score


@task
def prove_lean_theorems():
    with open("../data/simple_theorems.lean", "r") as f:
        raw = f.read()

    samples = []

    for theorem in raw.strip().split("theorem ")[1:]:
        id = theorem.strip().split()[0]
        statement = f"theorem {theorem.strip()}"
        samples.append(Sample(id=id, input=statement))

    return Task(
        dataset=samples,
        solver=lean_agent(),
        scorer=lean_scorer(),
    )
