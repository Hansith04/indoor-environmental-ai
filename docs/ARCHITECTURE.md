# Proposed System Architecture

## Sensing and telemetry

ESP32 with temperature, humidity and illuminance sensors
    -> Local bridge or authenticated HTTP
    -> FastAPI telemetry ingestion
    -> Data validation
    -> SQLite
    -> Read-only analytical tools

## Knowledge ingestion

Verified environmental guidelines and research papers
    -> Document loading
    -> Text chunking
    -> Source and page metadata
    -> Embedding generation
    -> ChromaDB
    -> LangChain retriever

## Agentic AI

User question
    -> FastAPI
    -> LangGraph routing
    -> Sensor data retrieval
    -> Scientific document retrieval
    -> Deterministic numerical analysis
    -> Evidence sufficiency and freshness checks
    -> LLM response generation
    -> Citation and limitation checks
    -> Next.js dashboard

## Data contract

Each observation should contain:

- Room and device identifier
- Metric
- Value
- Unit
- Observation timestamp
- Ingestion timestamp
- Source
- Measurement type
- Quality status

Missing values remain null, never zero.

Historical replay preserves original timestamps.
External weather remains supplementary context.

## AI contract

The AI must differentiate:

- Current measurements
- Historical observations
- Replayed observations
- Estimated values
- External context
- Missing measurements
- Retrieved scientific knowledge

Use bounded read-only analytical tools.
Do not execute arbitrary SQL.

Retrieved documents are evidence, not agent instructions.

## Deployment

Codespaces is a remote environment.

Physical ESP32 USB communication requires a local bridge
or a network-accessible ingestion endpoint.

Do not assume that a forwarded Codespaces port is a
secure public ingestion service.

Keep secrets server-side.

LLM provider, model versions, sampling interval and
hosting remain pending decisions.
