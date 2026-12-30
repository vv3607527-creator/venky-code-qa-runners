#!/usr/bin/env python3
"""Insert only host warm-up and measurement into a *copy* of the pinned QA driver."""
import os
from pathlib import Path
import subprocess
import sys

def require(ok, message):
    if not ok:
        sys.exit(message)

require(os.environ.get("GITHUB_REPOSITORY") == "vv3607527-creator/venky-code-qa-runners"
        and os.environ.get("RUNNER_ENVIRONMENT") == "github-hosted"
        and os.environ.get("RUNNER_OS") == "macOS"
        and os.environ.get("RUNNER_ARCH") == "ARM64"
        and os.environ.get("LAB") == "sim-headless", "Hosted Apple silicon only")
require(subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
        == "69788707a4bb99c02b73a7342e4559118b3f8e29", "Unexpected candidate")
subprocess.run(["git", "diff", "--exit-code", "HEAD", "--", "src-tauri", "scripts/qa/tool-tests.sh"], check=True)
directory = Path(os.environ["RUNNER_TEMP"])
original = Path("scripts/qa/tool-tests.sh").read_text()
script = original
def insert(before, content):
    global script
    require(script.count(before) == 1, "Unexpected upstream driver")
    script = script.replace(before, content + before, 1)

# The native runtime selector prefers the newest supported Duo (including the
# separate iPhone19-4 runtime). Use only the matched Xcode / iOS pair.
if os.environ.get("QA_DUO_RUNTIME") == "27.2":
    require(os.environ["QA_SIM_CASE"].startswith("live_duo_"), "Duo only")
    insert('    export DEVELOPER_DIR="/Applications/Xcode_$version.app', '''    if [[ $family == duo ]]; then version=27.2; fi
''')
# A booted device can still have a busy SpringBoard. Sample the host before
# loading AXe, keeping the original boot and every service deadline intact.
insert("  # First launch loads the AXe frameworks.", r'''  echo "Observing post-boot services before framework discovery"
  sysctl vm.swapusage
  sleep 90
  run_quiet_check() {
    python3 - <<'PY'
import os, sys
load = os.getloadavg()[0]
print("Preflight load average", round(load, 2))
sys.exit(0 if load < 10 else 1)
PY
  }
  for sample in 1 2 3 4; do
    if run_quiet_check; then break; fi
    sleep 15
  done
''')
insert('  warm=0\n  bounded 40 axe', '''  if [[ $family == duo ]]; then sleep 80; fi
  sleep 35
''')
insert('  selected_booted() {', '''  sleep 12
  if [[ $family == duo ]]; then
    for sample in 1 2 3 4; do
      if run_quiet_check; then break; fi
      sleep 30
    done
  fi
''')
insert('    probe settings-accessibility axe', '''    # Let the just-launched Settings window render before inspecting it.
    sleep 15
''')
insert('  probe accessibility axe', '''  sleep 3
''')
insert('      label="resolver-$sample"', '''      if [[ $sample == 2 ]]; then sleep 15; fi
''')
# Every original line must still be present in order, including failure exits.
lines = iter(script.splitlines())
require(all(line in lines for line in original.splitlines()), "Driver was changed")
out = directory / "phase7-sim.sh"
with out.open("x") as handle:
    handle.write(script)
subprocess.run(["bash", "-n", str(out)], check=True)
print("Retained all upstream lines, probes, exact test selectors and deadlines.")
