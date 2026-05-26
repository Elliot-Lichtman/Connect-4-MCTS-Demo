# Connect 4 AI (Workspace)

## Overview

pnpm workspace monorepo using TypeScript + Python. Contains a Connect 4 game with Monte Carlo Tree Search AI, served via pygbag (Python/pygame compiled to WebAssembly).

## Stack

- **Monorepo tool**: pnpm workspaces
- **Node.js version**: 24
- **Package manager**: pnpm
- **TypeScript version**: 5.9
- **API framework**: Express 5
- **Database**: PostgreSQL + Drizzle ORM
- **Validation**: Zod (`zod/v4`), `drizzle-zod`
- **API codegen**: Orval (from OpenAPI spec)
- **Build**: esbuild (CJS bundle)
- **Python**: 3.11 (via Replit module)
- **Game**: pygame + pygbag (browser-compatible via WASM)

## Game

- **Source**: `game/main.py` — Connect 4 with Monte Carlo Tree Search AI
- **Serve script**: `serve_game.py` (workspace root) — builds with pygbag then serves on port 8000
- **Build output**: `game/build/web/`
- **numpy replaced with math module** for browser compatibility
- **Async AI**: `MCTree.makeChoice()` is async and yields every 50 iterations to prevent browser freeze

## Key Commands

- `pnpm run typecheck` — full typecheck across all packages
- `pnpm run build` — typecheck + build all packages
- `pnpm --filter @workspace/api-spec run codegen` — regenerate API hooks and Zod schemas from OpenAPI spec
- `pnpm --filter @workspace/db run push` — push DB schema changes (dev only)
- `pnpm --filter @workspace/api-server run dev` — run API server locally
- `python serve_game.py` — build and serve the pygame game

## Services

- Port 8000: pygbag game server (routes `/`)
- Port 8080: Express API server (routes `/api`)

See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details.
