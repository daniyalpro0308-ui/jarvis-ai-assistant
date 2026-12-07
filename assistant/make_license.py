"""Create a Jarvis Pro licence code to give a buyer.

Run from the openjarvis folder:
    .venv\\Scripts\\python.exe assistant\\make_license.py month
    .venv\\Scripts\\python.exe assistant\\make_license.py 5month

The secret must match the running server. If you changed JARVIS_LICENSE_SECRET
(recommended before selling), set the same value here via the environment:
    set JARVIS_LICENSE_SECRET=your-secret   (Windows)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import server  # noqa: E402

plan = sys.argv[1] if len(sys.argv) > 1 else "month"
if plan not in server.PLANS:
    print(f"Unknown plan '{plan}'. Use one of: {', '.join(server.PLANS)}")
    raise SystemExit(1)

code, expiry = server.make_license(server.PLANS[plan])
print(f"Plan:    {plan} ({server.PLANS[plan]} days)")
print(f"Expires: {expiry}")
print(f"Code:    {code}")
print("\nGive this code to the buyer. They paste it in Settings > Jarvis Pro > Unlock.")
