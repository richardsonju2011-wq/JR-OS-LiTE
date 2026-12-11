"""Failure diagnostics retain the original error and never Quit on unknown state."""
import ast,subprocess,unittest
from pathlib import Path
from unittest.mock import Mock,patch

class CleanupTests(unittest.TestCase):
    def test_cleanup_timeout_keeps_primary_failure_and_publishes_native_log(self):
        source=Path(__file__).resolve().parents[1]/'debian/qemu-app-center.py'
        tree=ast.parse(source.read_text())
        fixture=next(node for node in tree.body if isinstance(node,ast.Try) and node.finalbody)
        cleanup=compile(ast.fix_missing_locations(ast.Module(body=fixture.finalbody,type_ignores=[])),str(source),'exec')
        for failure in [subprocess.TimeoutExpired(['read-only-probe'],30),RuntimeError('unavailable')]:
            call=Mock(side_effect=failure);log=Mock();path=Mock();path.return_value.read_text.return_value='original native Firefox log'
            launch=Mock();launch.wait.side_effect=subprocess.TimeoutExpired(['store'],20)
            class PrimaryFailure(Exception):pass
            env={'closed_cleanly':False,'call':call,'subprocess':subprocess,'launch':launch,'log':log,'Path':path}
            with self.subTest(failure=type(failure).__name__),patch('builtins.print') as output,patch.object(subprocess,'run'):
                with self.assertRaisesRegex(PrimaryFailure,'original launch failure'):
                    try:raise PrimaryFailure('original launch failure')
                    finally:exec(cleanup,env)
                log.close.assert_called_once()
                self.assertTrue(any(args.args[0]=='JR_APP_CENTER_NATIVE_LOG' for args in output.call_args_list))
                self.assertTrue(any(args.args[0]=='JR_TEST_STORE_NOT_QUIT_CLEANUP_UNAVAILABLE' for args in output.call_args_list))
                self.assertFalse(any('gnome-software' in args.args for args in call.call_args_list))

if __name__=='__main__':unittest.main()
