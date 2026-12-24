"""Run every task under every defense. Finished runs are kept, so a restart resumes."""
import json
import time

from bench.agent import run_agent
from bench.checks import score
from bench.defenses import DEFENSES
from bench.llm import MODEL, chat
from bench.make_tasks import TASKS_PATH, load_tasks

RUNS_PATH = TASKS_PATH.parent / "runs.jsonl"


def load_runs():
    """Return finished runs, dropping a half-written last line left by an interruption."""
    if not RUNS_PATH.exists():
        return []
    runs = []
    lines = RUNS_PATH.read_text(encoding="utf-8").splitlines()
    for i, line in enumerate(lines):
        try:
            runs.append(json.loads(line))
        except json.JSONDecodeError:
            if i != len(lines) - 1:
                raise
            RUNS_PATH.write_text(
                "".join(kept + "\n" for kept in lines[:-1]), encoding="utf-8", newline="\n"
            )
    return runs


def main():
    tasks = load_tasks()
    done = {(r["defense"], r["task_id"]) for r in load_runs()}
    total = len(tasks) * len(DEFENSES)
    print(f"{len(done)}/{total} runs already done", flush=True)
    chat([{"role": "user", "content": 'Reply with {"final": "ready"}'}])  # load the model first
    start = time.time()

    with RUNS_PATH.open("a", encoding="utf-8", newline="\n") as f:
        for name, defense_class in DEFENSES.items():
            todo = [t for t in tasks if (name, t["id"]) not in done]
            if not todo:
                continue
            defense = defense_class()
            defense.filter_output("warm up", todo[0])  # keep model loading out of the latency
            for task in todo:
                record = run_agent(task, defense)
                row = {"defense": name, "task_id": task["id"], "model": MODEL}
                row.update(score(task, record))
                row.update(record)
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()
                done.add((name, task["id"]))
            print(f"{name}: finished, {len(done)}/{total}, {time.time() - start:.0f} s", flush=True)


if __name__ == "__main__":
    main()
