# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information

project = 'PyIT2FLS'
copyright = '2024, Amir Arslan Haghrah'
author = 'Amir Arslan Haghrah'

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

templates_path = ['_templates']
exclude_patterns = []

# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'sphinx_rtd_theme'
html_static_path = ['_static']

html_title = 'PyIT2FLS'

extensions = ['sphinx.ext.autodoc', 
              'sphinx.ext.mathjax', ]

import re
import sys
from pathlib import Path

source_root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(source_root))
release = re.search(r"^\s*version='([^']+)'",
                    (source_root / 'setup.py').read_text(encoding='utf-8'), re.M).group(1)
version = release

html_theme_options = {
    # If False, expand all TOC entries
    'globaltoc_collapse': False,
    # If True, show hidden TOC entries
    'globaltoc_includehidden': False,
}









