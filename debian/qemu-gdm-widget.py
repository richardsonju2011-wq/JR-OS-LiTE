"""Locate actual greeter widgets through accessibility; no authentication bypass."""
import json
import sys
import gi
gi.require_version('Atspi', '2.0')
from gi.repository import Atspi, Gio, GLib

# Fail descriptively if the real upstream accessibility service is absent,
# rather than letting libatspi abort the probe process repeatedly.
bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
bus.call_sync('org.a11y.Bus','/org/a11y/bus','org.a11y.Bus','GetAddress',
              None,GLib.VariantType.new('(s)'),Gio.DBusCallFlags.NONE,10000,None)
Atspi.init()
Atspi.set_timeout(1000,5000)
queue = [Atspi.get_desktop(0)]
observed = []
for unused in range(3000):
    if not queue:
        break
    item = queue.pop(0)
    try:
        showing = item.get_state_set().contains(Atspi.StateType.SHOWING)
        name = item.get_name()
        if name and len(observed)<40:
            observed.append({'name':name[:100],'role':item.get_role_name(),'showing':showing})
        matches = (item.get_role() == Atspi.Role.PASSWORD_TEXT if sys.argv[1] == 'password'
                   else name == 'jr-test')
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
