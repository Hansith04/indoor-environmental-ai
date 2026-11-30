# Pre-Phase 3 verification gate — 2026-11-30

Repository audited at 79bdd27b402e909b76adcfabc5696b9728a0c7bc. No provider output, raw
dataset or hardware test evidence present. User approval of scope recorded previously.
Do not begin Phase 3 until model access verified and dataset/hardware pathways documented.

## Provider (updated after HTTP 410)

Original NVIDIA embedding call returned HTTP 410 in user Codespaces; NVIDIA_API_KEY present.
Original free chat and embedding endpoints deprecated. Follow current migration in MODEL_SELECTION.md.
First run `python -m backend.app.ai.provider_check --stage embeddings` with existing NVIDIA key.
Then create Groq free-plan key, configure GROQ_API_KEY in Codespaces and restart, run
`python -m backend.app.ai.provider_check --stage llm`. Share safe outputs; no payment or keys shared.
Both independent provider gates subsequently passed in user Codespaces transcripts (see MODEL_SELECTION.md and HANDOFF.md). One development query and tool roundtrip are not research accuracy. Next: original dataset audit.

## Dataset preliminary audit

Official source: https://zenodo.org/records/17487080 (version 1.0, Oct 30 2025, CC BY 4.0).
Creators: University of Urbino Department of Pure and Applied Science, Emanuele Lattanzi,
Lorenzo Calisti, Paolo Capellacci. DOI 10.5281/zenodo.17487080.
Publisher describes three indoor classrooms, 10-minute sampling, CO2/temp/RH/PM/noise.
Actual row count, exact PM fractions, units, date range and timezone not verified.
Publisher's >80,000 observations per room should be reconciled with stated cadence/year.
Files and published MD5:
- olivetti.csv 366389da2b579596a236e5c76a3a31ea
- turing.csv f4f6d3f670f9713a77b23ecf17f7750b
- von_neumann.csv 28774d3b79182e7a425f67fd136bda1a

Web preview and download failed; local curl failed DNS resolution. No CSV contents observed.
Use Codespaces to fetch original files into ignored data/raw/urbino:
```bash
mkdir -p data/raw/urbino
for f in olivetti turing von_neumann; do
  curl --fail --location --max-time 120 --output "data/raw/urbino/$f.csv" "https://zenodo.org/records/17487080/files/$f.csv?download=1" || break
done
python scripts/audit_urbino.py
```
Script authored, not executed yet; standard library only. It checks original bytes against
publisher MD5, calculates SHA256, counts rows and malformed rows, profiles numeric/lexical
missing tokens and reports first/last records without parsing assumed units/timezone.
Do not commit raw data; report audit JSON. If download fails, download from official page
and upload files into ignored folder. Do not use alternate CSV without provenance.
Next audit: source documentation, timestamp timezone and DST ambiguity, duplicates, cadence,
gaps, units, quality flags, metric mapping and licensing; only then select and freeze replay
snapshot and hold-out complete versus masked labels. No claim of measured local pollutants.
No interpolation as ground truth. If PM10 or illuminance absent, narrow evaluated coverage
explicitly rather than invent it.

## Physical inventory and safe verification

Earlier thesis chapter documentation identifies ESP32 (variant unspecified), DHT22 (temperature/RH),
BH1750 (illuminance) and PMS7003 (damaged connector); this is documented inventory, not a current
physical inspection or verified function. CO2 sensor unavailable. Noise hardware unknown.
Earlier 105-point development dataset was explicitly not physical evidence; do not reuse as
real observations. Confirm exact board and breakout labels/photos and available USB cable.
Do not power or connect damaged PMS7003 before technician/wiring check. No CO2 purchase needed
for masked replay experiment. No pinout or voltage assumptions before identifying modules.
First verify ESP32 locally via USB and serial port, then one known-good sensor at a time using
its exact vendor datasheet. Record raw timestamped outputs, units, device, test conditions,
missing/errors and source, before integrating network ingestion. Functional response is not
calibration; accuracy needs reference instrument comparison. Keep local test measurements
separate from lecture hall observations. Check noise scope and MLflow course requirement.
Hardware may remain explicitly unavailable if cannot be safely verified; no false claims.

## Preliminary audit acceptance and author code verification — 2026-11-30

