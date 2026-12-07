FROM python:3.12-alpine

LABEL io.modelcontextprotocol.server.name="io.github.pjrpjr/apex-platform-genome-radar" \
      org.opencontainers.image.source="https://github.com/pjrpjr/apex-platform-genome-radar" \
      org.opencontainers.image.description="Zero-dependency Top 115+ Agent-Native Platform Genome, Viral Launches, X Video Anatomy & Monotonic Diff Feed MCP Server" \
      org.opencontainers.image.licenses="MIT"

WORKDIR /app
COPY pyproject.toml README.md server.json /app/
COPY src /app/src
COPY data /app/data
COPY docs/radar_snapshot.json /app/docs/radar_snapshot.json

RUN pip install --no-cache-dir --no-deps .

ENTRYPOINT ["apex-genome-mcp"]
