"""Fail construction if the native installer password checker cannot work.

Run inside the staged Debian chroot. This never changes authentication policy
or provisions an account. The probes are public test inputs, not credentials.
"""
import ctypes
import json
from pathlib import Path
import stat


def validate(directory, check):
    directory = Path(directory)
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError('Missing or linked native password dictionary directory')
    for suffix in ('hwm', 'pwd', 'pwi'):
        path = directory / ('cracklib_dict.' + suffix)
        info = path.lstat()
        if not stat.S_ISREG(info.st_mode) or not info.st_size or info.st_nlink != 1:
            raise ValueError('Unsafe or empty native password dictionary: ' + suffix)
    base = str(directory / 'cracklib_dict').encode()
    weak = check(b'password', base)
    if not weak or any(word in weak.lower() for word in (b'error', b'loading', b'cannot', b'open')):
        raise ValueError('Native password checker did not reject weak input with a working dictionary')
    if check(b'Jr-QA-7nV4!bR9#xL2@pZ6', base):
        raise ValueError('Native password checker rejected the public strong test input')
    return {'native_dictionary_ready': True, 'weak_password_rejected': True,
            'strong_test_input_accepted': True, 'authentication_policy_changed': False}


if __name__ == '__main__':
    library = ctypes.CDLL('libcrack.so.2')
    check = library.FascistCheck
    check.argtypes = (ctypes.c_char_p, ctypes.c_char_p)
    check.restype = ctypes.c_char_p
    print(json.dumps(validate('/var/cache/cracklib', check), sort_keys=True))
