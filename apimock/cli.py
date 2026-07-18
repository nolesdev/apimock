import argparse
import sys
import os
from .server import start_server

def main():
    parser = argparse.ArgumentParser(description='apimock - Instant mock API server')
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    serve_parser = subparsers.add_parser('serve', help='Serve a mock API from a config file')
    serve_parser.add_argument('config', help='Path to OpenAPI or YAML config file')
    serve_parser.add_argument('-p', '--port', type=int, default=5000, help='Port to run on')
    
    args = parser.parse_args()
    
    if args.command == 'serve':
        if not os.path.exists(args.config):
            print(f"Error: Config file '{args.config}' not found.")
            sys.exit(1)
        print(f"Starting apimock on port {args.port} using config {args.config}")
        print(f"Dashboard available at http://localhost:{args.port}/__apimock__")
        start_server(args.config, port=args.port)
    else:
        parser.print_help()

if __name__ == '__main__':
    main()
