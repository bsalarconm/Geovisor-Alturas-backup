# serve_local.py
import http.server
import socketserver
import webbrowser
from pathlib import Path
from datetime import datetime
import sys

# === Config ===
# 1) Por defecto, servimos la carpeta donde está este .py (ideal si index.html está a la par)
DEFAULT_ROOT = Path(__file__).resolve().parent
# 2) Si pasas una ruta por argumento, la usamos como ROOT
ARG_ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
ROOT = ARG_ROOT if ARG_ROOT else DEFAULT_ROOT

PORT = 8000

class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    # Desactivar caché del lado del servidor
    def end_headers(self):
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        self.send_header("X-Served-Time", datetime.utcnow().isoformat() + "Z")
        super().end_headers()

    # Log más limpio en consola
    def log_message(self, fmt, *args):
        sys.stdout.write("%s - - [%s] %s\n" % (
            self.address_string(),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            fmt % args
        ))

def main():
    if not ROOT.exists():
        raise SystemExit(f"La carpeta no existe: {ROOT}")

    print("==============================================")
    print(f"Carpeta raíz que se servirá: {ROOT}")
    index_path = ROOT / "index.html"
    print(f"index.html esperado en:      {index_path} {'(ENCONTRADO)' if index_path.exists() else '(NO existe)'}")
    print("Sugerencia: edita ESTE index.html y recarga.")
    print("==============================================\n")

    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(("127.0.0.1", PORT), NoCacheHandler) as httpd:
        url = f"http://127.0.0.1:{PORT}/"
        print(f"Sirviendo carpeta: {ROOT}")
        print(f"URL: {url}\n(CTRL+C para detener)")
        try:
            webbrowser.open_new_tab(url)
        except Exception:
            pass
        httpd.serve_forever()

if __name__ == "__main__":
    main()