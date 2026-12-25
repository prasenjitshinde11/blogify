import os
import sys


def _reexec_in_venv():
    """Auto-activate the project virtualenv when run directly with system Python."""
    _base_dir = os.path.dirname(os.path.abspath(__file__))
    for _candidate in [
        os.path.join(_base_dir, 'venv', 'Scripts', 'python.exe'),
        os.path.join(_base_dir, 'venv', 'bin', 'python'),
        os.path.join(_base_dir, '.venv', 'Scripts', 'python.exe'),
        os.path.join(_base_dir, '.venv', 'bin', 'python'),
    ]:
        if os.path.exists(_candidate) and os.path.realpath(sys.executable).lower() != os.path.realpath(_candidate).lower():
            import subprocess
            try:
                sys.exit(subprocess.run([_candidate] + sys.argv).returncode)
            except KeyboardInterrupt:
                sys.exit(0)


if __name__ == "__main__":
    _reexec_in_venv()

from werkzeug.middleware.proxy_fix import ProxyFix
from flaskblog import create_app

app = create_app()

# Render (and most PaaS) sit behind a reverse proxy that terminates HTTPS.
# ProxyFix tells Flask to trust the X-Forwarded-* headers so that:
#   - CSRF validation works (Referer / Origin checks use https://)
#   - Session cookies are set with Secure flag correctly
#   - url_for() generates https:// URLs
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)


if __name__ == "__main__":
    debug = os.environ.get("FLASK_DEBUG", "").lower() in ("1", "true", "yes")
    app.run(debug=debug)

