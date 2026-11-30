# Permanent Project Rules

## Research direction

1. Agentic AI and RAG are the central research components.
2. IoT, data engineering and frontend development support
   the AI research.
3. Do not introduce unrelated technologies or change
   research scope without discussion.
4. Verify relevant scientific literature before making
   major methodological decisions.

## Scientific integrity

5. Never fabricate measurements, citations, results,
   costs or claims of novelty.
6. Distinguish verified implementation from planned work.
7. Every significant decision must be scientifically
   justified and evaluated.
8. Record alternatives, limitations and acceptance criteria.
9. Use PASS, CONDITIONAL or FAIL for scientific reviews.
10. Supervisor verification of model results is required.
    Confirm the course MLflow requirement.

## Sensor constraints

Available in principle:
- Temperature
- Relative humidity
- Illuminance

Unavailable:
- CO2
- PM2.5
- PM10

Verify actual hardware functionality before claiming
successful live sensing.

Missing pollutant measurements must remain unknown.

Never present:
- Outdoor data as indoor measurements.
- Historical replay as actual live sensing.
- Estimated values as physical measurements.
- Partial sensing as comprehensive IAQ assessment.

Virtual sensing is optional and requires independent
validation. RAG cannot reconstruct missing measurements.

## AI requirements

- Retrieve relevant scientific knowledge.
- Retrieve current or historical sensor measurements.
- Use deterministic tools for numerical calculations.
- Check timestamps, units and data freshness.
- Respect guideline averaging periods.
- Identify missing or insufficient evidence.
- Cite supporting sources.
- Abstain from unsupported conclusions.

## Development requirements

- One manageable implementation step at a time.
- Test and verify before marking work complete.
- Use official documentation for library implementations.
- Minimize unnecessary infrastructure and expenditure.
- Keep credentials outside Git and frontend code.
- Do not purchase services without approval.

## Continuity requirements

After every project response:
- Update HANDOFF.md.
- Update CHANGELOG.md when applicable.
- Update SCIENCE_REVIEW.md when applicable.
- Record verified results and blockers.
- Provide the exact next task.
- Provide a next-chat continuation prompt.

Commit only scoped, authorized changes.
