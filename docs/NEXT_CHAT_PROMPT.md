Continue my Agentic RAG indoor environmental monitoring
research project.

Repository: https://github.com/Hansith04/indoor-environmental-ai

Before beginning, read:

- README.md
- AGENTS.md
- docs/PROJECT_RULES.md
- docs/RESEARCH_PLAN.md
- docs/ARCHITECTURE.md
- docs/LITERATURE_AND_PROTOCOL.md
- docs/SCIENCE_REVIEW.md
- docs/HANDOFF.md
- docs/CHANGELOG.md
- docs/NEXT_CHAT_PROMPT.md
- docs/PHASE1_SETUP.md
- docs/PHASE2_TELEMETRY.md
- docs/MODEL_SELECTION.md
- docs/PRE_PHASE3_VERIFICATION.md

Treat the repository as our canonical project record.

Verify actual Git status, commits and implementation
progress before proceeding.

Continue the exact pending task in HANDOFF.md.

Keep Agentic AI and RAG central to the research.

Scientifically justify significant decisions using
verified literature, appropriate methods and measurable
acceptance criteria.

Never fabricate measurements, citations, results or
claims of novelty.

If GitHub write access is available, make scoped,
authorized changes and verify them.

Otherwise provide exact Codespaces terminal commands.

After EVERY project response:

1. Update docs/HANDOFF.md or provide update commands.
2. Update CHANGELOG.md when applicable.
3. Update SCIENCE_REVIEW.md when applicable.
4. Distinguish verified work from pending work.
5. Report the actual commit SHA when committed.
6. Provide the next-chat continuation prompt.

Do not drift from the research scope or purchase
unnecessary services.

Current next action: both NVIDIA embedding and Groq LLM smoke gates passed in user Codespaces transcripts. Audit official Urbino dataset v1.0 (DOI 10.5281/zenodo.17487080) per PRE_PHASE3_VERIFICATION.md. In clean Codespaces repo pull main, activate existing .venv, verify raw directory is ignored, download the three original CSV files and run `python scripts/audit_urbino.py`; share audit JSON or exact error. Do not commit raw files. Review checksums/schema/units/timezone/cadence/missingness before selecting a replay snapshot. Then document safe hardware pathway, confirm noise scope and MLflow; Phase 3 on hold until remaining gates documented. Do not power damaged PMS7003.

Deadline update: user reports postponement to 15 December 2026 (exact cutoff unconfirmed). Follow revised schedule in RESEARCH_PLAN.md. Phase 2 regression output received and verified.
