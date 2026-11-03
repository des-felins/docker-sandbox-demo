#!/usr/bin/env python3
"""Container smoke test for code-with-bellsoft/spring-4-upgrade-demo.

Requires Python 3.9+ and a locally accessible Docker Engine.
Uses only the Python standard library (no requests, pytest, or curl).

Usage:
    docker build -t migration-demo .
    python3 smoke-test.py [--image migration-demo] [--timeout 90]

The test launches a disposable container with an automatically assigned localhost
port, exercises POST /fragments and GET /fragments/{id}, and always cleans up.
"""

import argparse
import json
import re
import subprocess
import sys
import time
import uuid
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

EXPECTED = {
    "label": "Orbital Weather Feed",
    "sourceNode": "Aster Relay",
    "accessFee": "31.50 cr",
    "capturedAt": "2084-04-02",
}


def docker(*args, check=True):
    result = subprocess.run(
        ["docker", *args], text=True, capture_output=True, check=False
    )
    if check and result.returncode:
        raise RuntimeError(
            f"docker {' '.join(args[:3])} failed: "
            f"{result.stderr.strip() or result.stdout.strip()}"
        )
    return result.stdout.strip()


def http(method, url, data=None):
    body = json.dumps(data).encode("utf-8") if data is not None else None
    req = Request(
        url,
        data=body,
        method=method,
        headers={"Content-Type": "application/json"} if body is not None else {},
    )
    try:
        with urlopen(req, timeout=5) as response:
            raw = response.read()
            return response.status, response.headers, json.loads(raw) if raw else None
    except HTTPError as exc:
        raise AssertionError(f"{method} {url} returned HTTP {exc.code}") from exc


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def check_fragment(obj, expected_id=None):
    require(isinstance(obj, dict), "Expected a JSON object")
    for field, expected in EXPECTED.items():
        require(obj.get(field) == expected,
                f"Field {field}: expected {expected!r}, got {obj.get(field)!r}")
    if expected_id is not None:
        require(obj.get("id") == expected_id,
                f"Expected fragment id {expected_id}, got {obj.get('id')!r}")


def wait_until_ready(base_url, seconds):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        try:
            status, _, body = http("GET", base_url + "/fragments")
            if status == 200 and isinstance(body, list):
                return
        except (AssertionError, URLError, TimeoutError, ConnectionError, ValueError):
            pass
        time.sleep(1)
    raise TimeoutError(f"Application did not become ready within {seconds}s")


def run_test(base_url):
    print("[1/3] Waiting for GET /fragments ...", flush=True)
    wait_until_ready(base_url, args.timeout)

    print("[2/3] POST /fragments ...", flush=True)
    post_body = dict(EXPECTED, accessFee=31.5)  # numeric input, formatted output
    status, headers, created = http("POST", base_url + "/fragments", post_body)
    require(status == 201, f"Expected 201 Created, got {status}")
    check_fragment(created)
    require(headers.get("X-Archive-Source-Node") == EXPECTED["sourceNode"],
            "Missing or incorrect X-Archive-Source-Node on POST")
    location = headers.get("Location", "")
    require(re.fullmatch(r"/fragments/[0-9]+", location) is not None,
            f"Unexpected Location header: {location!r}")
    fragment_id = int(location.rsplit("/", 1)[1])
    require(headers.get("ETag") == f'"fragment-{fragment_id}"',
            "Missing or incorrect ETag on POST")
    check_fragment(created, fragment_id)

    print(f"[3/3] GET {location} ...", flush=True)
    status, headers, retrieved = http("GET", base_url + location)
    require(status == 200, f"Expected 200 OK, got {status}")
    check_fragment(retrieved, fragment_id)
    require(headers.get("X-Archive-Source-Node") == EXPECTED["sourceNode"],
            "Missing or incorrect X-Archive-Source-Node on GET")
    require(headers.get("ETag") == f'"fragment-{fragment_id}"',
            "Missing or incorrect ETag on GET")
    cache = headers.get("Cache-Control", "")
    require("max-age=300" in cache and "public" in cache,
            f"Unexpected Cache-Control header: {cache!r}")
    print("PASS: container starts, fragment CRUD works, and headers are preserved.")


def main():
    container = "migration-smoke-" + uuid.uuid4().hex[:10]
    started = False
    try:
        docker("run", "--detach", "--pull=never", "--name", container,
               "-p", "127.0.0.1::8080", args.image)
        started = True
        mapping = docker("port", container, "8080/tcp")
        match = re.search(r"127\.0\.0\.1:(\d+)", mapping)
        require(match is not None, f"Cannot determine localhost port: {mapping!r}")
        base_url = f"http://127.0.0.1:{match.group(1)}"
        print(f"Container: {container} ({base_url})", flush=True)
        run_test(base_url)
        return 0
    except (AssertionError, RuntimeError, TimeoutError, URLError, ValueError, OSError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr, flush=True)
        if started:
            print("\n--- Container logs (last 80 lines) ---", file=sys.stderr)
            print(docker("logs", "--tail", "80", container, check=False), file=sys.stderr)
        return 1
    finally:
        if started:
            docker("rm", "--force", container, check=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", default="migration-demo", help="Local Docker image to test")
    parser.add_argument("--timeout", type=int, default=90, help="Startup timeout in seconds")
    args = parser.parse_args()
    sys.exit(main())
