"""Bound disposable UI probes, including all their timeout descendants."""
import os
import signal
import subprocess

def run(arguments,*,timeout=20,input_data=None,**kwargs):
    process=subprocess.Popen(arguments,start_new_session=True,stdout=subprocess.PIPE,
                             stderr=subprocess.PIPE,stdin=subprocess.PIPE if input_data is not None else None,
                             text=True,**kwargs)
    try:out,error=process.communicate(input=input_data,timeout=timeout)
    except subprocess.TimeoutExpired as failure:
        # runuser forks; killing only its parent leaked stalled AT-SPI clients.
        # This process group was created specifically for this one probe.
        try:os.killpg(process.pid,signal.SIGKILL)
        except ProcessLookupError:pass
        out,error=process.communicate()
        failure.output=out;failure.stderr=error
        failure.add_note('Probe stderr before timeout: '+error[-2000:])
        raise
    return subprocess.CompletedProcess(arguments,process.returncode,out,error)
