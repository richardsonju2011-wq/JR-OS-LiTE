"""Validate real APT priorities and installed holds inside the disposable image."""
import subprocess
import sys
sys.path.insert(0,'/input/scripts')
from package_policy import verify_installed_policy

data=verify_installed_policy()
for name,version in data['protected_versions'].items():
    result=subprocess.check_output(['apt-cache','policy',name],text=True)
    assert f'{version} 1001' in result, result
    assert f'Candidate: {version}' in result, result
    print('JR_APT_PROTECTED',name,version,'installed/held/pinned/candidate verified')
assert subprocess.check_output(['apt-config','shell','value','APT::Periodic::Unattended-Upgrade'],text=True).strip()=="value='0'"
print('JR_MANUAL_UPDATE_POLICY_PASSED')
