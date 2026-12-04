"""Real registry daemon against a delayed private-bus session protocol fixture.

This is a protocol regression, not real GNOME or physical qualification.
Run inside disposable CI with dbus-run-session and Xvfb, never a user's bus.
"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from gi.repository import Gio, GLib

binary, expected = sys.argv[1:]
assert expected in ('timeout', 'response')
assert os.environ.get('DBUS_SESSION_BUS_ADDRESS')
bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
result = bus.call_sync('org.freedesktop.DBus', '/org/freedesktop/DBus',
                      'org.freedesktop.DBus', 'RequestName',
                      GLib.Variant('(su)', ('org.gnome.SessionManager', 4)),
                      GLib.VariantType.new('(u)'), Gio.DBusCallFlags.NONE, 2000, None)
assert result.unpack() == (1,)
path = '/org/gnome/SessionManager/Client1'
interface = 'org.gnome.SessionManager.ClientPrivate'
xml = '''<node><interface name="org.gnome.SessionManager">
<method name="IsSessionRunning"><arg type="b" direction="out"/></method>
<method name="RegisterClient"><arg type="s" direction="in"/><arg type="s" direction="in"/><arg type="o" direction="out"/></method>
</interface><interface name="org.gnome.SessionManager.ClientPrivate">
<method name="EndSessionResponse"><arg type="b" direction="in"/><arg type="s" direction="in"/></method>
<signal name="QueryEndSession"><arg type="u"/></signal>
</interface></node>'''
node = Gio.DBusNodeInfo.new_for_xml(xml)
loop = GLib.MainLoop()
state = {'register_calls': 0, 'response': False, 'query': False}

def method(connection, sender, object_path, name, member, parameters, invocation):
    if member == 'IsSessionRunning':
        invocation.return_value(GLib.Variant('(b)', (True,)))
    elif member == 'RegisterClient':
        assert parameters.unpack()[0] == 'at-spi-registryd.desktop'
        state['register_calls'] += 1
        def delayed_reply():
            invocation.return_value(GLib.Variant('(o)', (path,)))
            return False
        def query():
            state['query'] = True
            bus.emit_signal(sender, path, interface, 'QueryEndSession', GLib.Variant('(u)', (0,)))
            return False
        GLib.timeout_add(1500, delayed_reply)
        GLib.timeout_add(3500, query)
    elif member == 'EndSessionResponse':
        assert parameters.unpack() == (True, '')
        state['response'] = True
        invocation.return_value(GLib.Variant('()', ()))
        loop.quit()
    else:
        raise AssertionError('Unexpected method: ' + member)

ids = [bus.register_object('/org/gnome/SessionManager', node.interfaces[0], method, None, None),
       bus.register_object(path, node.interfaces[1], method, None, None)]
assert all(ids)
environment = dict(os.environ, AT_SPI_BUS_ADDRESS=os.environ['DBUS_SESSION_BUS_ADDRESS'])
started = time.monotonic()
with tempfile.TemporaryFile(mode='w+') as log:
    process = subprocess.Popen([binary, '--use-gnome-session'], env=environment,
                               stdout=log, stderr=subprocess.STDOUT)
    try:
        GLib.timeout_add_seconds(9, lambda: (loop.quit(), False)[1])
        loop.run()
        assert process.poll() is None, 'Real registry exited before protocol completion'
        assert state['register_calls'] == 1 and state['query'], state
        assert state['response'] == (expected == 'response'), state
        log.seek(0)
        output = log.read()
        if expected == 'timeout':
            assert 'Failed to register client' in output, output
        else:
            assert 'Failed to register client' not in output, output
        print('JR_REAL_ATSPI_REGISTRATION_' + expected.upper(),
              'elapsed_seconds=' + str(time.monotonic() - started), state, flush=True)
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
        for identifier in ids:
            bus.unregister_object(identifier)
