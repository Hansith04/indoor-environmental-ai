# Step 10.11.2 — interactive physical evidence dashboard

Separate hardware branch only. Local loopback HTTP server, Python standard library plus existing LangGraph dependency. The accepted static evidence HTML and selected SQLite are not modified. A startup SHA256 pin is checked during each request. Select a closed capture; this is not protection against concurrent writes or a security boundary. No new dependencies, external scripts, hosted providers, or notification service.

The recorded snapshot remains visible as historical context. Form submission invokes the existing offline physical graph for one supported metric, at retrospective capture time or actual request time. Existing 300-second freshness and evidence gate remain unchanged. Missing/stale/invalid observations are withheld. Noise is outside the supported graph; CO2/PM remain unavailable. No guideline retrieval or natural-language generation. Optional explicit operator-defined strict above/below rule uses only the available graph value and canonical metric units; never a regulatory or safety standard. No default limit, no alert delivery, no persistent policy or automatic monitoring. Uncalibrated bench data, not lecture-hall exposure.

Windows prototype root, clean branch, after fast-forward:
```powershell
.\.venv\Scripts\python.exe -m unittest discover -s frontend -p "test_*dashboard.py" -v
.\.venv\Scripts\python.exe frontend/interactive_dashboard.py --db "data/processed/live_bench/bench-b4828d9ace5347b3a768a239992aa4e4.sqlite"
```
Open http://127.0.0.1:8765/ in local browser. Compare printed SHA256 with existing archive manifest. Use temperature/capture/above/29 (demo input) and above/35; current temperature/above/29; capture CO2/above/1000 (demo only, not a guideline); blank limit. Expect triggered, not triggered, stale withheld/not evaluated, missing withheld/not evaluated, and not configured respectively, subject to actual data and query time. Stop with Ctrl+C. Verify hash unchanged. Seven new synthetic tests, ten dashboard tests expected, not executed at authoring. Browser acceptance pending. No frozen evaluation changes or hosted requests.
