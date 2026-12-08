import os
import runpy
import unittest
from unittest import mock

try:
    import setuptools
except ImportError:
    setuptools = None

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))


class TestPackaging(unittest.TestCase):

    @unittest.skipIf(setuptools is None, 'setuptools not installed')
    def test_setup_lists_subpackages(self):
        # Every folder of pydatview with an __init__.py should be in the wheel
        expected = set()
        for folder, _, files in os.walk(os.path.join(ROOT, 'pydatview')):
            if '__init__.py' in files:
                expected.add(os.path.relpath(folder, ROOT).replace(os.sep, '.'))
        cwd = os.getcwd()
        os.chdir(ROOT)
        try:
            with mock.patch('setuptools.setup') as setup:
                runpy.run_path('setup.py')
        finally:
            os.chdir(cwd)
        self.assertEqual(set(setup.call_args[1]['packages']), expected)


if __name__ == '__main__':
    unittest.main()
