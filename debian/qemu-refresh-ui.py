"""Real PackageKit refresh/cancellation/retry in the disposable user's GUI."""
import sys
import time
import tkinter as tk
sys.path.insert(0,'/usr/share/jr-os-lite')
from repository_refresh import RepositoryRefresh, catalog_available

root=tk.Tk();dialog=RepositoryRefresh(root)
deadline=time.monotonic()+180;requested=False;acknowledged=False;failure=None
test_cancel='--no-cancel' not in sys.argv[1:]
def drive():
    global requested,acknowledged,failure
    if time.monotonic()>deadline:
        failure='Real repository refresh timed out'
        # Do not abandon an active package-manager job or force an unsafe stop.
        dialog.status.set(failure);return
    if test_cancel and not requested and dialog.running and dialog.allow_cancel:
        requested=True;dialog.close()
        print('JR_CATALOG_ACTUAL_CANCEL_REQUESTED',flush=True)
    if not dialog.running and dialog.outcome in ('error','cancelled'):
        if requested and not acknowledged and dialog.outcome=='cancelled':
            acknowledged=True
            print('JR_CATALOG_BACKEND_CANCELLATION_ACKNOWLEDGED',flush=True)
            dialog.start()
            print('JR_CATALOG_REAL_RETRY_STARTED',flush=True)
        else:
            failure=dialog.status.get();root.destroy();return
    root.after(100,drive)
root.after(100,drive);root.mainloop()
assert failure is None,failure
assert dialog.success and catalog_available(),'Actual repository metadata did not become available'
if test_cancel:
    if acknowledged:print('JR_CATALOG_ACTUAL_CANCEL_RETRY_REFRESH_PASSED',flush=True)
    else:print('JR_CATALOG_CANCELLATION_SKIPPED_BACKEND_FINISHED_BEFORE_CANCELLABLE_STAGE',flush=True)
print('JR_CATALOG_ACTUAL_REFRESH_PASSED_NO_PACKAGE_INSTALLATION',flush=True)
