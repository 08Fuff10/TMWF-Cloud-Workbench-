"""Opt-in local Workbench NET API probe. No launch, writes, or arbitrary endpoints."""
import argparse
import json
import socket
import struct
import time

HOST = "127.0.0.1"
PORT = 5775
MAX_FRAME = 8 * 1024 * 1024
CONFIGS = ("PC", "WORKBENCH")


def frame(value):
    raw = value.encode("utf-8")
    if len(raw) > MAX_FRAME:
        raise ValueError("Frame too large")
    return struct.pack("<i", len(raw)) + raw


def request(action, config=None):
    if action == "status" and config is None:
        payload = {"APIFunc": "IsWorkbenchRunning"}
    elif action == "validate" and config in CONFIGS:
        payload = {"APIFunc": "ValidateScripts", "Configuration": config}
    else:
        raise ValueError("Unsupported operation or configuration")
    return payload


def encode(payload):
    return struct.pack("<i", 1) + frame("TMWF") + frame("JsonRPC") + frame(
        json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    )


def read_exact(sock, size, deadline):
    parts = bytearray()
    while len(parts) < size:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Response deadline exceeded")
        sock.settimeout(remaining)
        part = sock.recv(min(size - len(parts), 65536))
        if not part:
            raise ValueError("Truncated response")
        parts.extend(part)
    return bytes(parts)


def read_frame(sock, deadline):
    size = struct.unpack("<i", read_exact(sock, 4, deadline))[0]
    if not 0 <= size <= MAX_FRAME:
        raise ValueError("Invalid response length")
    return read_exact(sock, size, deadline).decode("utf-8")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def reject_constant(value):
    raise ValueError("Nonstandard JSON constant")


def query(action, config=None, timeout=30):
    payload = request(action, config)
    if not 0 < timeout <= 120:
        raise ValueError("Timeout must be between 0 and 120 seconds")
    deadline = time.monotonic() + timeout
    with socket.create_connection((HOST, PORT), timeout=timeout) as sock:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Connection deadline exceeded")
        sock.settimeout(remaining)
        sock.sendall(encode(payload))
        status = read_frame(sock, deadline)
        if status != "Ok":
            raise ValueError("Workbench rejected request")
        raw = read_frame(sock, deadline)
    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=reject_constant)


def assess(action, reply):
    if not isinstance(reply, dict):
        return {"status": "unconfirmed"}
    if action == "status":
        running, compiled = reply.get("IsRunning"), reply.get("ScriptsCompiled")
        if type(running) is not bool or type(compiled) is not bool:
            return {"status": "unconfirmed"}
        return {"status": "running" if running else "not_running", "scripts_compiled": compiled}
    if action != "validate":
        raise ValueError("Unsupported action")
    success, errors, warnings = (reply.get(k) for k in ("Success", "Errors", "Warnings"))
    if (type(success) is not bool or not isinstance(errors, list)
            or not isinstance(warnings, list)
            or any(not isinstance(item, dict) for item in errors + warnings)):
        return {"status": "unconfirmed"}
    return {
        "status": "native_validation_reported_success" if success and not errors else "validation_failed",
        "error_count": len(errors),
        "warning_count": len(warnings),
        "project_identity_verified": False,
        "release_ready": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("status", "validate"))
    parser.add_argument("--config", choices=CONFIGS)
    parser.add_argument("--timeout", type=int, default=30)
    parser.add_argument("--execute", action="store_true", help="Explicitly contact local Workbench")
    args = parser.parse_args()
    config = (args.config or "WORKBENCH") if args.action == "validate" else args.config
    try:
        payload = request(args.action, config)
        if not 0 < args.timeout <= 120:
            raise ValueError("Invalid timeout")
        if not args.execute:
            result = {"status": "dry_run", "host": HOST, "port": PORT, "request": payload}
            code = 0
        else:
            result = assess(args.action, query(args.action, config, args.timeout))
            result.update({"operation": args.action, "configuration": config})
            code = 0 if result["status"] in ("running", "native_validation_reported_success") else 1
    except (OSError, ValueError, RecursionError) as exc:
        # Do not echo raw engine data, paths, or exception messages.
        result = {"status": "unconfirmed", "error_type": type(exc).__name__}
        code = 1
    print(json.dumps(result, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
