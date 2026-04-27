"""
Quick startup script for frontend
"""
import os
import sys
import http.server
import socketserver

def main():
    """Start the frontend server"""
    print("🎨 Starting Crop Intelligence Frontend...")
    print("=" * 60)
    
    # Get frontend directory
    frontend_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(frontend_dir)
    
    print(f"📍 Working directory: {os.getcwd()}")
    print("🌐 Frontend running on http://127.0.0.1:8001")
    print("=" * 60)
    
    # Start HTTP server with IPv4
    PORT = 8001
    HOST = "127.0.0.1"
    Handler = http.server.SimpleHTTPRequestHandler
    
    with socketserver.TCPServer((HOST, PORT), Handler) as httpd:
        print(f"✅ Server started. Press Ctrl+C to stop.")
        print(f"🌐 Open your browser: http://{HOST}:{PORT}")
        httpd.serve_forever()

if __name__ == "__main__":
    main()