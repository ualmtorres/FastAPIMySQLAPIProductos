FROM python:3.9-slim

WORKDIR /app

COPY ./requirements.app.txt /tmp/requirements.txt

RUN pip install -r /tmp/requirements.txt

EXPOSE 8501

CMD ["streamlit", "run", "main.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
