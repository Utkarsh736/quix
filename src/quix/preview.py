import webbrowser
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from quix.errors import QuixError


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # noqa: A002 - stdlib signature
        pass


def serve_site(directory: Path, port: int = 8000, open_browser: bool = True) -> None:
    directory = directory.resolve()
    if not directory.is_dir():
        raise QuixError(f"site directory not found: {directory}")
    handler = partial(_QuietHandler, directory=str(directory))
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    except OSError as exc:
        raise QuixError(f"could not bind 127.0.0.1:{port}: {exc}") from exc
    url = f"http://127.0.0.1:{port}/"
    print(f"Serving {directory} at {url} (Ctrl+C to stop)", flush=True)
    if open_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
