"""Bound idle PackageKit residency in the isolated image, never active jobs."""
import os
from pathlib import Path
import re

if os.name!='posix' or os.geteuid()!=0:
    raise PermissionError('Run only as root in the disposable Debian image builder')
path=Path('/etc/PackageKit/PackageKit.conf')
text=path.read_text()
text,count=re.subn(r'(?m)^\s*#?\s*ShutdownTimeout\s*=\s*\d+\s*$',
                   'ShutdownTimeout=15',text)
if count!=1:raise RuntimeError('Unexpected PackageKit configuration; idle policy was not changed')
path.write_text(text)
print('JR_PACKAGEKIT_CONFIGURED_IDLE_SECONDS 15; upstream active-transaction guard retained')
