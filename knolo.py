"""Local-only receipt demonstration. Python 3.10+ and pinned npm dependencies."""

import hashlib, json, os, pathlib, queue, shutil, subprocess, tempfile, threading, time
from contextlib import contextmanager

ROOT = pathlib.Path(__file__).resolve().parent
assert __debug__, "Run without Python optimization"
if not __debug__:
    raise RuntimeError("Do not disable verifier assertions with python -O")


def write(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


TOOL_PACKAGES = {"knolo": "cli", "knolo-box": "box", "knolo-mcp": "mcp"}


def argv(tool, *args):
    package = ROOT / "node_modules" / "@knolo" / TOOL_PACKAGES[tool]
    executable = package / read(package / "package.json")["bin"][tool]
    node = shutil.which("node")
    if not node or not executable.is_file():
        raise RuntimeError("Install Node and locked npm dependencies first")
    return [node, str(executable), *map(str, args)]


def isolated_env(home):
    env = {
        "PATH": os.environ["PATH"],
        "HOME": str(home),
        "USERPROFILE": str(home),
        "TMP": str(home),
        "TEMP": str(home),
        "TMPDIR": str(home),
    }
    for key in ("SystemRoot", "SYSTEMROOT", "SystemDrive", "SYSTEMDRIVE", "WINDIR"):
        if key in os.environ:
            env[key] = os.environ[key]
    return env


def command(home, tool, *args, check=True):
    return subprocess.run(
        argv(tool, *args),
        env=isolated_env(home),
        cwd=ROOT,
        check=check,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
    )


def result(home, tool, *args):
    return json.loads(command(home, tool, *args).stdout)


def build(out, src):
    with tempfile.TemporaryDirectory(prefix="paircheck-") as td:
        home = pathlib.Path(td)
        skills = home / "skills"
        managed = home / "managed"
        shutil.copytree(src, skills)
        managed.mkdir()
        config = home / "box.json"
        export = home / "export"
        command(
            home,
            "knolo-box",
            "init",
            "--config",
            config,
            "--skills",
            skills,
            "--managed-skills",
            managed,
            "--agent",
            "publisher",
        )
        command(home, "knolo-box", "build", "--config", config)
        rep = result(
            home,
            "knolo-box",
            "export",
            "--config",
            config,
            "--out",
            export,
            "--license",
            "Apache-2.0",
        )
        assert (
            rep["ok"]
            and not rep["findings"]
            and len(rep["images"]) == 1
            and rep["images"][0]["scope"] == "skills"
        )
        shutil.copyfile(export / "skills.v5", out / "skills.v5")
        shutil.copyfile(home / ".knolo" / "box" / "policy.json", out / "policy.json")
        pin = rep["images"][0]
        write(
            out / "pin.json",
            {
                "sha256": pin["sha256"],
                "stateRoot": pin["stateRoot"],
                "bytes": pin["bytes"],
                "chunks": pin["chunks"],
            },
        )


@contextmanager
def receiver(home, out):
    config = home / "knolo-mcp.json"
    audit = home / "audit"
    audit.mkdir()
    pack = out / "skills.v5"
    policy = out / "policy.json"
    digest = sha(pack)
    v = result(home, "knolo", "verify", pack)
    assert v["verified"]
    pinfo = read(out / "pin.json")
    assert (
        pinfo["sha256"] == digest
        and pinfo["stateRoot"] == v["stateRoot"]
        and pinfo["bytes"] == pack.stat().st_size
    )
    pin = result(
        home,
        "knolo",
        "mount",
        "add",
        "sha256:" + digest,
        "--path",
        pack,
        "--policy",
        policy,
        "--config",
        config,
        "--id",
        "skills",
        "--agent",
        "receiver",
        "--audit-dir",
        audit,
    )
    assert pin["ok"] and pin["stateRoot"] == v["stateRoot"]
    p = subprocess.Popen(
        argv("knolo-mcp", "--config", config),
        cwd=ROOT,
        env=isolated_env(home),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
    )
    lines = queue.Queue()

    def reader():
        try:
            for line in p.stdout:
                lines.put(line)
        finally:
            lines.put(None)

    threading.Thread(target=reader, daemon=True).start()
    counter = 0

    def send(o):
        p.stdin.write(json.dumps(o) + "\n")
        p.stdin.flush()

    def rpc(method, params):
        nonlocal counter
        counter += 1
        send({"jsonrpc": "2.0", "id": counter, "method": method, "params": params})
        deadline = time.monotonic() + 30
        while True:
            try:
                line = lines.get(timeout=max(0, deadline - time.monotonic()))
            except queue.Empty:
                raise TimeoutError("MCP response timed out")
            if line is None:
                raise RuntimeError("MCP server ended")
            o = json.loads(line)
            if o.get("id") != counter:
                continue
            if "error" in o:
                raise RuntimeError(o["error"])
            ret = o["result"]
            assert not ret.get("isError")
            return ret

    def call(name, arguments):
        r = rpc("tools/call", {"name": name, "arguments": arguments})
        return (
            r["structuredContent"]
            if "structuredContent" in r
            else json.loads(r["content"][0]["text"])
        )

    try:
        rpc(
            "initialize",
            {
                "protocolVersion": "2025-11-25",
                "capabilities": {},
                "clientInfo": {"name": "paircheck", "version": "0.4.0"},
            },
        )
        send({"jsonrpc": "2.0", "method": "notifications/initialized"})
        yield call, config, pin["stateRoot"]
    finally:
        if p.poll() is None:
            p.terminate()
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait(timeout=5)
        p.stdin.close()
        p.stdout.close()
