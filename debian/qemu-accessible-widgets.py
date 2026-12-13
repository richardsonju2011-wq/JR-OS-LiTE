"""Read real visible AT-SPI widget labels/bounds; never read entry contents."""
import json
import os
import gi
import sys
import subprocess
import time
from collections import deque
gi.require_version('Atspi','2.0')
from gi.repository import Atspi, Gio, GLib

bus=Gio.bus_get_sync(Gio.BusType.SESSION,None)
if sys.argv[1:] in (['--initial-setup'],['--enable-accessibility']):
    # Like the existing GDM probe, opt the disposable setup session into its
    # real accessibility bridge. A started bus and a written GTK preference
    # alone do not guarantee org.a11y.Status.IsEnabled. No PAM/account/lock
    # policy or distributable rootfs setting is changed by this fixture.
    def enabled():
        return bus.call_sync('org.a11y.Bus','/org/a11y/bus','org.freedesktop.DBus.Properties',
            'Get',GLib.Variant('(ss)',('org.a11y.Status','IsEnabled')),
            GLib.VariantType.new('(v)'),Gio.DBusCallFlags.NONE,10000,None).unpack()[0]
    before=enabled()
    if not before:
        bus.call_sync('org.a11y.Bus','/org/a11y/bus','org.freedesktop.DBus.Properties',
            'Set',GLib.Variant('(ssv)',('org.a11y.Status','IsEnabled',GLib.Variant('b',True))),
            None,Gio.DBusCallFlags.NONE,10000,None)
    after=enabled()
    print('JR_INITIAL_SETUP_A11Y_BRIDGE',json.dumps({'before':before,'after':after}),file=sys.stderr,flush=True)
    if after is not True:raise RuntimeError('Native setup accessibility bridge did not enable')
    if sys.argv[1:]==['--enable-accessibility']:sys.exit(0)
address=bus.call_sync('org.a11y.Bus','/org/a11y/bus','org.a11y.Bus','GetAddress',None,
              GLib.VariantType.new('(s)'),Gio.DBusCallFlags.NONE,10000,None)
os.environ['AT_SPI_BUS_ADDRESS']=address.unpack()[0]
Atspi.init()
Atspi.set_timeout(1000,5000)
desktop=Atspi.get_desktop(0)
find_name=None
if len(sys.argv)==2 and sys.argv[1].startswith('--store-find='):
    find_name=sys.argv[1].split('=',1)[1]
    if not find_name or len(find_name)>160:raise ValueError('Invalid store widget name')
diagnostic=sys.argv[1:]==['--store-diagnostic']
store_only=diagnostic or sys.argv[1:] in (['--store'],['--store-controls']) or find_name is not None
setup_only=sys.argv[1:]==['--initial-setup']
controls_only=sys.argv[1:] in (['--controls'],['--store-controls'])
keyring_only=sys.argv[1:]==['--keyring-dialog']
installer_only=sys.argv[1:]==['--installer']
passwords_only=sys.argv[1:]==['--passwords']
auth_only=sys.argv[1:]==['--auth-dialogs']
if len(sys.argv)>1 and not (controls_only or passwords_only or store_only or setup_only or auth_only or keyring_only or installer_only):
    if sys.argv[1] not in ('--activate','--focus'):raise ValueError('Unsupported native UI action')
    record=json.loads(sys.stdin.read(16385));trail=record['trail']
    if not isinstance(trail,list) or len(trail)>80 or not all(type(i) is int and 0<=i<10000 for i in trail):
        raise ValueError('Invalid accessible widget trail')
    item=desktop
    for index in trail:
        item=item.get_child_at_index(index)
        if item is None:raise RuntimeError('Native UI changed; query its widgets again')
    if item.get_name()!=record['name'] or item.get_role_name()!=record['role']:
        raise RuntimeError('Native UI identity changed; refusing stale widget action')
    states=item.get_state_set()
    if (not states.contains(Atspi.StateType.SHOWING) or
            not (states.contains(Atspi.StateType.ENABLED) or states.contains(Atspi.StateType.SENSITIVE))):
        raise RuntimeError('Native widget is not visible/actionable')
    if sys.argv[1]=='--activate':
        action=item.get_action_iface()
        if action is None or action.get_n_actions()<1 or not action.do_action(0):
            raise RuntimeError('Native widget action was rejected')
    else:
        component=item.get_component_iface()
        try:focused=component is not None and component.grab_focus()
        except GLib.Error:focused=False
        if not focused:
            # GTK 4 can omit GrabFocus. Traverse normally and verify focus.
            for unused in range(20):
                item.clear_cache()
                if item.get_state_set().contains(Atspi.StateType.FOCUSED):break
                subprocess.run(['xdotool','key','Tab'],check=True,timeout=3)
                time.sleep(.1)
            else:raise RuntimeError('Native keyboard traversal could not focus the target')
    print(json.dumps({'action':sys.argv[1],'name':record['name'],'role':record['role']}))
    sys.exit(0)
