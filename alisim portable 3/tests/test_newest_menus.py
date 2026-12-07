"""Remote-driven, headless menu smoke test for newest.abs (not hardware validation)."""
import hashlib
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'alisim portable 3', 'src'))
from simulator import AliMipsSimulator, flash_size_for

IMAGE = os.path.join(ROOT, 'newest.abs')
# Hashes of the rendered title strip; verified against the captured menu pages.
TITLES = {
    'main': '5f72f99f0bb41df0', 'installation': '3e2b60c694ad5227',
    'search': 'd4cd1b9543c945fa', 'tp': 'a7585f8d16a3812d',
    'diseqc': '8e213525d0f7dac1', 'channels': 'cca541c1f3a43e05',
    'edit': '62e4739ebed4a724', 'favorites': 'ac1c204c3e6c527b',
    'sort': 'c50413d51ede421e', 'network': 'b454952eb7fb8a61',
    'ip': '5045be5507124cb3', 'ping': '6505aee262e11bad',
    'wifi': '08ab423d500ee595', 'web': '34eb482027c78288',
    'usb': 'f56775401c726370', 'backup': '35fd7fdeb90743c0',
    'upgrade': 'b5f185df18d3db5f',
}

class NewestMenuTests(unittest.TestCase):
    def test_menu_pages(self):
        uart = []
        sim = AliMipsSimulator(rom_size=flash_size_for(IMAGE), log_handler=lambda _: None)
        sim.setSPIDump(False); sim.setI2CDump(False); sim.setUartHandler(uart.append)
        sim.lzma_insns_per_byte = 0
        sim.loadFile(IMAGE)
        self.assertEqual(sim.ir_coding, 'nec')
        for _ in range(35):
            sim.run(max_instructions=sim.instruction_count + 1_000_000)
            if '[boot] init complete' in ''.join(uart): break
        self.assertIn('[boot] init complete', ''.join(uart))
        def key(name):
            pos = len(uart)
            sim.press_key(name)
            sim.run(max_instructions=sim.instruction_count + 1_000_000)
            self.assertIn('-> ' + name + '\n', ''.join(uart[pos:]), name)
        def title(name):
            frame = sim.capture_screen()
            digest = hashlib.sha256(frame[70:105, 60:330].tobytes()).hexdigest()[:16]
            self.assertEqual(digest, TITLES[name], name)
        def options(names):
            for i, name in enumerate(names):
                if i: key('DOWN')
                key('OK'); title(name); key('EXIT')
        key('MENU'); title('main')
        key('OK'); title('installation'); options(['search', 'tp', 'diseqc']); key('EXIT')
        key('DOWN'); key('OK'); title('channels'); options(['edit', 'favorites', 'sort']); key('EXIT')
        key('DOWN'); key('OK'); title('network'); options(['ip', 'ping', 'wifi', 'web']); key('EXIT')
        key('DOWN'); key('OK'); title('usb'); options(['backup', 'upgrade']); key('EXIT'); title('main')
        with self.assertRaises(KeyError): sim.press_key('TVRADIO')
        self.assertIn('[wifi] scan failed', ''.join(uart))

if __name__ == '__main__': unittest.main()
