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

# Compare the prior passing AXe environment with today's default Homebrew
# version. Pin the historical upstream tap before its unchanged install.
if os.environ.get("QA_AXE") == "2.3.0":
    require(os.environ["QA_SIM_CASE"] == "live_agent_loop_sees_points_and_acts", "Agent only")
    insert("  HOMEBREW_NO_AUTO_UPDATE=1 brew install cameroncooke/axe/axe\n  axe --version\n  bounded() {", r'''  export HOMEBREW_NO_AUTO_UPDATE=1
  brew tap cameroncooke/axe
  tapdir=$(brew --repo cameroncooke/axe)
  commit=36f8b8e60ce1c15a808c92eb15371679c7fc62a5
  git -C "$tapdir" fetch --no-tags --depth=1 https://github.com/cameroncooke/homebrew-axe.git "$commit"
  git -C "$tapdir" checkout --detach "$commit"
  test "$(git -C "$tapdir" rev-parse HEAD)" = "$commit"
  grep -Fq '557bdd7b2b97e1f84ec316e45ab5614f00f37b43f20283a23a50173d039d6c8e' "$tapdir/Formula/axe.rb"
''')
    insert("  bounded() {", '''  axe --version 2>&1 | grep -F '2.3.0'
''')

# Read only fixed marker counts from the synthetic simulator. Never use a
# later reading to satisfy a failed application assertion.
if os.environ["QA_SIM_CASE"] == "live_agent_loop_sees_points_and_acts":
    def observe(label, path):
        return """  python3 - %s "$RUNNER_TEMP/%s" <<'PY'
import pathlib, sys
s = pathlib.Path(sys.argv[2]).read_text(errors="replace")
print("AXE_STATE", sys.argv[1], "General", s.count('"General"'), "Settings", s.count('"Settings"'), "home", s.count("Home screen icons"))
PY
""" % (label, path)
    insert("    probe home-button axe", observe("before-home", "settings-accessibility.log"))
    insert('  echo "Simulator-related process state', observe("before-test", "accessibility.log"))
    insert("  grep -Eq '^test result: ok\\. 1 passed' \"$RUNNER_TEMP/sim-case.log\"", '''  if (( failed != 0 )); then
    probe post-failure axe describe-ui --udid "$id"
''' + observe("after-failure", "post-failure.log") + '''  fi
''')
# The native runtime selector prefers the newest supported Duo (including the
# separate iPhone19-4 runtime). Use only the matched Xcode / iOS pair.
if os.environ.get("QA_PHONE_XCODE") == "27.1":
    require(os.environ["QA_SIM_CASE"] == "live_agent_loop_sees_points_and_acts", "Agent only")
    insert('    export DEVELOPER_DIR="/Applications/Xcode_$version.app', '''    if [[ $family == phone ]]; then version=27.1; fi
''')
if os.environ.get("QA_DUO_RUNTIME") == "27.2":
    require(os.environ["QA_SIM_CASE"].startswith("live_duo_"), "Duo only")
    insert('    export DEVELOPER_DIR="/Applications/Xcode_$version.app', '''    if [[ $family == duo ]]; then version=27.2; fi
''')
# A booted device can still have a busy SpringBoard. Sample the host before
# loading AXe, keeping the original boot and every service deadline intact.
if os.environ.get("QA_REQUIRE_QUIET") == "true":
    # Cold compilation runs before the 25-minute test step. Warm discovery
    # stays in that step. Never substitute a quiet sample for a service probe.
    insert("  # First launch loads the AXe frameworks.", '''  echo "Bounded load observation enabled"
  sysctl vm.swapusage
  sleep 90
''')
    insert('  selected_booted() {', '''  python3 - <<'PY'
import os, sys, time
end = time.monotonic() + 900
while True:
    load = os.getloadavg()[0]
    print("Preflight load average", round(load, 2), flush=True)
    if load < 10:
        print("Host load below 10. Starting the mandatory probes.", flush=True)
        break
    left = end - time.monotonic()
    if left <= 0:
        sys.exit("::error::No quiet host before readiness deadline. Original case untested.")
    time.sleep(min(left, 30))
PY
''')
else:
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
