#!/usr/bin/env python3
"""Opt-in development backend for an explicitly provisioned AOSP SDK AVD.

Not the qualified MT8189 runtime. Owns its emulator and a private ADB server;
status never starts a daemon, and stop never kills an unrelated ADB server.
"""
import argparse
import json
import os
from pathlib import Path
import re
import signal
import socket
import stat
import subprocess
import sys
import time

from android_runtime import private_directory, runtime_lock, HOST_RESERVE_MIB


def paths(sdk):
    sdk = sdk.resolve(strict=True)
    emulator, adb = sdk/'emulator/emulator', sdk/'platform-tools/adb'
    if not all(p.is_file() and os.access(p, os.X_OK) for p in (emulator, adb)):
        raise ValueError('Provision the official Android SDK emulator and platform-tools first')
    return emulator, adb


def command(emulator, avd, memory, cpus, headless, accel, compact_display=False):
    if not isinstance(avd, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}', avd):
        raise ValueError('Use a simple local AVD name')
    if type(memory) is not int or type(cpus) is not int or memory != 2560 or not 1 <= cpus <= 2:
        raise ValueError('This development image requires 2560 MiB and one or two CPUs')
    if accel not in ('auto', 'off'):
        raise ValueError('Only auto or software acceleration is supported')
    args = [str(emulator), '-avd', avd, '-memory', str(memory), '-cores', str(cpus),
            '-ports', '5554,5555', '-no-snapshot', '-no-audio', '-no-boot-anim', '-no-metrics',
            '-gpu', 'swiftshader', '-accel', accel]
    if headless:
        args.append('-no-window')
    if type(compact_display) is not bool:
        raise ValueError('compact_display must be a boolean')
    if compact_display:
        args.extend(['-skin', '480x800', '-dpi-device', '160', '-feature', '-Vulkan'])
    return args


def control(directory, action):
    # No directory creation, ADB invocation, process spawning or startup on query.
    if not private_directory(directory):
        return {'state': 'stopped', 'guest_ready': False}
    path = directory/'emulator.sock'
    try:
        info = path.lstat()
    except FileNotFoundError:
        with runtime_lock(directory) as (_, busy):
            return {'state': 'starting' if busy else 'stopped', 'guest_ready': False}
    if not stat.S_ISSOCK(info.st_mode) or info.st_uid != os.getuid():
        raise ValueError('Invalid private emulator control socket')
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(3)
        client.connect(str(path)); client.sendall(action.encode('ascii'))
        data = client.recv(4096)
    return json.loads(data)


def terminate_group(process):
    # Every managed child starts its own session. Reap children as well as leader.
    if process is None:
        return
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.wait(timeout=5)


