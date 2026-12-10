"""Unqualified disposable experiment: rasterize trusted installed icons in a disposable root.

Never installed in production or run on physical storage. Requires Linux/chroot and
existing Debian Gtk/GdkPixbuf; no new repositories or dependencies are installed.
"""
import json
import os
from pathlib import Path
import subprocess
import sys

if sys.platform!='linux' or os.environ.get('JR_DISPOSABLE_ICON_TRIAL')!='1':
    raise RuntimeError('Explicit disposable Linux trial required')
root=Path(sys.argv[1]).resolve(strict=True)
if str(root)=='/' or not (root/'var/lib/dpkg/status').is_file() or not (root/'usr/bin/lxpolkit').is_file():
    raise ValueError('Requires an extracted disposable JR root, never host root')
# The child creates derived assets from already-installed Debian icons, with
# per-input/output hashes and upstream copyright. No agent or PAM code changes.
child=r"""
import hashlib,json,subprocess
from pathlib import Path
import gi
gi.require_version('Gtk','3.0')
gi.require_version('GdkPixbuf','2.0')
from gi.repository import Gtk,GdkPixbuf
names=('dialog-password','gtk-dialog-authentication','dialog-error','dialog-information','dialog-warning',
       'system-users','avatar-default','image-missing','dialog-question')
sizes=(16,24,32,48,64,96,128)
target=Path('/usr/share/icons/JR-Lite-Auth-Raster')
target.mkdir(exist_ok=False)
theme=Gtk.IconTheme.new();theme.set_custom_theme('Yaru')
records=[];missing=[];owners=set()
for name in names:
    for size in sizes:
        info=theme.lookup_icon(name,size,Gtk.IconLookupFlags.FORCE_SIZE)
        explicit_password=name in ('dialog-password','gtk-dialog-authentication')
        if explicit_password:
            source=Path('/usr/share/evolution-data-server/icons/hicolor/256x256/status/dialog-password.png')
            data=source.read_bytes()
            if hashlib.sha256(data).hexdigest()!='36ae40c0d104e184d5ab4c4536cb252d9586003324657ee97cdec3368d53d955':
                raise ValueError('Review installed password-icon input before deriving it')
        elif info is None:
            missing.append({'name':name,'size':size});continue
        else:
            filename=info.get_filename()
            if not filename or not filename.startswith('/usr/share/icons/'):
                missing.append({'name':name,'size':size,'reason':'retain stock resource fallback'});continue
            source=Path(filename).resolve(strict=True)
            if not source.is_relative_to('/usr/share/icons'):
                raise ValueError('Unexpected installed icon origin')
        matches=subprocess.check_output(['dpkg-query','-S',str(source)],text=True).splitlines()
        packages={line.split(': ',1)[0] for line in matches if ': ' in line}
        if not packages or not packages <= {'adwaita-icon-theme','adwaita-icon-theme-legacy','hicolor-icon-theme','yaru-theme-icon','evolution-data-server-common'}:
            raise ValueError('Review icon package license before deriving assets: '+repr(sorted(packages)))
        owners.update(packages)
        data=source.read_bytes()
        if len(data)>2*1024*1024:raise ValueError('Unexpected icon size')
        pixbuf=GdkPixbuf.Pixbuf.new_from_file_at_scale(str(source),size,size,True) if explicit_password else info.load_icon()
        if pixbuf.get_width()>256 or pixbuf.get_height()>256:raise ValueError('Oversized rendered icon')
        directory=target/(str(size)+'x'+str(size))/'status';directory.mkdir(parents=True,exist_ok=True)
        output=directory/(name+'.png');pixbuf.savev(str(output),'png',[],[])
        records.append({'name':name,'size':size,'source':str(source),
            'source_sha256':hashlib.sha256(data).hexdigest(),
            'rendered_sha256':hashlib.sha256(output.read_bytes()).hexdigest()})
required={'system-users','dialog-error','avatar-default','dialog-password','gtk-dialog-authentication'}
absent=required-{r['name'] for r in records if r['size']==48}
if absent:raise ValueError('Required rendered icons missing: '+','.join(sorted(absent)))
directories=[str(size)+'x'+str(size)+'/status' for size in sizes]
index='[Icon Theme]\nName=JR Lite native authorization raster trial\nComment=Derived installed Yaru and password icons; experimental, agent only\nInherits=Adwaita,hicolor\nDirectories='+','.join(directories)+'\n'
for size,directory in zip(sizes,directories):
    index+='\n['+directory+']\nSize='+str(size)+'\nType=Fixed\nContext=Status\n'
(target/'index.theme').write_text(index)
licenses=[]
for package in sorted(owners):
    copy=Path('/usr/share/doc',package,'copyright').read_bytes()
    (target/('COPYRIGHT.'+package)).write_bytes(copy)
    version=subprocess.check_output(['dpkg-query','-W','-f=${Version}',package],text=True)
    licenses.append({'package':package,'version':version,'copyright_sha256':hashlib.sha256(copy).hexdigest()})
(target/'derived-assets.json').write_text(json.dumps({'notice':'Derived from installed Debian Yaru and Evolution Data Server assets; originals unchanged, native unknown-icon fallback retained. Not a tested optimization.','icons':records,'missing_with_stock_fallback':missing,'upstream_licenses':licenses},indent=2)+'\n')
config=Path('/usr/share/jr-lite-agent-config/gtk-3.0');config.mkdir(parents=True,exist_ok=False)
(config/'settings.ini').write_text('[Settings]\ngtk-icon-theme-name=JR-Lite-Auth-Raster\n')
print('Raster assets prepared; no runtime or memory result',len(records),'fallbacks',len(missing))
"""
subprocess.run(['chroot',str(root),'/usr/bin/python3','-B','-c',child],check=True,timeout=180)
launcher=root/'usr/bin/jr-lite-session';text=launcher.read_text()
needle='    GDK_GL=disable lxpolkit &\n'
if text.count(needle)!=1:raise ValueError('Review original native launcher')
text=text.replace(needle,'    GDK_GL=disable XDG_CONFIG_DIRS="/usr/share/jr-lite-agent-config:${XDG_CONFIG_DIRS:-/etc/xdg}" lxpolkit &\n')
launcher.write_text(text)