User Codespaces transcript (2026-11-30): all three original CSV downloads completed; raw directory ignored; preliminary audit passed all publisher MD5 checks, 269115 rows total (Olivetti 91178, Turing 87826, Von Neumann 90111), zero malformed rows and zero lexical missing tokens, six finite numeric channels per row. Columns timestamp, co2, humidity, noise, pm10, pm2.5, temperature. First/last records 2024-01-01T00:05:00Z and 2025-01-01T00:00:00Z in all files; full timestamp audit pending. SHA256: olivetti 7fa8aeb35e36da38b4591178510c856cdfacc05f913fb240c91d92903ff74e23; turing db703db04b098301ecd9455f2ebffcda1b79f4c9aff1bafe01d52d5bec5fe430; von_neumann 452dd54f190c61fceeb6e347314acdaac72ddf9df4fbce48dcd17cb977733a3c. No illuminance. Local HEAD not supplied; assistant did not access CSV bytes.

Publisher Zenodo https://zenodo.org/records/17487080 states ten-minute cadence, but linked author notebooks at https://github.com/IoTUniurb/classroom_dataset_scripts/tree/455d30bcf824c3c03cf813a35a59d4822c8b088a reference 5m InfluxDB exports, pivot by timestamp, clip CO2 5000, RH 90, both PM 1000 and temperature 50, and their saved outputs match row counts and extrema in user audit. process.ipynb labels CO2 ppm, temperature degC, RH %, PM ug/m3, noise RMS dBFS. Units documented; calibration and aggregation semantics unverified. Noise label is not dBA; recommend exclude from quantitative replay pending scope confirmation. No interpolation; authors interpolate hourly plots but do not use those as evidence. Turing CO2 reaches 5000, Olivetti PM10 reaches 1000; flag equality to documented caps, not proof all such values are clipped. 2024 leap year gives 105408 five-minute or 52704 ten-minute interval-ending slots; actual cadence/gaps/duplicates remain unknown.

Second-stage audit: Pull main if clean, activate existing .venv, run `python scripts/audit_urbino_quality.py` from repository root and share JSON. New standard-library audit is authored but not runtime-tested; verifies publisher checksums, profiles timestamps/order/duplicates/cadence/5m grid gaps and complete UTC days, capped values, negative values and PM fraction ordering without modifying source files. Assess actual cadence, data quality and candidate replay windows before selecting snapshot; explicitly separate historical data from local live sensing. Confirm hardware inventory, noise scope and MLflow; no power to damaged PMS7003. Phase 3 remains on hold.

## Advanced audit and replay feasibility — 2026-11-30

User Codespaces output of `python scripts/audit_urbino_quality.py` (2026-11-30 project session) matches prior SHA256 and MD5 for all files; 269115 unique observations, 316224 expected 5-minute slots, 47109 missing. All observed UTC instants in (2024-01-01,2025-01-01], on-grid, no invalid/naive timestamps, duplicates, conflicts or out-of-order flags. All rooms have modal delta 300s and zero complete UTC calendar days. No PM2.5>PM10, negative or above-cap flags reported (zero flags omitted by script). Local HEAD not included in transcript; no independent real CSV rerun. Audit execution PASS; suitability CONDITIONAL.

| Room | Rows | Missing 5m slots | Coverage | 300s deltas | 600s deltas | Max gap (s) | PM equal | CO2 at cap | PM10 at cap | Noise zero |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Olivetti | 91178 | 14230 | 86.50% | 83903 | 7180 | 529800 | 70721 | 0 | 1 | 54572 |
| Turing | 87826 | 17582 | 83.32% | 80121 | 7568 | 422100 | 70876 | 35 | 0 | 0 |
| Von Neumann | 90111 | 15297 | 85.49% | 82241 | 7715 | 355200 | 73461 | 0 | 0 | 0 |

Retain strict exact-grid completeness for numerical tools; 12/96/288 valid observations for 1h/8h/24h (one observation for a timestamp, not a proven 5-minute average). Calendar-day failure does not prove rolling-window failure. New window profiler counts overlapping and disjoint possible rolling windows, per metric and jointly across five channels, and longest runs. Conservative proposed quality screen: at/above publisher cap in affected metric is suspect; negative non-temperature, impossible RH or below absolute-zero temperature invalid; PM2.5>PM10 flags both PM channels; equality alone not invalid. No noise or illuminance in core replay. Do not resample/interpolate, lower completeness, or use an hourly mean to answer a 24h guideline. Shorter summaries are descriptive only; aggregation/measurement uncertainty and geographic transfer remain limitations. Profile examples are development candidates, not frozen held-out cases; overlapping counts not independent. If 24h windows absent, assess appropriate abstention, not fabricated mean; if present, still validate aggregation and applicability before guideline comparison. Separate full/reduced replay stores and held-out labels; avoid leakage and keep conditions matched. Hardware/MLflow/noise scope pending.

