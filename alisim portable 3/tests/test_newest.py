"""Headless boot and remote checks for the user-supplied newest.abs."""
import hashlib
import json
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'alisim portable 3', 'src'))
from chips.base import maincode
from simulator import AliMipsSimulator, flash_size_for

IMAGE = os.path.join(ROOT, 'newest.abs')

class NewestTests(unittest.TestCase):
    def test_sidecar_hash_and_cache_isolation(self):
        with open(IMAGE, 'rb') as f:
            data = f.read()
        with open(IMAGE + '.json', encoding='utf8') as f:
            sc = json.load(f)
        self.assertEqual(sc['image']['sha256'], hashlib.sha256(data).hexdigest())
        # Both containers have identical sampled regions but different maincode.
        other = os.path.join(ROOT, 'alisim portable 3', 'dumps', 'dump202611220911.abs')
        with open(other, 'rb') as f:
            other_data = f.read()
        self.assertNotEqual(hashlib.sha256(maincode(data)).digest(), hashlib.sha256(maincode(other_data)).digest())

    def test_all_mapped_remote_codes(self):
        uart = []
        sim = AliMipsSimulator(rom_size=flash_size_for(IMAGE), log_handler=lambda _: None)
        sim.setSPIDump(False); sim.setI2CDump(False); sim.setUartHandler(uart.append)
        sim.lzma_insns_per_byte = 0
        sim.loadFile(IMAGE)
        for _ in range(35):
            sim.run(max_instructions=sim.instruction_count + 1_000_000)
            if '[boot] init complete' in ''.join(uart): break
        self.assertIn('[boot] init complete', ''.join(uart))
        # POWER last: firmware may enter standby. Aliases ENTER/BACK are tested
        # by the same mappings as OK/EXIT; TEXT is named TTX by the firmware.
        keys = [k for k in sim._ir_key_names if k not in ('ENTER', 'BACK', 'POWER')] + ['POWER']
        self.assertEqual(len(keys), 34)
        for key in keys:
            with self.subTest(key=key):
                pos = len(uart)
                address, command = sim.press_key(key)
                self.assertEqual(address, 0)
                sim.run(max_instructions=sim.instruction_count + 900_000)
                expected = 'TTX' if key == 'TEXT' else key
                self.assertIn(f'[key] scancode 0x{command:02X} -> {expected}\n', ''.join(uart[pos:]))
        self.assertEqual(sim._ir_key_names['ENTER'], sim._ir_key_names['OK'])
        self.assertEqual(sim._ir_key_names['BACK'], sim._ir_key_names['EXIT'])

    def test_boot_and_remote(self):
        uart = []
        sim = AliMipsSimulator(rom_size=flash_size_for(IMAGE), log_handler=lambda _: None)
        sim.setSPIDump(False)
        sim.setI2CDump(False)
        sim.setUartHandler(uart.append)
        sim.lzma_insns_per_byte = 0
        sim.loadFile(IMAGE)
        self.assertEqual(sim.ir_coding, 'nec')
        for _ in range(35):
            sim.run(max_instructions=sim.instruction_count + 1_000_000)
            if '[boot] init complete' in ''.join(uart):
                break
        self.assertIn('[boot] init complete', ''.join(uart))
        for key, command in [('MENU', 0x09), ('UP', 0x40), ('DOWN', 0x19), ('OK', 0x44), ('EXIT', 0x45)]:
            with self.subTest(key=key):
                self.assertEqual(sim.press_key(key), (0, command))
                sim.run(max_instructions=sim.instruction_count + 2_000_000)
                self.assertIn(f'[key] scancode 0x{command:02X} -> {key}', ''.join(uart))

if __name__ == '__main__':
    unittest.main()
