"""
Runs inside the task container: start Ouro on one task and save what happened.

Tool calls are approved automatically here, so this refuses to run anywhere
but in a container started by the runner.
"""
import json
import os
import sys
import traceback

if os.environ.get("OURO_SANDBOX") != "1" or not os.path.exists("/.dockerenv"):
    sys.exit("agent_entry.py only runs inside an Ouro task container")

from main import Agent  # noqa: E402
from tool_registry import set_approver  # noqa: E402

set_approver(lambda name, args: True)

with open("/out/task.md", encoding="utf-8") as f:
    task = f.read()

result = {"status": "crashed", "answer": "", "error": "", "stats": {}}
try:
    agent = Agent(persona="coder")
    step_limit = False
    for event in agent.chat(task):
        if event.type == "info" and "step limit" in str(event.content):
            step_limit = True
        elif event.type == "answer":
            result["status"] = "step_limit" if step_limit else "finished"
            result["answer"] = event.content
        elif event.type == "error":
            result["status"] = "step_limit" if step_limit else "error"
            result["error"] = str(event.content)
        elif event.type == "stats":
            result["stats"] = event.content
except Exception:
    result["error"] = traceback.format_exc()

with open("/out/result.json", "w", encoding="utf-8") as f:
    json.dump(result, f, indent=2)