def serve(directory, sdk, avd, memory=2560, cpus=2, headless=False, accel='auto', compact_display=False):
    emulator, adb = paths(sdk)
    args = command(emulator, avd, memory, cpus, headless, accel, compact_display)
    mem = dict((line.split(':')[0], int(line.split()[1])) for line in
               Path('/proc/meminfo').read_text().splitlines() if ':' in line and len(line.split())>1)
    if mem.get('MemAvailable', 0) < (memory + HOST_RESERVE_MIB)*1024:
        raise ValueError('Insufficient available RAM for Android plus host reserve')
    # Fail instead of attaching to or terminating a server/emulator owned elsewhere.
    for port in (5038, 5554, 5555):
        with socket.socket() as check:
            check.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            check.bind(('127.0.0.1', port))
    env = dict(os.environ, ADB_SERVER_SOCKET='tcp:127.0.0.1:5038',
               ANDROID_ADB_SERVER_PORT='5038')
    client_args = [str(adb), '-P', '5038']
    def adb_call(*parameters):
        return subprocess.run([*client_args, *parameters], env=env, text=True,
                              capture_output=True, timeout=1, check=False)
    with runtime_lock(directory, create=True) as (_, busy):
        if busy:
            raise ValueError('An Android session already owns this runtime directory')
        endpoint = directory/'emulator.sock'
        if os.path.lexists(endpoint):
            raise ValueError('Stale control socket requires review; no unmanaged session takeover')
        stopping = False
        def request_stop(_signal, _frame):
            nonlocal stopping
            stopping = True
        handlers = {s: signal.signal(s, request_stop) for s in (signal.SIGINT, signal.SIGTERM)}
        monitor = server = None
        try:
            with socket.socket(socket.AF_UNIX) as listener, (directory/'emulator.log').open('wb') as log:
                listener.bind(str(endpoint)); os.chmod(endpoint, 0o600)
                listener.listen(4); listener.settimeout(0.2)
                server = subprocess.Popen([str(adb), '-L', 'tcp:5038', 'nodaemon', 'server'],
                                          env=env, stdin=subprocess.DEVNULL, stdout=log,
                                          stderr=log, start_new_session=True)
                time.sleep(0.5)
                if server.poll() is not None:
                    raise ValueError('Private ADB server could not start')
                monitor = subprocess.Popen(args, env=env, stdin=subprocess.DEVNULL,
                                           stdout=log, stderr=log, start_new_session=True)
                ready = False
                stage = 'Waiting for Android boot completion'
                started = time.monotonic()
                next_probe = 0
                while not stopping and monitor.poll() is None:
                    if server.poll() is not None:
                        raise ValueError('Private ADB server exited')
                    if time.monotonic() >= next_probe:
                        next_probe = time.monotonic()+3
                        try:
                            adb_call('connect', '127.0.0.1:5555')
                            result = adb_call('-s', '127.0.0.1:5555', 'shell', 'getprop', 'sys.boot_completed')
                            ready = result.returncode == 0 and result.stdout.strip() == '1'
                            if ready:
                                stage = 'Waiting for Android first-user provisioning'
                                for scope, key in (('global', 'device_provisioned'), ('secure', 'user_setup_complete')):
                                    value = adb_call('-s', '127.0.0.1:5555', 'shell', 'settings', 'get', scope, key)
                                    ready = ready and value.returncode == 0 and value.stdout.strip() == '1'
                                if ready: stage = 'Android ready'
                        except subprocess.TimeoutExpired:
                            ready = False
                    try:
                        connection, _ = listener.accept()
                    except socket.timeout:
                        continue
                    with connection:
                        connection.settimeout(1)
                        action = connection.recv(32).decode('ascii')
                        if action not in ('status', 'stop'):
                            continue
                        stopping = action == 'stop'
                        response = {'state': 'stop-requested' if stopping else 'running' if ready else 'starting',
                                    'guest_ready': ready, 'emulator_pid': monitor.pid,
                                    'elapsed_seconds': round(time.monotonic()-started, 2),
                                    'stage': stage,
                                    'adb_pid': server.pid, 'adb_server_port': 5038,
                                    'backend': 'sdk-emulator-development'}
                        connection.sendall(json.dumps(response).encode())
                if not stopping and monitor.returncode:
                    raise ValueError('Emulator exited; inspect private emulator.log')
        finally:
            if monitor is not None and monitor.poll() is None:
                try:
                    adb_call('-s', '127.0.0.1:5555', 'emu', 'kill')
                    monitor.wait(timeout=10)
                except (OSError, subprocess.SubprocessError):
                    pass
            terminate_group(monitor)
            terminate_group(server)
            if endpoint.is_socket(): endpoint.unlink()
            for s, previous in handlers.items(): signal.signal(s, previous)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--runtime-dir', type=Path)
    parser.add_argument('--sdk-root', type=Path)
    parser.add_argument('action', choices=('start','stop','status'))
    parser.add_argument('--avd')
    parser.add_argument('--memory-mib', type=int, default=2560)
    parser.add_argument('--cpus', type=int, default=2)
    parser.add_argument('--headless', action='store_true')
    parser.add_argument('--compact-display', action='store_true')
    parser.add_argument('--accel', choices=('auto','off'), default='auto')
    args = parser.parse_args()
    if sys.platform != 'linux': parser.exit(1, 'Android runtime requires Linux\n')
    directory = args.runtime_dir
    if directory is None:
        base = os.environ.get('XDG_RUNTIME_DIR')
        if not base: parser.exit(1, 'Set XDG_RUNTIME_DIR or --runtime-dir\n')
        directory = Path(base)/'jr-android-emulator'
    directory = Path(os.path.abspath(directory))
    if len(os.fsencode(directory/'emulator.sock')) >= 108:
        parser.exit(1, 'Choose a shorter private runtime directory\n')
    try:
        if args.action == 'start':
            if not args.sdk_root or not args.avd:
                raise ValueError('Start requires --sdk-root and --avd')
            serve(directory, args.sdk_root, args.avd, args.memory_mib, args.cpus, args.headless, args.accel, args.compact_display)
        else:
            print(json.dumps(control(directory, args.action)))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f'Android emulator: {error}\n')


if __name__ == '__main__': main()
