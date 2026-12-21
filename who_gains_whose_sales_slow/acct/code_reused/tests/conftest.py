"""Trimmed conftest for the reused accounting tests: the original conftest also imports the wage-gap modules
(features, forecast, score), which are not reused in this study. test_accounting.py needs only code/accounting.py."""
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
