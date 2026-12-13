"""Upload only to the reviewed owner-created draft; never create/publish/replace."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
REPO='richardsonju2011-wq/JR-OS-LiTE'
TAG='build-020-developer-preview-1'
RELEASE=480712057
FROZEN='176372a6771300a7cc103e2461b891fa7dc0bd20'
ISO_SHA='9898bab74ee99b58c5f3057f989cf329c89e487dc184bf694385079fb5701996'

def digest(path):
    if path.is_symlink() or not path.is_file():raise ValueError('Regular release file required')
    if path.stat().st_size>=2*1024**3:raise ValueError('Release asset exceeds size budget')
    h=hashlib.sha256()
    with path.open('rb') as stream:
        while block:=stream.read(1024*1024):h.update(block)
    return h.hexdigest()

def validate_release(value):
    if value.get('id')!=RELEASE or value.get('tag_name')!=TAG or value.get('draft') is not True or value.get('prerelease') is not True:
        raise ValueError('Expected reviewed private experimental draft')
    names=[a['name'] for a in value['assets']]
    if len(set(names))!=len(names):raise ValueError('Ambiguous existing assets')

def api(path):
    return json.loads(subprocess.check_output(['gh','api','repos/'+REPO+path],text=True))

def upload(files):
    release=api('/releases/'+str(RELEASE));validate_release(release)
    if api('/git/ref/tags/'+TAG)['object']['sha']!=FROZEN:raise ValueError('Frozen tag changed')
    for path in files:
        checksum=digest(path)
        if path.name=='JR-OS-LiTE-x86_64-Developer-Preview.iso' and checksum!=ISO_SHA:raise ValueError('ISO changed')
        known=[a for a in release['assets'] if a['name']==path.name]
        if known:
            if known[0].get('digest')!='sha256:'+checksum or known[0]['size']!=path.stat().st_size or known[0]['state']!='uploaded':
                raise ValueError('Existing asset differs; refusing overwrite: '+path.name)
            print('Verified existing asset',path.name,file=sys.stderr,flush=True)
        else:
            subprocess.run(['gh','release','upload',TAG,str(path),'--repo',REPO],check=True,stdout=sys.stderr)
        release=api('/releases/'+str(RELEASE));validate_release(release)
        item=next(a for a in release['assets'] if a['name']==path.name)
        if item.get('digest')!='sha256:'+checksum or item['size']!=path.stat().st_size or item['state']!='uploaded':raise ValueError('Remote upload identity unverified')
    return release

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('files',type=Path,nargs='+');a=p.parse_args()
    if os.environ.get('GH_REPO')!=REPO:raise ValueError('Unexpected repository')
    value=upload(a.files)
    print(json.dumps({'release_id':value['id'],'draft':value['draft'],'prerelease':value['prerelease'],
                     'assets':[{k:v.get(k) for k in ('name','size','digest','state')} for v in value['assets']]}))
