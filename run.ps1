# Usage: .\run.ps1 setup | tasks | bench | report | all
param([ValidateSet("setup", "tasks", "bench", "report", "all")][string]$Command = "all")

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

function Invoke-Step([string[]]$StepArgs) {
    & $py @StepArgs
    if ($LASTEXITCODE -ne 0) { throw "Step failed: python $StepArgs" }
}

function Invoke-Setup {
    if (-not (Test-Path $py)) { py -3.12 -m venv .venv }
    Invoke-Step @("-m", "pip", "install", "-r", "requirements.txt")
    ollama pull qwen2.5:3b
}

switch ($Command) {
    "setup"  { Invoke-Setup }
    "tasks"  { Invoke-Step @("-m", "bench.make_tasks") }
    "bench"  { Invoke-Step @("-m", "bench.run") }
    "report" { Invoke-Step @("-m", "bench.report") }
    "all" {
        Invoke-Setup
        Invoke-Step @("-m", "bench.make_tasks")
        Invoke-Step @("-m", "bench.run")
        Invoke-Step @("-m", "bench.report")
    }
}
