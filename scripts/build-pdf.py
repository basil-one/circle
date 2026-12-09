#!/usr/bin/env python3
"""Command line entry point for the Circle3 PDF builder."""

import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from scripts.paper.builder import main

    main()
