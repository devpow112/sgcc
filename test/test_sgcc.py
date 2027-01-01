import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class TestSGCC(unittest.TestCase):
  def setUp(self):
    workdir = tempfile.TemporaryDirectory()
    self.addCleanup(workdir.cleanup)
    self.path = Path(workdir.name) / 'sample.bin'

  def run_cli(self, *options):
    return subprocess.run(
      [sys.executable, str(Path(__file__).parent.parent / 'sgcc.py'), *options, str(self.path)],
      capture_output=True, text=True
    )

  def test_corrects_copy_without_modifying_source(self):
    header = bytearray(0x200)
    header[0x100:0x110] = b'SEGA GENESIS    '
    original = bytes(header) + b'\xff\xff\x12\x35'
    self.path.write_bytes(original)

    result = self.run_cli()
    self.assertEqual(result.returncode, 0, result.stderr)
    self.assertEqual(self.path.read_bytes(), original)
    corrected = self.path.with_name('sample_cc.bin').read_bytes()
    self.assertEqual(corrected, original[:0x18e] + b'\x12\x34' + original[0x190:])

  def test_in_place_and_already_correct(self):
    header = bytearray(0x200)
    header[0x100:0x110] = b'SEGA MEGA DRIVE '
    self.path.write_bytes(header + b'\x04\x02')
    self.assertEqual(self.run_cli('--in-place').returncode, 0)
    header[0x18e:0x190] = b'\x04\x02'
    self.assertEqual(self.path.read_bytes(), header + b'\x04\x02')

    result = self.run_cli('-s', 'backup')
    self.assertEqual(result.returncode, 0, result.stderr)
    self.assertNotIn('Writing', result.stdout)
    self.assertEqual(self.path.with_name('sample_backup.bin').read_bytes(), self.path.read_bytes())

  def test_missing_input(self):
    result = self.run_cli()
    self.assertNotEqual(result.returncode, 0)
    self.assertIn('does not exist', result.stdout)
    self.assertEqual(list(self.path.parent.iterdir()), [])
