"""ARM-only failure diagnostics; retain the original browser details assertion."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import sys

source,destination,reports=map(Path,sys.argv[1:])
subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('prepare-browser-trial.py')),
                str(source),str(destination),str(reports)],check=True)
record=json.loads((reports/'fixture-provenance.json').read_text(encoding='utf-8'))
for name in ('qemu-app-center.py','app-center-browser-trial.py'):
    path=destination/name;original=path.read_bytes();text=original.decode('utf-8')
    if name=='app-center-browser-trial.py':
        needle="arguments = ['/usr/bin/gnome-software', '--details='+BROWSERS[browser][1]]"
        if text.count(needle)!=1:raise ValueError('Review the isolated browser command again')
        updated=text.replace(needle,"arguments = ['/usr/bin/gnome-software', '--verbose', '--details='+BROWSERS[browser][1]]")
        key='app_center.py'
    else:
        needle="    wait_for(lambda:any('firefox' in w['name'].lower() for w in widgets(find_name='Firefox ESR')),'actual selected Firefox package details',seconds=240)"
        if text.count(needle)!=1:raise ValueError('Review the original details assertion again')
        replacement="""    try:
        wait_for(lambda:any('firefox' in w['name'].lower() for w in widgets(find_name='Firefox ESR')),'actual selected Firefox package details',seconds=240)
    except RuntimeError:
        print('JR_BROWSER_ORIGINAL_DETAILS_FAILURE_CATALOG_DIAGNOSTICS_NOT_A_PASS',flush=True)
        # Query only after the original failure, so a pool load cannot warm the
        # initial request into a false pass. Never retry the details action here.
        for command in [('apt-cache','policy','firefox-esr'),
                        ('appstreamcli','get','firefox-esr.desktop'),
                        ('appstreamcli','get','org.gnome.Calculator.desktop'),
                        ('appstreamcli','search','Firefox')]:
            try:
                result=call(*command,check=False,timeout=90)
                print('JR_BROWSER_CATALOG_READBACK',command,'returncode='+str(result.returncode),
                      result.stdout[-16000:],result.stderr[-3000:],flush=True)
            except (OSError,subprocess.SubprocessError) as diagnostic_error:
                print('JR_BROWSER_CATALOG_READBACK_UNAVAILABLE',command,type(diagnostic_error).__name__,flush=True)
        raise
"""
        updated=text.replace(needle,replacement)
        needle="Path('/tmp/jr-app-center-test.log').read_text()[-16000:]"
        if updated.count(needle)!=1:raise ValueError('Review native log capture again')
        # The file is closed and belongs to this disposable fixture. Bound the
        # report read without changing any native operation or its deadlines.
        updated=updated.replace(needle,"native_log_tail(Path('/tmp/jr-app-center-test.log'))")
        needle="PACKAGE='firefox-esr'"
        if updated.count(needle)!=1:raise ValueError('Review the selected package again')
        function="""def native_log_tail(path):
    try:
        with path.open('rb') as stream:
            stream.seek(0,2);size=stream.tell();stream.seek(max(0,size-65536))
            return stream.read(65536).decode('utf-8',errors='replace')
    except OSError as error:return 'Native log unavailable: '+type(error).__name__

"""
        updated=updated.replace(needle,function+needle)
        key=name
    ast.parse(updated);path.write_text(updated,encoding='utf-8',newline='\n')
    record['fixtures'][key]['before_catalog_diagnostic_sha256']=hashlib.sha256(original).hexdigest()
    record['fixtures'][key]['trial_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    (reports/(name+'.catalog-diagnostic.patch')).write_text(''.join(difflib.unified_diff(text.splitlines(True),updated.splitlines(True),
        fromfile='original-identity-trial-'+name,tofile='catalog-diagnostic-'+name)),encoding='utf-8',newline='\n')
record['scope']+=' ARM-only native verbose logging and post-failure catalog queries. Original details deadline/fatal exception, authentication, transaction, cleanup and fsck requirements are retained. No successful browser request is synthesized or retried after failure.'
(reports/'fixture-provenance.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