queue=deque([(desktop,[])]);widgets=[]
inspection={'applications':[],'unshown_pruned':0,'errors':{},'visited':0}
for unused in range(3000):
    if not queue:break
    item,trail=queue.popleft()
    try:
        inspection['visited']+=1
        if item.get_role()==Atspi.Role.APPLICATION:
            inspection['applications'].append({'name':item.get_name()[:160],'children':item.get_child_count()})
        if keyring_only and item.get_role()==Atspi.Role.APPLICATION and item.get_name()!='gcr-prompter':
            continue
        if installer_only and item.get_role()==Atspi.Role.APPLICATION and item.get_name().lower()!='calamares':
            continue
        if auth_only and item.get_role()==Atspi.Role.APPLICATION and item.get_name()!='lxpolkit':
            continue
        if passwords_only and item.get_role()==Atspi.Role.APPLICATION and item.get_name() not in ('lxpolkit','gnome-shell'):
            continue
        if store_only and item.get_role()==Atspi.Role.APPLICATION and item.get_name() not in ('gnome-software','org.gnome.Software','Software'):
            continue
        if setup_only and item.get_role()==Atspi.Role.APPLICATION and item.get_name() not in ('gnome-initial-setup','org.gnome.InitialSetup','Initial Setup'):
            continue
        states=item.get_state_set()
        role_name=item.get_role_name()
        if ((store_only or installer_only) and not diagnostic and item.get_role() not in (Atspi.Role.APPLICATION,Atspi.Role.DESKTOP_FRAME)
                and not states.contains(Atspi.StateType.SHOWING)):
            # GtkStack keeps hidden catalog/details pages in its tree. Reading
            # those descendants can exceed the ARM probe bound while the
            # current search page is already visible. Act only on the mapped
            # store/installer UI, retaining desktop/application roots. Qt also
            # retains hidden wizard pages while its installation worker runs.
            inspection['unshown_pruned']+=1
            continue
        keep=(not (controls_only or passwords_only) or role_name in ('button','push button','password text','text',
              'entry','check box','toggle button','radio button','combo box','list item'))
        if keep and states.contains(Atspi.StateType.SHOWING):
            component=item.get_component_iface()
            if component is not None:
                bounds=component.get_extents(Atspi.CoordType.SCREEN)
                if bounds.width>0 and bounds.height>0:
                    widgets.append({'name':item.get_name()[:160],'role':item.get_role_name(),'trail':trail,
                        # GTK 4.18 exports SENSITIVE for actionable widgets and
                        # does not export the older ENABLED bit at all. GTK 3
                        # and Clutter can still provide ENABLED. Disabled GTK 4
                        # widgets lack SENSITIVE; this never activates them.
                        'enabled':(states.contains(Atspi.StateType.ENABLED) or
                                   states.contains(Atspi.StateType.SENSITIVE)),
                        'native_enabled':states.contains(Atspi.StateType.ENABLED),
                        'sensitive':states.contains(Atspi.StateType.SENSITIVE),
                        'editable':states.contains(Atspi.StateType.EDITABLE),
                        'focusable':states.contains(Atspi.StateType.FOCUSABLE),
                        'password':item.get_role()==Atspi.Role.PASSWORD_TEXT,
                        'parent_name':item.get_parent().get_name()[:160] if states.contains(Atspi.StateType.EDITABLE) and item.get_role()!=Atspi.Role.PASSWORD_TEXT and item.get_parent() is not None else '',
                        'x':bounds.x+bounds.width//2,'y':bounds.y+bounds.height//2})
                    if passwords_only and widgets[-1]['password'] and widgets[-1]['enabled']:
                        # Callers use the first real visible password field;
                        # do not traverse unrelated GNOME shell nodes afterward.
                        widgets=[widgets[-1]]
                        break
                    if find_name is not None and widgets[-1]['name']==find_name:
                        widgets=[widgets[-1]]
                        break
        for index in range(item.get_child_count()):
            child=item.get_child_at_index(index)
            if child is not None:queue.append((child,trail+[index]))
    except Exception as error:
        kind=type(error).__name__
        inspection['errors'][kind]=inspection['errors'].get(kind,0)+1
        continue
if diagnostic:
    inspection['remaining_queue']=len(queue)
    inspection['visible_controls']=[w for w in widgets if w['role'] in ('button','push button','toggle button')]
    print(json.dumps(inspection))
else:
    if installer_only and not widgets:print('JR_EMPTY_INSTALLER_ACCESSIBILITY',json.dumps(inspection),file=sys.stderr,flush=True)
    if store_only and not widgets:print('JR_EMPTY_STORE_ACCESSIBILITY',json.dumps(inspection),file=sys.stderr,flush=True)
    print(json.dumps(widgets))
