# Libraries
import os
from flask import Blueprint, url_for, send_from_directory, abort
from datetime import datetime

from flask import current_app

# Initialize
router = Blueprint("main", __name__)

@router.route("/test")
def test():
    return {'data': 'test success', "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

_UPLOADS_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "uploads"))

@router.route("/uploads/<path:filename>")
def serve_upload(filename):
    """Serve locally-stored uploads (X-ray images, GradCAM heatmaps)."""
    safe_path = os.path.abspath(os.path.join(_UPLOADS_ROOT, filename))
    if not safe_path.startswith(_UPLOADS_ROOT):
        abort(404)
    directory, fname = os.path.split(safe_path)
    return send_from_directory(directory, fname)

def has_no_empty_params(rule):
    defaults = rule.defaults if rule.defaults is not None else ()
    arguments = rule.arguments if rule.arguments is not None else ()
    return len(defaults) >= len(arguments)

# List registered routes
@router.route("/site-map")
def site_map():
    links = []
    for rule in current_app.url_map.iter_rules():
        # Skip rules that require parameters not provided by defaults
        if has_no_empty_params(rule):
            try:
                url = url_for(rule.endpoint, **(rule.defaults or {}))
                methods = ','.join(rule.methods) # type: ignore
                links.append((url, rule.endpoint, methods))
            except BuildError: # type: ignore
                # Skip routes that cannot be built
                continue
    # links is now a list of url, endpoint, methods tuples
    return {"routes": links}

@router.route("/some-post", methods=["POST"])
def some_post():
    return {"data": "some post success"}
