FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir fastapi uvicorn openai pydantic
COPY agent_service.py .
ENV AGENT_MAX_STEPS=6 TOOL_TIMEOUT_S=10
# never bake secrets into the image - pass them as environment variables / Key Vault references
EXPOSE 8000
CMD ["uvicorn", "agent_service:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]
