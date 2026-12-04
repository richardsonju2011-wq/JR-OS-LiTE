"""Read real visible AT-SPI widget labels/bounds; never read entry contents."""
import json
import gi
gi.require_version('Atspi','2.0')
from gi.repository import Atspi, Gio, GLib

bus=Gio.bus_get_sync(Gio.BusType.SESSION,None)
bus.call_sync('org.a11y.Bus','/org/a11y/bus','org.a11y.Bus','GetAddress',None,
              GLib.VariantType.new('(s)'),Gio.DBusCallFlags.NONE,10000,None)
Atspi.init()
Atspi.set_timeout(1000,5000)
queue=[Atspi.get_desktop(0)];widgets=[]
for unused in range(3000):
    if not queue:break
    item=queue.pop(0)
    try:
        states=item.get_state_set()
        if states.contains(Atspi.StateType.SHOWING):
            component=item.get_component_iface()
            if component is not None:
                bounds=component.get_extents(Atspi.CoordType.SCREEN)
                if bounds.width>0 and bounds.height>0:
                    widgets.append({'name':item.get_name()[:160],'role':item.get_role_name(),
                        # GTK 4.18 exports SENSITIVE for actionable widgets and
                        # does not export the older ENABLED bit at all. GTK 3
                        # and Clutter can still provide ENABLED. Disabled GTK 4
                        # widgets lack SENSITIVE; this never activates them.
                        'enabled':(states.contains(Atspi.StateType.ENABLED) or
                                   states.contains(Atspi.StateType.SENSITIVE)),
                        'native_enabled':states.contains(Atspi.StateType.ENABLED),
                        'sensitive':states.contains(Atspi.StateType.SENSITIVE),
                        'editable':states.contains(Atspi.StateType.EDITABLE),
                        'password':item.get_role()==Atspi.Role.PASSWORD_TEXT,
                        'x':bounds.x+bounds.width//2,'y':bounds.y+bounds.height//2})
        for index in range(item.get_child_count()):
            child=item.get_child_at_index(index)
            if child is not None:queue.append(child)
    except Exception:continue
print(json.dumps(widgets))
