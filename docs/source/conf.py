# Configuration file for the Sphinx documentation builder.

from pathlib import Path

# -- Project information

project = 'ACZN Algo Docs'
copyright = '2026, Pejoy Pan'
author = 'Pejoy Pan'

version = '3.17.23'
release = version

# -- General configuration

extensions = [
    'sphinx.ext.duration',
    'sphinx.ext.doctest',
    'sphinx.ext.autodoc',
    'sphinx.ext.autosummary',
    'sphinx.ext.intersphinx',
    'sphinxcontrib.mermaid',
    'myst_parser'
]

myst_fence_as_directive = ['mermaid']
mermaid_light_theme = 'default'
mermaid_dark_theme = mermaid_light_theme
mermaid_height = 'auto'
mermaid_config = {'sequence': {'mirrorActors': False}}

intersphinx_mapping = {
    'python': ('https://docs.python.org/3/', None),
    'sphinx': ('https://www.sphinx-doc.org/en/master/', None),
}
intersphinx_disabled_domains = ['std']

templates_path = ['_templates']

# -- Options for HTML output

html_theme = 'sphinx_rtd_theme'
html_search_language = 'zh'
html_search_options = {'dict': str(Path(__file__).with_name('search-terms.txt'))}

# -- Options for EPUB output
epub_show_urls = 'footnote'
