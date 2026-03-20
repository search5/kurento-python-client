"""Sphinx configuration for kurento-client documentation."""
import os
import sys

# Source code path
sys.path.insert(0, os.path.abspath(".."))

# -- Project information --
project = "kurento-client"
copyright = "2024, Kurento"
author = "Kurento"
version = "7.3.1"
release = "7.3.1"

# -- General configuration --
extensions = [
    "sphinx.ext.autodoc",
    "sphinx.ext.autosummary",
    "sphinx.ext.viewcode",
    "sphinx.ext.intersphinx",
    "sphinx.ext.napoleon",
]

templates_path = ["_templates"]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

# -- Internationalization --
language = "en"
locale_dirs = ["locale/"]
gettext_compact = False
gettext_uuid = True

# -- Options for HTML output --
html_theme = "sphinx_rtd_theme"
html_static_path = ["_static"]

html_theme_options = {
    "logo_only": False,
    "display_version": True,
    "prev_next_buttons_location": "bottom",
    "style_external_links": True,
    "navigation_depth": 4,
}

html_context = {
    "languages": [
        ("en", "/en/"),
        ("ko", "/ko/"),
    ],
    "display_github": False,
}

# -- autodoc --
autodoc_member_order = "bysource"
autodoc_typehints = "description"
autodoc_default_options = {
    "members": True,
    "undoc-members": False,
    "show-inheritance": True,
}

# -- autosummary --
autosummary_generate = True

# -- intersphinx --
intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
}

# -- napoleon --
napoleon_google_docstring = False
napoleon_numpy_docstring = False
napoleon_use_rtype = False
