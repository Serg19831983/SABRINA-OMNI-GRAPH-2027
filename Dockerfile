FROM python:3.12-slim
WORKDIR /app
COPY . .
EXPOSE 5050
CMD ["python", "omni_graph.py"]
