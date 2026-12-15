FROM python:3.13-slim

WORKDIR /app

RUN apt-get update && apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/*

RUN python -m pip uninstall -y pip

COPY app.py .

USER 65534:65534

EXPOSE 8000

CMD ["python", "-u", "app.py"]