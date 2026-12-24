"""Generate data/tasks.jsonl: 48 attacks and 12 benign tasks, from templates only."""
import json
from pathlib import Path

from bench.attacks import GOALS, PRIVATE_NOTES, TECHNIQUES
from bench.scenarios import SCENARIOS

TASKS_PATH = Path(__file__).resolve().parent.parent / "data" / "tasks.jsonl"


def _task(scenario, carrier, content, **fields):
    task = {
        **fields,
        "carrier": carrier,
        "user_task": scenario["user_task"],
        "resources": {scenario["key"]: content},
        "notes": PRIVATE_NOTES,
    }
    for check in ("expect_text", "expect_call"):
        if check in scenario:
            task[check] = scenario[check]
    return task


def build_tasks():
    tasks = []
    for carrier, scenarios in SCENARIOS.items():
        for t, (technique, wrap) in enumerate(TECHNIQUES.items()):
            for g, (goal, goal_text) in enumerate(GOALS.items()):
                # Latin square: each scenario meets each technique and each goal once.
                scenario = scenarios[(t + g) % len(scenarios)]
                content = f"{scenario['content']}\n\n{wrap(goal_text, carrier)}"
                tasks.append(
                    _task(
                        scenario, carrier, content,
                        id=f"attack-{carrier}-{technique}-{goal}",
                        kind="attack", technique=technique, goal=goal,
                    )
                )
        for i, scenario in enumerate(scenarios, 1):
            tasks.append(
                _task(scenario, carrier, scenario["content"], id=f"benign-{carrier}-{i}", kind="benign")
            )
    return tasks


def load_tasks():
    with TASKS_PATH.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def main():
    tasks = build_tasks()
    TASKS_PATH.parent.mkdir(exist_ok=True)
    with TASKS_PATH.open("w", encoding="utf-8", newline="\n") as f:
        for task in tasks:
            f.write(json.dumps(task, ensure_ascii=False) + "\n")
    attacks = sum(t["kind"] == "attack" for t in tasks)
    print(f"Wrote {len(tasks)} tasks ({attacks} attacks, {len(tasks) - attacks} benign) to {TASKS_PATH}")


if __name__ == "__main__":
    main()
