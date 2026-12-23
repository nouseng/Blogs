"""Shared pytest path configuration for christmas_tree tests."""

from __future__ import annotations

import sys
from pathlib import Path

BLOG_DIR = Path(__file__).resolve().parents[1]
if str(BLOG_DIR) not in sys.path:
    sys.path.insert(0, str(BLOG_DIR))
