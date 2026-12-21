FROM python:3.12-slim
WORKDIR /app
COPY llms_txt_gen.py /app/
ENTRYPOINT ["python3", "/app/llms_txt_gen.py", "mcp"]
