"""Exercise the actual private fixture generator against native cracklib.
No passwords are printed or written. This provisions no account/policy.
"""
import ast,ctypes,json,shlex,subprocess
from pathlib import Path
source=Path('/input/release/prepare-full-install020.py')
tree=ast.parse(source.read_text())
commands=[ast.literal_eval(n.args[1]) for n in ast.walk(tree)
          if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)
          and n.func.attr=='replace' and len(n.args)==2
          and isinstance(n.args[0],ast.Name) and n.args[0].id=='credential']
assert len(commands)==1
command=shlex.split(commands[0]);assert command[:2]==['python3','-c']
lib=ctypes.CDLL('libcrack.so.2');check=lib.FascistCheck
check.argtypes=(ctypes.c_char_p,ctypes.c_char_p);check.restype=ctypes.c_char_p
base=b'/var/cache/cracklib/cracklib_dict'
assert check(b'password',base),'Weak input was not rejected'
seen=set()
for unused in range(100):
 value=subprocess.check_output(command).strip()
 assert len(value)>=32 and value not in seen
 assert check(value,base) is None,'Actual generated credential rejected'
 seen.add(value)
print(json.dumps({'actual_generator_samples':100,'native_dictionary_accepted':True,'weak_input_rejected':True,'policy_changed':False}))
