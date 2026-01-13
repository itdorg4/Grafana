# StatsD Dashboard (Grafana 16111)

Uses StatsD with `statsd_exporter` - compatible with [Grafana Dashboard 16111](https://grafana.com/grafana/dashboards/16111-flask-monitoring/).

## Architecture

```
┌─────────────┐     ┌─────────────────┐     ┌─────────────┐     ┌─────────────┐
│  Flask App  │────▶│ statsd_exporter │────▶│ Prometheus  │────▶│   Grafana   │
│   :5005     │ UDP │     :9102       │     │    :9090    │     │    :3000    │
└─────────────┘     └─────────────────┘     └─────────────┘     └─────────────┘
```

## Quick Start

```bash
cd statsd-dashboard
docker-compose up --build
```

## Access

| Service          | URL                    | Credentials    |
|------------------|------------------------|----------------|
| Flask App        | http://localhost:5005  | -              |
| StatsD Exporter  | http://localhost:9102  | -              |
| Prometheus       | http://localhost:9090  | -              |
| Grafana          | http://localhost:3000  | admin / admin  |

## Features

- Uses `statsd` Python library to send metrics via UDP
- `statsd_exporter` converts StatsD metrics to Prometheus format
- Dashboard based on [Grafana Dashboard 16111](https://grafana.com/grafana/dashboards/16111-flask-monitoring/)
- Grafana-based alerting

## StatsD Metrics

| Metric                      | Type      | Description              |
|-----------------------------|-----------|--------------------------|
| `flask_request_total`       | Counter   | Total request count      |
| `flask_request_errors_total`| Counter   | Total error count        |
| `flask_request_count`       | Counter   | Requests by endpoint     |
| `flask_request_latency_seconds` | Histogram | Latency by endpoint  |

## Stop

```bash
docker-compose down -v
```
