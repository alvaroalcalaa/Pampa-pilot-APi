---
title: pampa-pilot-api
emoji: 🌱
colorFrom: green
colorTo: gray
sdk: docker
app_port: 7860
---

# Pampa Pilot API

Backend FastAPI para AgroCopilot AI / Pampa Pilot.

## Módulos

- `app/main.py`: arranque de la app y CORS.
- `app/routes/*`: endpoints agrupados por dominio.
- `app/services/*`: lógica de negocio y agronomía.
- `app/schemas.py`: contratos de request/response.
- `app/data/mock_data.py`: datasets base y knowledge base técnica.
- `app/core/config.py`: configuración por entorno.

## Endpoints

- `GET /health`
- `GET /dashboard/overview`
- `GET /mapa/lotes`
- `GET /advisor/semillas`
- `POST /dtc/diagnose`
- `POST /finance/simulate`
- `POST /orchestrator/analyze`
- `POST /agronomist/analyze`
