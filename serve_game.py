import subprocess
import os
import sys
import http.server
import socketserver

GAME_DIR = "/home/runner/workspace/game"
BUILD_DIR = os.path.join(GAME_DIR, "build", "web")
PORT = int(os.environ.get("PORT", 8000))

print("Building game with pygbag...")
result = subprocess.run(
    [sys.executable, "-m", "pygbag", "--build", GAME_DIR],
    capture_output=False
)

if result.returncode != 0:
    print("Build failed!")
    sys.exit(1)

print(f"Build complete. Serving from {BUILD_DIR} on port {PORT}...")

os.chdir(BUILD_DIR)

class WasmHTTPHandler(http.server.SimpleHTTPRequestHandler):
    def guess_type(self, path):
        if str(path).endswith('.wasm'):
            return 'application/wasm'
        return super().guess_type(path)

    def end_headers(self):
        self.send_header('Cross-Origin-Opener-Policy', 'same-origin')
        self.send_header('Cross-Origin-Embedder-Policy', 'credentialless')
        super().end_headers()

    def log_message(self, format, *args):
        pass

socketserver.TCPServer.allow_reuse_address = True
with socketserver.TCPServer(("0.0.0.0", PORT), WasmHTTPHandler) as httpd:
    print(f"Serving at http://0.0.0.0:{PORT}/")
    httpd.serve_forever()
