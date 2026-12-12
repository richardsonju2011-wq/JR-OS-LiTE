"""Reject stale/wrong native startup events without running a desktop session."""
import ast
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'debian/qemu-session-switch.py'


class ReadinessTests(unittest.TestCase):
    def probe(self, **changes):
        record = {'_PID': '123', '_UID': '1000',
                  'MESSAGE_ID': 'f3ea493c22934e26811cd62abe8e203a',
                  '__MONOTONIC_TIMESTAMP': '100000000'}
        record.update(changes)
        run = Mock(side_effect=[
            SimpleNamespace(returncode=0, stdout='123\n'),
            SimpleNamespace(returncode=0, stdout=json.dumps(record))])
        # /proc fields after comm: state is index zero, starttime index 19.
        stat = '123 (gnome-shell) ' + ' '.join(['S'] + ['0'] * 18 + ['10000'])
        namespace = {'subprocess': SimpleNamespace(run=run), 'uid': 1000,
                     'Path': Mock(return_value=SimpleNamespace(read_text=lambda: stat)),
                     'os': SimpleNamespace(sysconf=lambda _: 100),
                     'json': json, '_reported_started': set(), 'print': Mock()}
        tree = ast.parse(SOURCE.read_text(encoding='utf-8'))
        function = next(n for n in tree.body if isinstance(n, ast.FunctionDef)
                        and n.name == 'gnome_startup_complete')
        exec(compile(ast.Module(body=[function], type_ignores=[]), str(SOURCE), 'exec'), namespace)
        matched = namespace['gnome_startup_complete']()
        command = run.call_args_list[-1].args[0]
        self.assertIn('-b', command)  # Journal must be scoped to this boot.
        self.assertIn('_PID=123', command)
        self.assertIn('_UID=1000', command)
        return matched

    def test_exact_current_process_event_is_ready(self):
        self.assertTrue(self.probe())

    def test_other_process_user_message_or_pre_start_event_is_not_ready(self):
        for changes in ({'_PID': '122'}, {'_UID': '120'},
                        {'MESSAGE_ID': 'different'},
                        {'__MONOTONIC_TIMESTAMP': '99999999'}):
            with self.subTest(changes=changes):
                self.assertFalse(self.probe(**changes))

    def test_probe_exits_before_session_mutations(self):
        tree = ast.parse(SOURCE.read_text(encoding='utf-8'))
        guard = next(i for i, n in enumerate(tree.body)
                     if isinstance(n, ast.If) and '--probe-gnome-ready' in ast.unparse(n.test))
        self.assertIsInstance(tree.body[guard].body[0], ast.Raise)
        initial = next(i for i, n in enumerate(tree.body)
                       if isinstance(n, ast.Assign)
                       and any(isinstance(t, ast.Name) and t.id == 'initial' for t in n.targets))
        self.assertLess(guard, initial)
        observer = (ROOT / 'debian/qemu-desktop-check').read_text(encoding='utf-8')
        self.assertIn('--probe-gnome-ready', observer)
        self.assertNotIn('sleep 90', observer)


if __name__ == '__main__':
    unittest.main()
