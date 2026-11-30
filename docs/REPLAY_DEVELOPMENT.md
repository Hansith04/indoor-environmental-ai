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
