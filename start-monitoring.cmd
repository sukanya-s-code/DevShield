@echo off
docker run -d --name devshield-prometheus --restart unless-stopped -p 127.0.0.1:9090:9090 -v "%~dp0prometheus.yml:/etc/prometheus/prometheus.yml:ro" prom/prometheus:latest
