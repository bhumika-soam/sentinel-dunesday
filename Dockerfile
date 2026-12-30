FROM node:22-slim AS web
WORKDIR /src
COPY contracts contracts
COPY frontend frontend
RUN cd frontend && npm install && npm run build

FROM python:3.12-slim
WORKDIR /app
COPY backend backend
COPY contracts contracts
RUN pip install --no-cache-dir -r backend/requirements.txt -r backend/planner/requirements.txt
COPY --from=web /src/frontend/dist frontend/dist
CMD uvicorn deploy:app --app-dir backend --host 0.0.0.0 --port ${PORT:-8000}
