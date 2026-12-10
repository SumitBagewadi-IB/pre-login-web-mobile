"""Imports every pages_*.py module so each one registers its pages (shell.reg) before anything renders or links."""
import os, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
import shell, pages_a, pages_b, pages_c
MODULES = ['pages_blog', 'pages_calc', 'pages_corp', 'pages_inv', 'pages_prod', 'pages_tools', 'pages_records']
for m in MODULES:
    if os.path.exists(os.path.join(HERE, m + '.py')): importlib.import_module(m)
shell.LOCAL.setdefault('/stock/reliance-industries-ltd', '../stock-page/index.html')   # legacy Reliance pages (built by source/build.py)
