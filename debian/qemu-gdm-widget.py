"""Locate actual greeter widgets through accessibility; no authentication bypass."""
import json
import os
import sys
import gi
gi.require_version('Atspi', '2.0')
from gi.repository import Atspi, Gio, GLib

# Fail descriptively if the real upstream accessibility service is absent,
# rather than letting libatspi abort the probe process repeatedly.
bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
# A launched AT-SPI bus can still advertise IsEnabled=false, leaving Clutter's
# bridge disconnected even though GTK clients registered. Use the documented
# accessibility toggle only in this disposable UI-test process/session. No
# authentication, locking or production greeter profile is changed.
def a11y_enabled():
    return bus.call_sync('org.a11y.Bus','/org/a11y/bus','org.freedesktop.DBus.Properties',
        'Get',GLib.Variant('(ss)',('org.a11y.Status','IsEnabled')),
        GLib.VariantType.new('(v)'),Gio.DBusCallFlags.NONE,10000,None).unpack()[0]
before=a11y_enabled()
if not before:
    bus.call_sync('org.a11y.Bus','/org/a11y/bus','org.freedesktop.DBus.Properties',
        'Set',GLib.Variant('(ssv)',('org.a11y.Status','IsEnabled',GLib.Variant('b',True))),
        None,Gio.DBusCallFlags.NONE,10000,None)
after=a11y_enabled()
print('JR_TEST_A11Y_BUS_ENABLED',json.dumps({'before':before,'after':after}),file=sys.stderr)
if after is not True:raise RuntimeError('Native accessibility bus did not enable its bridge')
address=bus.call_sync('org.a11y.Bus','/org/a11y/bus','org.a11y.Bus','GetAddress',
              None,GLib.VariantType.new('(s)'),Gio.DBusCallFlags.NONE,10000,None)
print('JR_TEST_A11Y_ADDRESS_RETURNED',address.unpack()[0],file=sys.stderr,flush=True)
# Use this actual session's returned bus, rather than letting libatspi select
# an inherited address or an X11 root property from another session.
os.environ['AT_SPI_BUS_ADDRESS']=address.unpack()[0]
Atspi.init()
print('JR_TEST_ATSPI_INITIALIZED',file=sys.stderr,flush=True)
Atspi.set_timeout(1000,5000)
queue = [Atspi.get_desktop(0)]
observed = []
for unused in range(3000):
    if not queue:
        break
    item = queue.pop(0)
    try:
        name = item.get_name()
        if item.get_role()==Atspi.Role.APPLICATION:
            print('JR_TEST_ATSPI_APPLICATION',name,file=sys.stderr,flush=True)
        # GSD and portal applications can expose slow unrelated trees. The
        # genuine GDM controls belong to the observed gnome-shell application.
        if item.get_role()==Atspi.Role.APPLICATION and name!='gnome-shell':
            continue
        showing = item.get_state_set().contains(Atspi.StateType.SHOWING)
        if name and len(observed)<40:
            observed.append({'name':name[:100],'role':item.get_role_name(),'showing':showing})
        matches = (item.get_role() == Atspi.Role.PASSWORD_TEXT if sys.argv[1] == 'password'
                   else name == (sys.argv[2] if len(sys.argv)>2 else 'jr-test'))
        if showing and matches:
            bounds = item.get_component_iface().get_extents(Atspi.CoordType.SCREEN)
            if bounds.width > 0 and bounds.height > 0:
                print(json.dumps({'x': bounds.x+bounds.width//2, 'y': bounds.y+bounds.height//2}))
                sys.exit(0)
        for index in range(item.get_child_count()):
            child = item.get_child_at_index(index)
            if child is not None:
                queue.append(child)
    except Exception:
        continue
print(json.dumps({'observed_accessible_names':observed}))
sys.exit(1)
