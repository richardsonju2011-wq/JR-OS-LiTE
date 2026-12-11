"""Disposable accessibility fixture opt-in/readback; no host D-Bus calls."""
import runpy,sys,types,unittest
from pathlib import Path
from unittest.mock import Mock,patch

class StoreBridgeTests(unittest.TestCase):
    def bridge(self,before,after):
        bus=Mock()
        results=iter([before,after])
        def call(*args):
            if args[3]=='Get':
                result=Mock();result.unpack.return_value=(next(results),);return result
            return None
        bus.call_sync.side_effect=call
        gi=types.ModuleType('gi');gi.require_version=Mock()
        repository=types.ModuleType('gi.repository')
        repository.Gio=types.SimpleNamespace(bus_get_sync=lambda *args:bus,BusType=types.SimpleNamespace(SESSION=0),DBusCallFlags=types.SimpleNamespace(NONE=0))
        repository.GLib=types.SimpleNamespace(Variant=lambda *args:args,VariantType=types.SimpleNamespace(new=lambda value:value))
        repository.Atspi=Mock()
        with patch.dict(sys.modules,{'gi':gi,'gi.repository':repository}),patch.object(sys,'argv',['fixture','--enable-accessibility']):
            try:runpy.run_path(str(Path(__file__).resolve().parents[1]/'debian/qemu-accessible-widgets.py'))
            except SystemExit as exit:
                self.assertEqual(exit.code,0)
        repository.Atspi.init.assert_not_called()
        return [call.args[3] for call in bus.call_sync.call_args_list]

    def test_disabled_bridge_requires_native_set_and_true_readback(self):
        self.assertEqual(self.bridge(False,True),['Get','Set','Get'])
    def test_already_enabled_bridge_is_not_rewritten(self):
        self.assertEqual(self.bridge(True,True),['Get','Get'])
    def test_failed_readback_never_reports_success(self):
        with self.assertRaisesRegex(RuntimeError,'did not enable'):self.bridge(False,False)

if __name__=='__main__':unittest.main()

