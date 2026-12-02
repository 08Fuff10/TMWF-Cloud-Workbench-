#!/usr/bin/env python3
from __future__ import annotations
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
AUTHORING=ROOT/"authoring"
if str(AUTHORING) not in sys.path: sys.path.insert(0,str(AUTHORING))
from tmwf_authoring.cli import main
raise SystemExit(main())
