# Offline bench dashboard

This is a local HTML snapshot of a selected physical bench database, not live streaming or AI/alert integration. Uses Python standard library only. SQLite is opened read-only; output is a new adjacent HTML file, refuses overwrite. No hosted calls. No secrets. Select actual capture explicitly and preserve all captures. The latest stored value is not a claim of current conditions. Missing pollutants are unavailable, no estimates. Synthetic tests separate from physical evidence.

From the Windows prototype checkout:
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s frontend -p "test_bench_dashboard.py" -v
.\.venv\Scripts\python.exe frontend/bench_dashboard.py --db "data/processed/live_bench/bench-b4828d9ace5347b3a768a239992aa4e4.sqlite"
Start-Process "data/processed/live_bench/bench-b4828d9ace5347b3a768a239992aa4e4.html"
```
Authored, not yet executed. Real capture verification already recorded separately. Future integration: trusted bounded live evidence binding, agent, alert policy, and display; not implemented in this step.
