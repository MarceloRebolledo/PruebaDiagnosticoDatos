FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY visualizer/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

COPY visualizer/app /app/visualizer_app

EXPOSE 8501

CMD ["streamlit", "run", "/app/visualizer_app/main.py", "--server.address=0.0.0.0", "--server.port=8501"]
