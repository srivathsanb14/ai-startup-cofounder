"""Record experiment results and update the verdict: see founder.py.

    python -m startup_cofounder.update outputs/<idea>.json H-D3=pass:"34 climbers a week, 55% matched"
"""
from .founder import main

if __name__ == "__main__":
    raise SystemExit(main())
