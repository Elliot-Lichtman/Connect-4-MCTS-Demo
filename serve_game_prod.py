import os
import http.server
import socketserver

BUILD_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "game", "build", "web")
PORT = int(os.environ.get("PORT", 8000))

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
    print(f"Serving game at http://0.0.0.0:{PORT}/")
    httpd.serve_forever()
