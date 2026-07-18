import random
import uuid
from datetime import datetime, timezone
import string

def generate_fake(field_type, field_name=''):
    field_name = field_name.lower()
    
    # Try by name first
    if 'email' in field_name:
        return f"user_{random.randint(1,9999)}@example.com"
    if 'name' in field_name:
        names = ["Alice", "Bob", "Charlie", "Diana", "Eve", "Frank"]
        return random.choice(names)
    if 'id' in field_name:
        if field_type in ('integer', 'number'):
            return random.randint(1, 1000)
        return str(uuid.uuid4())
    if 'date' in field_name or 'time' in field_name:
        return datetime.now(timezone.utc).isoformat()
    if 'url' in field_name or 'link' in field_name:
        return f"https://example.com/{random.choice(string.ascii_lowercase for _ in range(5))}"
    
    # Try by type
    if field_type == 'string':
        return ''.join(random.choices(string.ascii_letters, k=8))
    elif field_type == 'integer':
        return random.randint(1, 100)
    elif field_type == 'number':
        return round(random.uniform(1.0, 100.0), 2)
    elif field_type == 'boolean':
        return random.choice([True, False])
    elif field_type == 'array':
        return []
    elif field_type == 'object':
        return {}
    
    return "mocked_value"

def generate_from_schema(schema):
    if not schema:
        return {}
        
    if 'type' not in schema:
        # Check if it has properties anyway
        if 'properties' in schema:
            schema['type'] = 'object'
        else:
            return "mocked_value"
            
    if schema['type'] == 'object':
        props = schema.get('properties', {})
        return {k: generate_from_schema(v) for k, v in props.items()}
    elif schema['type'] == 'array':
        items = schema.get('items', {'type': 'string'})
        return [generate_from_schema(items) for _ in range(random.randint(1, 3))]
    else:
        return generate_fake(schema['type'])

def generate_example(schema, field_name=''):
    if schema.get('example') is not None:
        return schema.get('example')
    if schema.get('default') is not None:
        return schema.get('default')
    
    if schema.get('type'):
        return generate_from_schema(schema)
        
    return generate_fake('string', field_name)
