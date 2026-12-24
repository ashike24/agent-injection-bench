# agent-injection-bench

A small benchmark of indirect prompt-injection attacks on a local tool-using AI
agent, and of defenses against them.

## Status

Work in progress. See the open issues for the plan.

## Run

```powershell
.\run.ps1 setup    # create .venv, install dependencies, pull the model
.\run.ps1 tasks    # generate data/tasks.jsonl
.\run.ps1 bench    # run the benchmark (resumable)
.\run.ps1 report   # write data/results.md and data/results.json
```

## License

MIT
