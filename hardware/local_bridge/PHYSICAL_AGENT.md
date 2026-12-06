# Physical evidence graph demonstration

Step 10.10.2. Reuses existing Phase 3A LangGraph latest path and deterministic evidence gate, with separate physical binding and provenance. No changes to frozen code. Only latest requests; no guidance, semantic retrieval, LLM or alerts. Capture-time is explicitly retrospective, current-time uses existing 300-second freshness. The selected closed bench DB must not be modified or concurrently collected into. Capture hash checked before/after. Not a security boundary. Synthetic fixture tests are not physical data; never copy into actual bench data. Local dependency: LangGraph 1.2.24, same direct version as frozen lock, transitive versions may differ on Windows Python 3.12. Tests and actual graph invocations pending.

Run from Windows prototype root:

```powershell
.\.venv\Scripts\python.exe -m pip install "langgraph==1.2.24"
.\.venv\Scripts\python.exe -m unittest discover -s hardware/local_bridge -p "test_physical_agent.py" -v
.\.venv\Scripts\python.exe hardware/local_bridge/physical_agent.py --db "data/processed/live_bench/bench-b4828d9ace5347b3a768a239992aa4e4.sqlite"
```

Expected four tests and twelve graph invocations, no hosted requests. Available at capture for three measured metrics, missing for three pollutants, current stale for measured data after freshness window. Existing graph returns structured evidence, not generated answer. No actual results claimed until runtime acceptance.
