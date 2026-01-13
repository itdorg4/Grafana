from flask import Flask, jsonify
import statsd
import random
import time
from functools import wraps

app = Flask(__name__)

# StatsD client - sends metrics to statsd_exporter
stats = statsd.StatsClient('statsd-exporter', 9125, prefix='flask')


def track_request(endpoint_name):
    """Decorator to track request metrics via StatsD"""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                response = f(*args, **kwargs)
                status_code = response[1] if isinstance(response, tuple) else 200
                stats.incr(f'request.{endpoint_name}.{status_code}')
                stats.incr(f'request.total')
                if status_code >= 500:
                    stats.incr(f'request.errors')
                return response
            finally:
                elapsed = (time.time() - start_time) * 1000  # ms
                stats.timing(f'request.{endpoint_name}.latency', elapsed)
                stats.timing(f'request.latency', elapsed)
        return wrapper
    return decorator


@app.route('/')
@track_request('home')
def home():
    return jsonify({"status": "ok", "message": "Welcome to Flask StatsD Demo"})


@app.route('/api/fast')
@track_request('fast')
def fast_endpoint():
    """Always fast endpoint - good for SLO tracking"""
    return jsonify({"response": "fast"})


@app.route('/api/slow')
@track_request('slow')
def slow_endpoint():
    """Simulates variable latency"""
    delay = random.uniform(0.1, 0.5)
    time.sleep(delay)
    return jsonify({"response": "slow", "delay": delay})


@app.route('/api/error')
@track_request('error')
def error_endpoint():
    """Randomly fails ~20% of the time for SLO testing"""
    if random.random() < 0.2:
        return jsonify({"error": "Random failure"}), 500
    return jsonify({"response": "success"})


@app.route('/api/critical')
@track_request('critical')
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
