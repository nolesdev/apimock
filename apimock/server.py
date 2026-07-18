import os
import time
import random
from flask import Flask, jsonify, request, render_template, redirect, url_for
from .parser import parse_config
from .fakers import generate_from_schema

app = Flask(__name__)
app.config['CONFIG_FILE'] = None
app.config['CONFIG_MTIME'] = 0
app.config['ROUTES_CONFIG'] = []
app.config['REQUEST_HISTORY'] = []
app.config['GLOBAL_ERRORS'] = False

def reload_config_if_changed():
    config_file = app.config['CONFIG_FILE']
    if not config_file or not os.path.exists(config_file):
        return
        
    current_mtime = os.path.getmtime(config_file)
    if current_mtime > app.config['CONFIG_MTIME']:
        try:
            config = parse_config(config_file)
            app.config['ROUTES_CONFIG'] = config.get('routes', [])
            app.config['CONFIG_MTIME'] = current_mtime
            print(f"Reloaded config from {config_file}")
        except Exception as e:
            print(f"Error reloading config: {e}")

@app.before_request
def before_request():
    if request.path.startswith('/__apimock__'):
        return
        
    reload_config_if_changed()
    
    app.config['REQUEST_HISTORY'].insert(0, {
        'timestamp': time.strftime("%Y-%m-%d %H:%M:%S"),
        'method': request.method,
        'path': request.path,
        'ip': request.remote_addr,
        'status': 200
    })
    app.config['REQUEST_HISTORY'] = app.config['REQUEST_HISTORY'][:100]

def match_route(method, path):
    routes = app.config['ROUTES_CONFIG']
    for r in routes:
        if r['method'] == method and r['path'] == path:
            return r
    return None

@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'PATCH', 'DELETE'])
@app.route('/', defaults={'path': ''}, methods=['GET', 'POST', 'PUT', 'PATCH', 'DELETE'])
def catch_all(path):
    if request.path.startswith('/__apimock__'):
        return None
        
    route_path = '/' + path if path else '/'
    route = match_route(request.method, route_path)
    
    if not route:
        route = match_route(request.method, request.path)
        
    if not route:
        app.config['REQUEST_HISTORY'][0]['status'] = 404
        return jsonify({'error': 'Not found in mock config'}), 404
        
    delay = route.get('delay', 0)
    if delay > 0:
        time.sleep(delay / 1000.0)
        
    error_rate = route.get('error_rate', 0)
    if app.config.get('GLOBAL_ERRORS') or (error_rate > 0 and random.randint(1, 100) <= error_rate):
        error_code = random.choice([400, 404, 429, 500, 503])
        app.config['REQUEST_HISTORY'][0]['status'] = error_code
        return jsonify({'error': f'Simulated error {error_code}'}), error_code
        
    response_data = {}
    if route.get('response') is not None:
        response_data = route['response']
    elif route.get('schema'):
        response_data = generate_from_schema(route['schema'])
        
    app.config['REQUEST_HISTORY'][0]['status'] = 200
    return jsonify(response_data)

@app.route('/__apimock__')
def dashboard():
    routes = app.config['ROUTES_CONFIG']
    history = app.config['REQUEST_HISTORY']
    return render_template('dashboard.html', routes=routes, history=history, global_errors=app.config.get('GLOBAL_ERRORS', False))

@app.route('/__apimock__/toggle_errors', methods=['POST'])
def toggle_errors():
    app.config['GLOBAL_ERRORS'] = not app.config.get('GLOBAL_ERRORS', False)
    return redirect(url_for('dashboard'))

def start_server(config_file, port=5000):
    app.config['CONFIG_FILE'] = config_file
    reload_config_if_changed()
    app.run(host='0.0.0.0', port=port, threaded=True)
