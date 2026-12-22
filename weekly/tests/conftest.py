"""Put weekly/ on sys.path so `import e2aweekly` works from any cwd."""
import sys
from pathlib import Path

WEEKLY = Path(__file__).resolve().parent.parent
if str(WEEKLY) not in sys.path:
    sys.path.insert(0, str(WEEKLY))
