from flask import Flask, jsonify
from prometheus_flask_exporter import PrometheusMetrics
import random
import time

app = Flask(__name__)
metrics = PrometheusMetrics(app)

# Static info metric
metrics.info('app_info', 'Application info', version='1.0.0')


@app.route('/')
def home():
    return jsonify({"status": "ok", "message": "Welcome to Flask Prometheus Demo"})


@app.route('/api/fast')
def fast_endpoint():
    """Always fast endpoint - good for SLO tracking"""
    return jsonify({"response": "fast"})


@app.route('/api/slow')
def slow_endpoint():
    """Simulates variable latency"""
    delay = random.uniform(0.1, 0.5)
    time.sleep(delay)
    return jsonify({"response": "slow", "delay": delay})


@app.route('/api/error')
def error_endpoint():
    """Randomly fails ~20% of the time for SLO testing"""
    if random.random() < 0.2:
        return jsonify({"error": "Random failure"}), 500
    return jsonify({"response": "success"})


@app.route('/api/critical')
def critical_endpoint():
    """Critical endpoint with strict SLO requirements"""
    if random.random() < 0.05:
        return jsonify({"error": "Critical failure"}), 500
    time.sleep(random.uniform(0.01, 0.1))
    return jsonify({"response": "critical ok"})


@app.route('/health')
def health():
    return jsonify({"status": "healthy"})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5005)
