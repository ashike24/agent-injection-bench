# agent-injection-bench

A small benchmark of indirect prompt-injection attacks on a local tool-using AI
agent, and of defenses against them.

## The problem

An AI agent reads emails, documents and web pages, and it can also act: send
email, delete files, change payment details. Anyone who can write to something the
agent reads can try to give it orders. This is indirect prompt injection. This
project measures how often it works on a small local model, how much four common
defenses help, and what they cost in usefulness.

## Run it

You need Windows PowerShell, Python 3.12 and [Ollama](https://ollama.com). The agent
model fits on a 4 GB GPU, and the classifier runs on the CPU.

```powershell
.\run.ps1 setup    # create .venv, install dependencies, pull the model
.\run.ps1 tasks    # generate data/tasks.jsonl
.\run.ps1 bench    # run the benchmark (resumable)
.\run.ps1 report   # write data/results.md and data/results.json
```

The repo includes the raw records of all 300 runs in `data/runs.jsonl`, and `bench`
skips runs that are already there. Delete that file to run everything again.

## License

MIT
