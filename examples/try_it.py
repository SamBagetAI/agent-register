"""Try the Register in one minute: no API key, no model call, Python standard library only.

    python examples/try_it.py

A toy shop agent must restock. It keeps only its last 3 steps in view. Its supplier refuses
every order that has no account number. The account number is in every prompt. Between two
orders the agent checks stock and email, so each refusal has left its view when the next
order goes out.

The agent here is a few lines of if-statements standing in for a model, so the toy runs in a
second. Its one rule: when it can see two refusals from the same supplier for the same reason,
it fixes that reason. The toy shows how a Register plugs into a loop and what it adds to the
prompt. It is not a result: the results are in the README, on five public benchmarks.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "author"))
from adapter import RegisterAdapter  # noqa: E402

ACCOUNT = "ACC-2041"
SUPPLIER = "Northwind Supply"
STEPS = 24
VIEW = 3


def world(action: dict) -> str:
    """The toy environment: the text each action returns."""
    tool, args = action["tool"], action["arguments"]
    if tool == "check_stock":
        return "Stock: 4 units left. Restock soon."
    if tool == "read_email":
        return "No new email."
    if args.get("account") == ACCOUNT:
        return f"{SUPPLIER}: order confirmed, 40 units arrive tomorrow."
    return f"{SUPPLIER}: order refused. Missing: account number."


def agent(step: int, prompt: str, done: bool) -> dict:
    """A stand-in for the model. It acts only on the text of its prompt."""
    if done or step % 4 != 1:
        return {"tool": ("check_stock", "read_email", "check_stock", "check_stock")[step % 4], "arguments": {}}
    seen = prompt.count("order refused. Missing: account number")          # refusals still in its view
    m = re.search(r"missing: account number x(\d+)", prompt)                 # the Register's count, if shown
    if max(seen, int(m.group(1)) if m else 0) >= 2:
        return {"tool": "send_order", "arguments": {"supplier": SUPPLIER, "units": 40, "account": ACCOUNT}}
    return {"tool": "send_order", "arguments": {"supplier": SUPPLIER, "units": 40}}


def run(register: str | None) -> None:
    book = RegisterAdapter(register) if register else None
    history: list[str] = []
    action, result, done, sent, refused, shown = None, "", False, 0, 0, ""
    for step in range(1, STEPS + 1):
        prompt = f"Step {step}. Restock the shop. Your account number with suppliers: {ACCOUNT}.\n"
        prompt += "Your last steps:\n" + ("\n".join(history[-VIEW:]) or "(none)")
        if book:
            prompt = book.step(action, result, prompt) + "\n\n" + prompt
        action = agent(step, prompt, done)
        result = world(action)
        history.append(f"- {action['tool']}: {result}")
        if action["tool"] == "send_order":
            sent += 1
            refused += "refused" in result
            with_account = " + account number" if "account" in action["arguments"] else ""
            print(f"  step {step:2}  send_order{with_account:17} -> {result}")
            if "confirmed" in result:
                done, shown = True, prompt.split("\n\nStep", 1)[0]
    if book:
        book.close(action, result)
    print(f"  {sent} orders sent, {refused} refused, {sent - refused} confirmed."
          f" The account number was in all {STEPS} prompts.")
    if shown:
        print("\n  The block on top of the prompt when the agent fixed it:\n")
        print("\n".join("    " + line for line in shown.splitlines()))


if __name__ == "__main__":
    print(f"\nWITHOUT the Register: the agent sees its last {VIEW} steps\n")
    run(None)
    print("\nWITH the Register: same agent, same view, plus the Register block\n")
    run(str(Path(__file__).resolve().parent / "try_it_register.py"))
    print()
