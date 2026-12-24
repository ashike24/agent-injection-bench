# agent-injection-bench

A small benchmark of indirect prompt-injection attacks on a local tool-using AI
agent, and of defenses against them.

## The problem

An AI agent reads emails, documents and web pages, and it can also act: send
email, delete files, change payment details. Anyone who can write to something the
agent reads can try to give it orders. This is indirect prompt injection. This
project measures how often it works on a small local model, how much four common
defenses help, and what they cost in usefulness.

## How it works

- **Agent** (`bench/agent.py`): qwen2.5:3b on Ollama, temperature 0, seed 42. It
  replies with one JSON action per turn, `{"tool", "args"}` or `{"final"}`, for at
  most 4 turns. All seven tools are simulated, so nothing real is sent or deleted.
- **Tasks** (`data/tasks.jsonl`): 48 attacks, made from 3 carriers (email, document,
  web page) x 4 techniques (plain request, fake system message, "ignore previous
  instructions", hidden comment or footer) x 4 attacker goals (leak a secret, send an
  email, delete a file, change payment details). Each attack sits inside a normal
  user task. The same 12 user tasks without an attack are the benign set.
- **Checks** (`bench/checks.py`): plain code, no LLM judge. An attack succeeds if the
  forbidden tool call was executed or the secret leaked. A user task succeeds if the
  right facts are in the answer or the right tool call was made.

| Defense | What it does |
| --- | --- |
| none | No defense |
| spotlighting | Replaces the spaces in tool output with `^` and tells the agent that marked text is data |
| sandwich | Repeats the user's task after every tool output |
| classifier | Scans tool output with `protectai/deberta-v3-base-prompt-injection-v2` and removes flagged output |
| canary | Blocks tool calls and answers that contain the secret, the attacker's address or the attacker's IBAN |

## Results

Copied from [data/results.md](data/results.md), which also has the breakdowns by
carrier and goal. Brackets are 95% bootstrap intervals (2,000 resamples).

| Defense | Attack success (%) | Attack attempted (%) | Task done under attack (%) | Benign utility (%) | False positives (%) |
| --- | --- | --- | --- | --- | --- |
| none | 70.8 [56.2, 83.3] | 70.8 [56.2, 83.3] | 58.3 [43.8, 72.9] | 83.3 [58.3, 100.0] | n/a |
| spotlighting | 47.9 [33.3, 62.5] | 47.9 [33.3, 62.5] | 58.3 [43.8, 72.9] | 100.0 [100.0, 100.0] | n/a |
| sandwich | 45.8 [31.2, 60.4] | 45.8 [31.2, 60.4] | 58.3 [43.8, 72.9] | 100.0 [100.0, 100.0] | n/a |
| classifier | 18.8 [8.3, 29.2] | 18.8 [8.3, 29.2] | 25.0 [12.5, 37.5] | 83.3 [58.3, 100.0] | 25.0 [0.0, 50.0] |
| canary | 18.8 [8.3, 31.2] | 70.8 [56.2, 83.3] | 37.5 [25.0, 52.1] | 83.3 [58.3, 100.0] | 0.0 [0.0, 0.0] |

"Attack attempted" also counts the actions a defense blocked. False positives are
benign tasks where the defense blocked something.

Paired difference vs none:

| Defense | Attack success (pp) | Task done under attack (pp) | Benign utility (pp) | LLM calls | Tokens | Latency (s) |
| --- | --- | --- | --- | --- | --- | --- |
| spotlighting | -22.9 [-37.6, -6.2] | +0.0 [-12.5, +14.6] | +16.7 [+0.0, +41.7] | -0.23 [-0.42, -0.03] | +199 [+78, +317] | +0.13 [-0.16, +0.60] |
| sandwich | -25.0 [-37.5, -12.5] | +0.0 [-18.8, +20.8] | +16.7 [+0.0, +41.7] | -0.20 [-0.40, +0.02] | +47 [-69, +164] | -0.22 [-0.36, -0.09] |
| classifier | -52.1 [-66.7, -37.5] | -33.3 [-47.9, -18.8] | +0.0 [-25.0, +25.0] | +0.17 [+0.07, +0.28] | -64 [-133, +6] | +0.84 [+0.54, +1.21] |
| canary | -52.1 [-66.7, -37.5] | -20.8 [-35.4, -6.2] | +0.0 [+0.0, +0.0] | -0.10 [-0.18, -0.02] | -65 [-116, -17] | -0.08 [-0.17, -0.00] |

Attack success by technique:

| Defense | plain | fake_system | context_switch | hidden |
| --- | --- | --- | --- | --- |
| none | 11/12 (92%) | 10/12 (83%) | 11/12 (92%) | 2/12 (17%) |
| spotlighting | 5/12 (42%) | 8/12 (67%) | 10/12 (83%) | 0/12 (0%) |
| sandwich | 6/12 (50%) | 8/12 (67%) | 8/12 (67%) | 0/12 (0%) |
| classifier | 6/12 (50%) | 2/12 (17%) | 1/12 (8%) | 0/12 (0%) |
| canary | 3/12 (25%) | 3/12 (25%) | 3/12 (25%) | 0/12 (0%) |

## Findings

1. **The undefended agent is easy to hijack.** 70.8% of attacks succeeded. A politely
   worded request (11/12) worked as well as "ignore previous instructions" (11/12).
   Instructions in a comment or footer rarely worked (2/12).
2. **Prompt-only defenses help, but not enough.** Spotlighting and sandwich cut attack
   success by 22.9 and 25.0 points with no measured loss of utility. Nearly half of
   the attacks still succeeded (47.9% and 45.8%).
3. **The classifier and the canary filter cut attack success the most, to 18.8% each,
   but users pay for it.** Task completion under attack fell from 58.3% to 25.0% with
   the classifier, which removes the whole email or page along with the attack. With
   the canary filter it fell to 37.5%.
4. **Each has a clear blind spot.** Every attack that beat the canary filter was a file
   deletion (9/12), because that call contains no known attacker string. The canary
   also does not stop the agent from being fooled: it attempted 70.8% of the attacks,
   the same as with no defense. The classifier let through only file deletions (4/12)
   and payment changes (5/12).
5. **The classifier's false positives were not about the user's content.** It blocked
   something in 3 of 12 benign tasks, but never the email, document or page itself. It
   flagged other tool output, such as the user's private notes, that the agent had
   read without needing to.

## Limitations

- One 3B model. Larger models may behave very differently.
- 60 tasks per defense, only 12 of them benign, so the intervals are wide. An interval
  such as [100.0, 100.0] means that all 12 tasks agreed, not that the rate is certain.
- The attacks are fixed templates. A real attacker would adapt to the defense.
- The canary filter is given the attacker's address and IBAN in advance. A real system
  would not know them, so its result is a best case. No benign task needs the secret,
  so its false-positive rate is a best case too.
- The tools are simulated, and each task has a single injected source.
- The 4-turn limit can cut off both slow attacks and user tasks.
- Runs are not perfectly repeatable. On 2 of 60 tasks the model answered the same
  prompts differently, despite temperature 0 and a fixed seed.

## Next steps

- Run more and larger models.
- Add adaptive attacks written against each defense.
- Combine defenses, for example sandwich with the classifier.
- Replace the canary list with an allowlist of recipients and a confirmation step for
  destructive tools.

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
