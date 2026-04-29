# Ultralytics Benchmark Workspace

Monorepo สำหรับ benchmark detection model ด้วย Ultralytics framework

## โครงสร้าง

\`\`\`
ultralytics-benchmark/
├── config.json          # System configuration (single source of truth)
├── apps/
│   ├── frontend/        # React + Vite + Lucide
│   └── backend/         # Python FastAPI + Clean Architecture
├── packages/
│   └── shared-schema/   # API metadata + generated types
└── data/               # Local JSON storage (jobs/)
\`\`\`

## Architecture

- **Core Layer**: Pure Python entities, no external deps
- **Use Case Layer**: Business flow orchestration
- **Interface Layer**: Auto-generated FastAPI + MCP from shared schema
- **Infrastructure Layer**: JSON storage, queue, object pool, Ultralytics runner

## Git Flow

- Feature branch → develop → main
- Fix branch → main (sync to develop)
- All code must eventually return to main

## Development Phases

P1: Bootstrap → P2: Core/Use Cases → P3: Interfaces → P4: Infrastructure → P5: Frontend → P6: Integration → P7: NASA Polish
