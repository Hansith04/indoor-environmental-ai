# Development replay preparation

Source: Urbino v1.0, DOI 10.5281/zenodo.17487080, CC BY 4.0; original publisher records. See PRE_PHASE3_VERIFICATION.md.

## Development selection (not held-out)

First reported all-five screened 1-hour candidate per classroom, selected before inspecting actual values. All times UTC, 2024-01-01; intervals (start,end].

| Classroom | Start | End | Samples |
|---|---|---|---:|
| Olivetti | 00:35 | 01:35 | 12 |
| Turing | 00:00 | 01:00 | 12 |
| Von Neumann | 00:15 | 01:15 | 12 |

Five channels: temperature, humidity, CO2, PM2.5, PM10. Reduced: temperature and humidity only. No illuminance or noise. No imputation, extrapolation or time shifting. Author units and original timestamps retained; screening does not establish sensor accuracy. Full and reduced stores are physically separate; the application must bind only the intended DB/stream, not give agent arbitrary filesystem or SQL access. Both files in same local folder do not themselves enforce process-level security.

## Run

```bash
python scripts/profile_urbino_windows.py --self-test
python scripts/prepare_urbino_dev.py
```

Expected 180 full and 72 reduced rows, and PASS from read-only EvidenceTools checks. Script verifies original MD5 and prior SHA256, refuses incomplete/flagged windows or overwrite, writes manifest with hashes and snapshot cutoff. Actual ingestion not yet verified. Local outputs ignored by Git. Do not commit raw or database files.

Development data only, not formal evaluation. Held-out selection must exclude development dates, freeze cases and labels, and keep gold values outside agent-accessible context. Preserve naturally incomplete source windows for later abstention evaluation; missing data beyond the selected slice is not proof of source gaps. No complete 8h or 24h rolling windows found in reported profiler output; no positive regulatory assessment claims. Short-window means are descriptive. Hardware and MLflow gates remain pending.

## Codespaces acceptance record — 2026-11-30

User Codespaces transcript confirms clean tree before fast-forward 4e003ea to a3ec75b, HEAD a3ec75b, active .venv; `python scripts/profile_urbino_windows.py --self-test` PASS; `python scripts/prepare_urbino_dev.py` PASS. Manifest run urbino-v1-development-01, snapshot_at 2026-11-30T09:38:48.650511+00:00, cadence 300s, three previously selected Jan 1 2024 UTC one-hour windows, source hashes match prior audit. 180 full rows, 72 reduced rows, 108 pollutant rows withheld; full_window_available, shared_metrics_equal, masked_pollutants_absent all true. Files listed full.sqlite 76K, reduced.sqlite 40K, manifest.json 2.3K. Full SHA256 7ab634775dd08fa64938ecb966f0e7536d0ac64e5f82cbbc2017bd10b2fb0985; reduced SHA256 9253d85e78c667ae7bc6c6263b8e9dee7866eff97c343c715c21026c1162bf8c. User transcript verification only, no independent database access. Development pipeline gate PASS; no formal evaluation, model generation or physical sensor results.

Do not rerun importer over existing snapshot. Preserve manifest and database hashes. Next hardware/academic gate; no formal experiment yet.
