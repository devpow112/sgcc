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
    self.assertFalse(self.path.with_name('sample_backup.bin').exists())

  def test_invalid_console_name(self):
    header = bytearray(0x200)
    header[0x100:0x110] = b'\xff' * 0x10
    self.path.write_bytes(header)

    result = self.run_cli()
    self.assertNotEqual(result.returncode, 0)
    self.assertIn('not a valid Genesis', result.stdout)
    self.assertNotIn('Traceback', result.stderr)
    self.assertEqual(list(self.path.parent.iterdir()), [self.path])

  def test_invalid_size(self):
    header = bytearray(0x200)
    header[0x100:0x110] = b'SEGA GENESIS    '

    for content in (header[:0x18e], header + b'\x01'):
      self.path.write_bytes(content)
      result = self.run_cli()
      self.assertNotEqual(result.returncode, 0)
      self.assertIn('File size is not valid', result.stdout)
      self.assertNotIn('Traceback', result.stderr)
      self.assertEqual(list(self.path.parent.iterdir()), [self.path])

  def test_existing_output(self):
    header = bytearray(0x200)
    header[0x100:0x110] = b'SEGA GENESIS    '
    self.path.write_bytes(header + b'\x12\x34')
    existing = self.path.with_name('sample_cc.bin')
    existing.write_bytes(b'existing')

    result = self.run_cli()
    self.assertNotEqual(result.returncode, 0)
    self.assertIn('already exists', result.stdout)
    self.assertEqual(existing.read_bytes(), b'existing')

    result = self.run_cli('--overwrite')
    self.assertEqual(result.returncode, 0, result.stderr)
    self.assertEqual(existing.read_bytes()[0x18e:0x190], b'\x12\x34')

  def test_in_place_with_overwrite(self):
    result = self.run_cli('--in-place', '--overwrite')
    self.assertEqual(result.returncode, 2)
    self.assertIn('not allowed with argument', result.stderr)

  def test_in_place_with_suffix(self):
    result = self.run_cli('--in-place', '-s', 'backup')
    self.assertEqual(result.returncode, 2)
    self.assertIn('not allowed with argument', result.stderr)

  def test_missing_input(self):
    result = self.run_cli()
    self.assertNotEqual(result.returncode, 0)
    self.assertIn('does not exist', result.stdout)
    self.assertEqual(list(self.path.parent.iterdir()), [])
