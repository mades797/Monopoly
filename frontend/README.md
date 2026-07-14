# Frontend (React + TypeScript + Vite)

## Setup

```bash
cd frontend
npm install
```

## Run (dev)

```bash
npm run dev
```

Opens at http://localhost:5173. API requests to `/api/*` are proxied to
the FastAPI backend at http://localhost:8000 (see `vite.config.ts`), so
make sure the backend is running too.

## Build for production

```bash
npm run build
```

Output goes to `dist/`.

## Project structure

```
frontend/
  src/
    main.tsx     # React entry point
    App.tsx      # Root component (calls /api/health as a demo)
    api.ts       # Typed fetch wrapper for the backend API
    *.css
  index.html
  vite.config.ts
  tsconfig.json
```
