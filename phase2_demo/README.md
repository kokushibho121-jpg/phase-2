# Phase 2 Memory Leak Demo

This is the phase 2 milestone version of the project.
It shows only the core working part.
Python is used for the small dashboard.
The leak risk is calculated using simple rule-based logic.
The C file still uses `malloc` and `free`.

## Project structure

```text
phase2_demo/
|-- c_core/
|   |-- build.ps1
|   `-- monitor_core.c
|-- memory_leak_detector/
|   |-- __init__.py
|   |-- app.py
|   `-- monitor.py
|-- main.py
`-- README.md
```

## What this phase 2 version shows

- shows 4 basic cards
- lets you set a memory threshold
- runs memory and CPU simulation
- calculates leak risk with a simple formula
- shows `System Stable` or `System Warning`

## C concepts used

- `struct`
- functions
- `if` and `else`
- variables
- `malloc` and `free`
- random number logic
- basic anomaly checking

## Why this is only 50 to 60 percent

This copy is only the phase 2 milestone.
It does not include the larger dashboard graph, log export, Isolation Forest logic, or final polishing.
It only shows the working core module.

## Build the C file

```powershell
cd c_core
powershell -ExecutionPolicy Bypass -File .\build.ps1
cd ..
```

## Run the project

```powershell
python main.py
```

Write a threshold value in the box, then press `Start`.
