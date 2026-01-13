# Flask Prometheus Demo with SLI/SLO Monitoring

Two approaches for Flask monitoring with Prometheus and Grafana.

## Options

### 1. Custom Dashboard (`custom-dashboard/`)

Uses `prometheus-flask-exporter` with a custom SLI/SLO dashboard.

```bash
cd custom-dashboard
docker-compose up --build
```

**Pros:**
- Simpler setup (no StatsD exporter needed)
- Direct Prometheus metrics from Flask
- Custom dashboard designed for SLI/SLO monitoring

### 2. StatsD Dashboard (`statsd-dashboard/`)

Uses StatsD with `statsd_exporter` - compatible with [Grafana Dashboard 16111](https://grafana.com/grafana/dashboards/16111-flask-monitoring/).

```bash
cd statsd-dashboard
docker-compose up --build
```

**Pros:**
- Compatible with Grafana community dashboard 16111
- Standard StatsD protocol (works with many languages)
- More flexible metric naming

## Access (both setups)

| Service     | URL                    | Credentials    |
|-------------|------------------------|----------------|
| Flask App   | http://localhost:5005  | -              |
| Prometheus  | http://localhost:9090  | -              |
| Grafana     | http://localhost:3000  | admin / admin  |

## SLOs (both setups)

| SLO              | Target   |
|------------------|----------|
| Availability     | > 99.9%  |
| P95 Latency      | < 500ms  |
| Error Rate       | < 1%     |

## Architecture Comparison

**Custom Dashboard:**
```
Flask App → Prometheus → Grafana
   (prometheus-flask-exporter)
```

**StatsD Dashboard:**
```
Flask App → statsd_exporter → Prometheus → Grafana
   (statsd UDP)
```

## Stop

```bash
docker-compose down -v
```
