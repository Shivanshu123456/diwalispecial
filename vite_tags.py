import json, os
from django import template
from django.conf import settings
from django.utils.safestring import mark_safe

register = template.Library()

@register.simple_tag
def vite_asset(entry: str):
    """
    Loads a Vite-built JS or CSS asset from manifest.json
    Usage:
        {% vite_asset 'src/main.js' %}
    """
    manifest_path = os.path.join(settings.BASE_DIR, 'static', 'dist', 'manifest.json')
    if not os.path.exists(manifest_path):
        return mark_safe(f"<!-- ⚠ Manifest not found: {manifest_path} -->")

    try:
        with open(manifest_path) as f:
            manifest = json.load(f)
        file_info = manifest.get(entry)
        if not file_info:
            return mark_safe(f"<!-- ⚠ Entry {entry} not found in manifest -->")

        tags = []
        if 'css' in file_info:
            for css_file in file_info['css']:
                tags.append(f'<link rel="stylesheet" href="/static/dist/{css_file}">')
        tags.append(f'<script type="module" src="/static/dist/{file_info["file"]}"></script>')
        return mark_safe("\n".join(tags))

    except Exception as e:
        return mark_safe(f"<!-- ⚠ Error loading manifest: {str(e)} -->")
