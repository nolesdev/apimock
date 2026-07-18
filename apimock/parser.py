import yaml
import json

def parse_config(file_path):
    with open(file_path, 'r') as f:
        if file_path.endswith('.json'):
            data = json.load(f)
        else:
            data = yaml.safe_load(f)
            
    # Detect if OpenAPI
    if 'openapi' in data or 'swagger' in data:
        return parse_openapi(data)
    else:
        return parse_simple(data)

def parse_openapi(data):
    routes = []
    paths = data.get('paths', {})
    for path, methods in paths.items():
        # OpenAPI uses {param}, Flask uses <param>
        flask_path = path.replace('{', '<').replace('}', '>')
        for method, details in methods.items():
            if method.lower() not in ['get', 'post', 'put', 'patch', 'delete']:
                continue
                
            route = {
                'path': flask_path,
                'method': method.upper(),
                'delay': 0,
                'error_rate': 0,
                'response': None,
                'schema': None
            }
            
            # Extract response schema
            responses = details.get('responses', {})
            success_resp = responses.get('200', responses.get('201', responses.get('default', {})))
            content = success_resp.get('content', {})
            json_content = content.get('application/json', {})
            schema = json_content.get('schema')
            
            if schema:
                route['schema'] = schema
            elif 'example' in json_content:
                route['response'] = json_content['example']
                
            routes.append(route)
            
    return {'routes': routes}

def parse_simple(data):
    routes = []
    for path, details in data.get('routes', {}).items():
        if isinstance(details, dict) and 'method' in details:
            method = details.get('method', 'GET').upper()
            route = {
                'path': path,
                'method': method,
                'delay': details.get('delay', 0),
                'error_rate': details.get('error_rate', 0),
                'response': details.get('response'),
                'schema': details.get('schema')
            }
            routes.append(route)
        elif isinstance(details, dict):
            route = {
                'path': path,
                'method': 'GET',
                'delay': details.get('delay', 0),
                'error_rate': details.get('error_rate', 0),
                'response': details,
                'schema': None
            }
            routes.append(route)
        else:
             route = {
                'path': path,
                'method': 'GET',
                'delay': 0,
                'error_rate': 0,
                'response': details,
                'schema': None
            }
             routes.append(route)
    return {'routes': routes}
