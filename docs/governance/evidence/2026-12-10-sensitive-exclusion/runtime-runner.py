import hashlib
import json
import os
from pathlib import Path
import socket
import subprocess
import tempfile
from datetime import datetime, timezone

here = Path(__file__).resolve().parent
lab = here.parents[2] / "labs-credit-sensitive-variant/l03-governance"
project = "ops-ghv-l03-sensitive-runtime"
image = "oais-lab:l03-no-sensitive-20261210t194346z"
expected = "sha256:59f1855ae7daeea7d6f80f8dac1a0e35ad6e1bec2e53481868d6c2d786d2034d"
out = Path(tempfile.mkdtemp(prefix="sensitive-runtime-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-", dir=here.parent))
env = {**os.environ, "GATEWAY_PORT": "127.0.0.1:8403", "RETENTION_SECONDS": "900"}
compose = ["docker", "compose", "-p", project, "-f", str(lab / "compose.yaml"), "-f", str(here / "compose.pinned.yaml")]
def run(args, label, timeout=60, stdin=None):
    p = subprocess.run(args, input=stdin, text=True, capture_output=True, env=env, cwd=lab, timeout=timeout)
    (out / (label + ".stdout")).write_text(p.stdout)
    (out / (label + ".stderr")).write_text(p.stderr)
    if p.returncode:
        raise RuntimeError(f"{label}: exit {p.returncode}; see {out}")
    return p.stdout

print("Evidence:", out, flush=True)
receipt = {"project": project, "image": expected, "started_at": datetime.now(timezone.utc).isoformat(), "plan_sha256": hashlib.sha256((here / "PLAN.md").read_bytes()).hexdigest(), "check_sha256": hashlib.sha256((here / "check_runtime.py").read_bytes()).hexdigest()}
started = False
try:
    assert not run(["docker", "ps", "-aq", "--filter", "label=com.docker.compose.project=" + project], "existing-containers").strip()
    assert not run(["docker", "volume", "ls", "-q", "--filter", "label=com.docker.compose.project=" + project], "existing-volumes").strip()
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 8403))
    assert run(["docker", "image", "inspect", "--format", "{{.Id}}", image], "image").strip() == expected
    run(compose + ["config"], "compose-effective")
    started = True
    run(compose + ["up", "-d", "--no-build", "--wait", "--wait-timeout", "90", "redis", "postgres", "gateway", "scorer", "decider"], "startup", timeout=115)
    run(compose + ["ps", "--format", "json"], "services")
    payload = run(compose + ["exec", "-T", "gateway", "python", "-"], "checks", timeout=120, stdin=(here / "check_runtime.py").read_text())
    data = json.loads(payload)
    receipt.update({"passed": data["passed"], "checks_passed": sum(data["checks"].values()), "checks_total": len(data["checks"]), "applications": len(data["applications"]), "levels": data["levels"], "checks_sha256": hashlib.sha256(payload.encode()).hexdigest()})
except Exception as error:
    receipt.update({"passed": False, "error": repr(error)})
finally:
    if started:
        try:
            run(compose + ["exec", "-T", "gateway", "python", "-m", "lab.faults", "level", "1"], "final-controls")
            receipt["level1_restored"] = True
        except Exception as error:
            receipt["cleanup_error"] = repr(error)
    receipt["finished_at"] = datetime.now(timezone.utc).isoformat()
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt, indent=2), flush=True)
raise SystemExit(0 if receipt.get("passed") else 1)
