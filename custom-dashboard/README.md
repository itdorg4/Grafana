# Custom Dashboard (prometheus-flask-exporter)

Uses `prometheus-flask-exporter` with a custom SLI/SLO dashboard.

## Quick Start

```bash
cd custom-dashboard
docker-compose up --build
```

## Access

| Service     | URL                    | Credentials    |
|-------------|------------------------|----------------|
| Flask App   | http://localhost:5005  | -              |
| Prometheus  | http://localhost:9090  | -              |
| Grafana     | http://localhost:3000  | admin / admin  |

## How It Works

### Data Flow

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                             │
│  1. Flask App receives HTTP requests                                        │
│     ↓                                                                       │
│  2. prometheus-flask-exporter automatically tracks each request:            │
│     - Counts requests by endpoint, method, status code                      │
│     - Measures response time (latency histogram)                            │
│     ↓                                                                       │
│  3. Metrics exposed at http://flask-app:5005/metrics                        │
│     ↓                                                                       │
│  4. Prometheus scrapes /metrics every 15 seconds                            │
│     ↓                                                                       │
│  5. Grafana queries Prometheus to display dashboards & trigger alerts       │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

### What prometheus-flask-exporter Does

In `app.py`, these two lines enable automatic metrics collection:

```python
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
metrics = PrometheusMetrics(app)  # <-- This line does all the magic!
```

**That's it!** The library automatically:
- Creates a `/metrics` endpoint on your Flask app
- Tracks every HTTP request (count, latency, status code, endpoint, method)
- Exposes metrics in Prometheus format

### Metrics Exposed

Visit http://localhost:5005/metrics to see raw metrics like:

```
# HELP flask_http_request_total Total number of HTTP requests
# TYPE flask_http_request_total counter
flask_http_request_total{endpoint="/",method="GET",status="200"} 42.0
flask_http_request_total{endpoint="/api/error",method="GET",status="500"} 8.0

# HELP flask_http_request_duration_seconds HTTP request latency
# TYPE flask_http_request_duration_seconds histogram
flask_http_request_duration_seconds_bucket{le="0.5",endpoint="/api/slow",...} 15.0
flask_http_request_duration_seconds_bucket{le="1.0",endpoint="/api/slow",...} 20.0
```

### How Prometheus Collects Data

In `prometheus/prometheus.yml`:

```yaml
scrape_configs:
  - job_name: 'flask-app'
    static_configs:
      - targets: ['flask-app:5005']  # Flask app address
    metrics_path: /metrics            # Endpoint to scrape
```

Prometheus pulls metrics from `/metrics` every 15 seconds and stores them in its time-series database.

### How Grafana Displays Data

Grafana queries Prometheus using PromQL. Example queries in the dashboard:

| Panel | PromQL Query |
|-------|--------------|
| Availability | `100 * (1 - sum(rate(flask_http_request_total{status=~"5.."}[5m])) / sum(rate(flask_http_request_total[5m])))` |
| Error Rate | `100 * sum(rate(flask_http_request_total{status=~"5.."}[5m])) / sum(rate(flask_http_request_total[5m]))` |
| P95 Latency | `histogram_quantile(0.95, sum(rate(flask_http_request_duration_seconds_bucket[5m])) by (le))` |
| Request Rate | `sum(rate(flask_http_request_total[5m]))` |

### Traffic Generator

The `load-generator` container in docker-compose continuously hits all endpoints to generate metrics:

```yaml
load-generator:
  command:
    - -c
    - |
      while true; do
        curl -s http://flask-app:5005/
        curl -s http://flask-app:5005/api/fast
        curl -s http://flask-app:5005/api/slow
        curl -s http://flask-app:5005/api/error
        curl -s http://flask-app:5005/api/critical
        sleep 1
      done
```

Without traffic, there would be no metrics to display!

## Features

- **Zero config metrics**: Just add `PrometheusMetrics(app)` to your Flask app
- **Auto-instrumentation**: All routes automatically tracked
- **Grafana alerts**: SLO-based alerting configured in Grafana
- **Pre-built dashboard**: SLI/SLO panels with thresholds

## Stop

```bash
docker-compose down -v
```
