"""Keep both editions structurally identical, with translated Markdown only."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from helpers import ROOT

KO = ROOT / 'asterbraid'
EN = ROOT / 'asterbraid-en'


def files(root):
    return {p.relative_to(root).as_posix(): p for p in root.rglob('*')
            if p.is_file() and '__pycache__' not in p.parts
            and '/.claude-plugin/types/' not in p.as_posix()}


class TestAsterbraidEditions(unittest.TestCase):
    def test_same_paths_and_byte_identical_runtime(self):
        ko, en = files(KO), files(EN)
        self.assertEqual(set(ko), set(en))
        for rel in sorted(ko):
            with self.subTest(rel=rel):
                if rel.endswith('.md'):
                    text = en[rel].read_text(encoding='utf-8')
                    self.assertNotRegex(text, r'[가-힣]')
                    old = ko[rel].read_text(encoding='utf-8')
                    if old.startswith('---\n'):
                        def contract(doc):
                            return [line for line in doc.split('---', 2)[1].splitlines()
                                    if not line.startswith('description:')]
                        self.assertEqual(contract(old), contract(text))
                else:
                    self.assertEqual(ko[rel].read_bytes(), en[rel].read_bytes())

    def test_install_update_and_cross_edition_protection(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            def run(edition, *args):
                return subprocess.run([sys.executable, str(edition / 'asterbraid.py'),
                                       args[0], str(target), *args[1:]],
                                      capture_output=True, text=True, encoding='utf-8')
            def ok(edition, *args):
                r = run(edition, *args)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            ok(EN, 'install', '--yes')
            lock = target / '.claude/asterbraid.lock.json'
            self.assertEqual(json.loads(lock.read_text(encoding='utf-8'))['language'], 'en')
            prompt = target / '.claude/agents/manager.md'
            before = prompt.read_bytes()
            self.assertEqual(before, (EN / '.claude/agents/manager.md').read_bytes())
            ok(EN, 'check')
            ok(EN, 'update', '--yes')
            self.assertNotEqual(run(KO, 'update', '--replace', '--yes').returncode, 0)
            self.assertEqual(prompt.read_bytes(), before)
            ok(EN, 'rollback', '--yes')

    def test_legacy_korean_install_record(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d)
            def run(edition, mode):
                return subprocess.run([sys.executable, str(edition / 'asterbraid.py'), mode,
                                       str(target), '--yes'], capture_output=True)
            self.assertEqual(run(KO, 'install').returncode, 0)
            lock = target / '.claude/asterbraid.lock.json'
            data = json.loads(lock.read_text(encoding='utf-8'))
            del data['language']
            lock.write_text(json.dumps(data), encoding='utf-8')
            self.assertNotEqual(run(EN, 'update').returncode, 0)
            self.assertEqual(run(KO, 'update').returncode, 0)
            self.assertEqual(json.loads(lock.read_text(encoding='utf-8'))['language'], 'ko')
