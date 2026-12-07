"""Headless regression tests for TV scheduling and thread ownership (no Tcl needed)."""
import ast
import pathlib
import types
import unittest
from unittest.mock import Mock, patch

SOURCE = pathlib.Path(__file__).resolve().parents[1] / 'src' / 'tv_gui.py'
TREE = ast.parse(SOURCE.read_text())
CLASS = next(n for n in TREE.body if isinstance(n, ast.ClassDef) and n.name == 'TvGui')


def method(name):
    node = next(n for n in CLASS.body if isinstance(n, ast.FunctionDef) and n.name == name)
    env = {'traceback': Mock()}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(SOURCE), 'exec'), env)
    return env[name]


def expression(target):
    worker = next(n for n in CLASS.body if isinstance(n, ast.FunctionDef) and n.name == 'emulate_one')
    node = next(n.value for n in ast.walk(worker) if isinstance(n, ast.Assign)
                and any(isinstance(t, ast.Name) and t.id == target for t in n.targets))
    return compile(ast.Expression(node), str(SOURCE), 'eval')


class TvGuiRegressionTests(unittest.TestCase):
    def test_worker_never_reads_tk_variables(self):
        for name in ('emulate_loop', 'emulate_one'):
            worker = next(n for n in CLASS.body if isinstance(n, ast.FunctionDef) and n.name == name)
            accesses = [n.attr for n in ast.walk(worker) if isinstance(n, ast.Attribute)
                        and n.attr.endswith('_var')]
            self.assertEqual(accesses, [])

    def test_options_publish_plain_values_copy_on_write(self):
        gui = types.SimpleNamespace(_options={'ir': 'Auto'}, ir_var=Mock())
        gui.ir_var.get.return_value = 'nec'
        old = gui._options
        method('_publish_option')(gui, 'ir')
        self.assertEqual(gui._options, {'ir': 'nec'})
        self.assertEqual(old, {'ir': 'Auto'})

    def test_cpu_frame_poll_does_not_depend_on_instruction_estimate(self):
        gate = expression('cpu_osd_ready')
        for count in (0, 398248, 2000000):
            sim = types.SimpleNamespace(ge_ops=0, instruction_count=count)
            self.assertTrue(eval(gate, dict(sim=sim, now=8, shown_at=7, CPU_OSD_REFRESH_S=0.5)))
        self.assertFalse(eval(gate, dict(sim=sim, now=7.1, shown_at=7, CPU_OSD_REFRESH_S=0.5)))

    def test_newest_boot_message_marks_application_running_without_ge(self):
        app = expression('app')
        env = dict(app=False, sim=types.SimpleNamespace(ge_ops=0),
                   uart=list('[boot] init complete, no channels - awaiting MENU / scan'))
        self.assertTrue(eval(app, env))
        env['uart'] = list('bootloader starting')
        self.assertFalse(eval(app, env))

    def test_refresh_recovers_and_keeps_scheduling_after_display_failure(self):
        gui = types.SimpleNamespace(_refresh_once=Mock(side_effect=[ValueError('bad frame'), None]),
                                    status_var=Mock(), root=Mock(), stop=False, refresh=Mock())
        refresh = method('refresh')
        refresh(gui)
        self.assertIn('DISPLAY FAILED', gui.status_var.set.call_args.args[0])
        gui.root.after.assert_called_with(100, gui.refresh)
        refresh(gui)
        self.assertEqual(gui.root.after.call_count, 2)
        self.assertEqual(gui._display_error, '')
        gui.stop = True
        refresh(gui)
        self.assertEqual(gui.root.after.call_count, 2)

    def test_unexpected_worker_error_is_visible_and_stopper_is_closed(self):
        gui = types.SimpleNamespace(stop=False, _reload_requested=False, status='',
                                    emulate_one=Mock(side_effect=ValueError('worker died')),
                                    _current_sim=types.SimpleNamespace(_stopper=Mock()))
        stopper = gui._current_sim._stopper
        def stop(_):
            gui.stop = True
        loop = method('emulate_loop')
        loop.__globals__['time'] = types.SimpleNamespace(sleep=stop)
        loop(gui)
        self.assertIn('EMULATION FAILED', gui.status)
        stopper.close.assert_called_once()


if __name__ == '__main__':
    unittest.main()
