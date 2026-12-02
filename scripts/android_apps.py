"""Launch an Android activity through an already-connected loopback ADB transport."""

import re
import shlex
import socket
import struct
import time


_COMPONENT = re.compile(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*/"
                        r"\.?[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*", re.ASCII)
_SERIAL = re.compile(r"127\.0\.0\.1:([0-9]{1,5})")
_SERVER = ("127.0.0.1", 5037)
_TIMEOUT = 12
_MAX_OUTPUT = 32 * 1024


def check_component(component):
    if not isinstance(component, str) or len(component) > 255 or not _COMPONENT.fullmatch(component):
        raise ValueError("Android app needs a package/activity component")


def check_serial(serial):
    match = _SERIAL.fullmatch(serial) if isinstance(serial, str) else None
    if not match or not 1 <= int(match[1]) <= 65535:
        raise ValueError("Android app transport must be an explicit 127.0.0.1:PORT serial")


def _set_deadline(connection, deadline):
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise TimeoutError("Android app launch timed out")
    connection.settimeout(remaining)


def _receive(connection, length, deadline):
    result = bytearray()
    while len(result) < length:
        _set_deadline(connection, deadline)
        data = connection.recv(length - len(result))
        if not data:
            raise ValueError("ADB closed the connection before completing the request")
        result.extend(data)
    return bytes(result)


def _request(connection, request, deadline):
    data = request.encode("ascii")
    _set_deadline(connection, deadline)
    connection.sendall(f"{len(data):04x}".encode("ascii") + data)
    status = _receive(connection, 4, deadline)
    if status == b"FAIL":
        length = int(_receive(connection, 4, deadline), 16)
        if length > _MAX_OUTPUT:
            raise ValueError("ADB error was too large")
        detail = _receive(connection, length, deadline).decode("utf-8", "replace")
        raise ValueError(f"ADB rejected the request: {detail[:200]}")
    if status != b"OKAY":
        raise ValueError("Unexpected reply from the local ADB server")


def launch_activity(serial, component, *, server_port=5037):
    check_serial(serial)
    check_component(component)
    if type(server_port) is not int or not 1024 <= server_port <= 65535:
        raise ValueError("ADB server port must be 1024-65535")
    deadline = time.monotonic() + _TIMEOUT
    try:
        connection = socket.create_connection((_SERVER[0], server_port), timeout=2)
    except OSError as error:
        raise ValueError(f"No ADB server available on 127.0.0.1:{server_port}") from error
    with connection:
        _request(connection, f"host:transport:{serial}", deadline)
        cmd = ("am start -W -a android.intent.action.MAIN "
               "-c android.intent.category.LAUNCHER -n " + shlex.quote(component))
        _request(connection, "shell,v2,raw:" + cmd, deadline)
        output = bytearray()
        while True:
            stream, length = struct.unpack("<BI", _receive(connection, 5, deadline))
            if stream == 3 and length == 1:
                code = _receive(connection, 1, deadline)[0]
                lines = output.decode("utf-8", "replace").splitlines()
                if code == 0 and "Status: ok" in (line.strip() for line in lines):
                    return
                detail = next((line for line in lines if line.startswith("Error")), "")
                raise ValueError(f"Android did not confirm activity start. {detail[:180]}".strip())
            if stream not in (1, 2) or length > _MAX_OUTPUT - len(output):
                raise ValueError("Invalid or oversized Android shell output")
            output.extend(_receive(connection, length, deadline))
