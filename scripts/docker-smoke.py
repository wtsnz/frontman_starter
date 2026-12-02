import json
import re
import secrets
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

image = sys.argv[1] if len(sys.argv) > 1 else "frontman-starter"
name = f"frontman-smoke-{secrets.token_hex(4)}"
volume = f"{name}-data"


def free_port():
    with socket.socket() as reservation:
        reservation.bind(("127.0.0.1", 0))
        return str(reservation.getsockname()[1])


def docker(*args, check=True, **kwargs):
    return subprocess.run(["docker", *args], check=check, **kwargs)


def get(path):
    try:
        with urllib.request.urlopen(f"{origin}{path}", timeout=5) as response:
            return response.status, response.read().decode()
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode()


def running():
    result = subprocess.run(["docker", "inspect", "-f", "{{.State.Running}}", name],
                            capture_output=True, text=True)
    return result.stdout.strip() == "true"


def wait_ready():
    deadline = time.monotonic() + 60
    body = ""
    while time.monotonic() < deadline:
        if not running():
            raise RuntimeError("Container exited before it became ready")
        try:
            status, body = get("/health/ready")
            if status == 200:
                return
        except OSError:
            pass
        time.sleep(0.5)
    raise RuntimeError(f"Container did not become ready: {body}")


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


port = free_port()
origin = f"http://localhost:{port}"
env = ["-e", "DATABASE_PATH=/data/app.db",
       "-e", f"SECRET_KEY_BASE={secrets.token_urlsafe(64)}",
       "-e", f"AUTH_TOKEN_SECRET={secrets.token_urlsafe(64)}",
       "-e", f"PUBLIC_ORIGIN={origin}",
       "-e", "PHX_HOST=localhost"]

docker("volume", "create", volume, stdout=subprocess.DEVNULL)
try:
    docker("run", "--rm", *env, "-v", f"{volume}:/data", image,
           "bin/frontman_starter", "eval", "FrontmanStarter.Release.migrate()")
    docker("run", "-d", "--name", name, *env, "-e", "PHX_SERVER=true", "-v", f"{volume}:/data",
           "-p", f"127.0.0.1:{port}:4000", image, stdout=subprocess.DEVNULL)
    try:
        wait_ready()
        _, health = get("/health/ready")
        print(f"Ready: {json.loads(health)}")

        status, login = get("/login")
        check(status == 200, f"/login returned {status}")
        check(re.search(r"<form[^>]*method=\"post\"", login), "/login has no server-rendered form")

        asset = re.search(r"/assets/[^\"]+\.js", login)
        check(asset, "/login references no JavaScript asset")
        status, _ = get(asset.group(0))
        check(status == 200, f"{asset.group(0)} returned {status}")

        for _ in range(2):
            status, about = get("/about")
            check(status == 200, f"/about returned {status}")
            check("<h1" in about, "/about has no server-rendered heading")
        print("Container served SSR pages and assets")
    except Exception:
        docker("logs", name, check=False)
        raise
    finally:
        docker("rm", "-f", name, stdout=subprocess.DEVNULL)
finally:
    docker("volume", "rm", volume, stdout=subprocess.DEVNULL)