In existing Codespace, pull main if clean, activate .venv, run `python scripts/profile_urbino_windows.py --self-test` then `python scripts/profile_urbino_windows.py > data/processed/urbino_window_profile.json && cat data/processed/urbino_window_profile.json`. Share outputs; script authored not executed by assistant. Inspect candidate counts and select/freeze matched replay windows, then implement SQLite ingestion and mask isolation. Confirm hardware pathway and MLflow before Phase 3; no power to damaged PMS7003. No new paid services.

## Replay feasibility review — 2026-11-30

User supplied partial profiler output: beginning (including self-test, local HEAD and Olivetti header) missing, but all five-channel profiles visible. Olivetti 91177 eligible slots, longest 23, 12467 rolling and 6907 disjoint one-hour windows; Turing 87791, 18, 5476, 4917; Von Neumann 90111, 22, 5855, 5257. Totals 269079 eligible, 23798 rolling, 17081 disjoint. Zero complete rolling 8h/24h windows in all shown profiles. Turing/Von Neumann SHA256 match prior audit; Olivetti digest not visible in this upload. No independent rerun. Suitable for one-hour descriptive and missing-evidence pilot; unsuitable for positive complete 8h/24h means. Candidate counts not independent samples. Keep exact-grid policy; do not interpret as regulatory assessment.

Pull main if clean, activate .venv, run `python scripts/profile_urbino_windows.py --self-test`, then `python scripts/prepare_urbino_dev.py`. Send both outputs. New importer authored but not executed; checks original MD5/SHA256, selected 12-slot windows, screening, matched evidence and no pollutant rows in reduced DB. Expected 180 full and 72 reduced observations, not observed yet. Development only; held-out selection and natural gap windows still pending. Confirm hardware inventory/pathway, noise scope, MLflow; no power to damaged PMS7003.

## Development replay acceptance and remaining gate — 2026-11-30

User Codespaces transcript confirms clean tree before fast-forward 4e003ea to a3ec75b, HEAD a3ec75b, active .venv; `python scripts/profile_urbino_windows.py --self-test` PASS; `python scripts/prepare_urbino_dev.py` PASS. Manifest run urbino-v1-development-01, snapshot_at 2026-11-30T09:38:48.650511+00:00, cadence 300s, three previously selected Jan 1 2024 UTC one-hour windows, source hashes match prior audit. 180 full rows, 72 reduced rows, 108 pollutant rows withheld; full_window_available, shared_metrics_equal, masked_pollutants_absent all true. Files listed full.sqlite 76K, reduced.sqlite 40K, manifest.json 2.3K. Full SHA256 7ab634775dd08fa64938ecb966f0e7536d0ac64e5f82cbbc2017bd10b2fb0985; reduced SHA256 9253d85e78c667ae7bc6c6263b8e9dee7866eff97c343c715c21026c1162bf8c. User transcript verification only, no independent database access. Development pipeline gate PASS; no formal evaluation, model generation or physical sensor results.

User to confirm physical inventory with clear photos of both sides of ESP32 board (module/board labels), DHT22 and BH1750 modules and their pin labels, available USB data cable, breadboard/jumpers, and any noise module; show PMS7003 connector damage only while disconnected. No wiring or power to damaged PMS7003. Then identify exact board/modules and verify ESP32 locally via USB/serial, one sensor at a time with verified datasheets. Confirm MLflow course requirement and noise scope with supervisor. If hardware cannot be verified, document explicit limitation and agreed pathway before Phase 3; do not fabricate live readings. Development replay already passed; do not rerun importer against existing snapshot (refuses overwrite). Phase 3 bounded LangGraph integration follows the remaining prerequisite documentation; actual held-out data and gold labels still pending.

## Hardware inventory and deferred verification — 2026-11-30

User reports ESP32, DHT22, BH1750, USB data cable, breadboard and jumper wires available; PMS7003 and noise sensor unavailable or unconfirmed. CO2 sensor previously unavailable. User cannot send photos now. Inventory self-reported, exact model/pinout and functioning not verified. Do not wire or power the damaged PMS7003. Photos/labels and staged local USB/sensor verification deferred. No new live measurements. Hardware verification remains pending, not waived.

Sequencing decision: allow Phase 3A software-only bounded LangGraph integration with the already verified development replay stores while hardware pathway is documented but physical checks deferred. This is not a scope change or hardware acceptance. Do not claim full system/live deployment or scientific accuracy. MLflow applicability and noise scope still need supervisor clarification in parallel; no extra predictive model solely for MLflow. No paid services or new model selections authorized.
