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
