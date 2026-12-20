"""Keep both editions structurally identical, with translated Markdown only."""
import json
import shutil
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

    def test_manual_install_rejects_opposite_edition_without_lock(self):
        for source, opposite in ((KO, EN), (EN, KO)):
            with self.subTest(source=source.name), tempfile.TemporaryDirectory() as d:
                target = Path(d)
                shutil.copytree(source / '.claude', target / '.claude')
                shutil.copy2(source / 'CLAUDE.md', target / 'CLAUDE.md')
                before = {rel: p.read_bytes() for rel, p in files(target).items()}
                for args in ([], ['--replace']):
                    r = subprocess.run([sys.executable, str(opposite / 'asterbraid.py'),
                                        'install', str(target), '--yes', *args], capture_output=True)
                    self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                    self.assertEqual(before, {rel: p.read_bytes() for rel, p in files(target).items()})
                r = subprocess.run([sys.executable, str(source / 'asterbraid.py'),
                                    'install', str(target), '--yes'], capture_output=True)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_cannot_install_into_sibling_template_or_its_subfolder(self):
        with tempfile.TemporaryDirectory() as d:
            ko, en = Path(d) / KO.name, Path(d) / EN.name
            shutil.copytree(KO, ko)
            shutil.copytree(EN, en)
            for source, sibling in ((ko, en), (en, ko)):
                before = {rel: p.read_bytes() for rel, p in files(sibling).items()}
                for target in (sibling, sibling / '.claude'):
                    r = subprocess.run([sys.executable, str(source / 'asterbraid.py'),
                                        'install', str(target), '--replace', '--yes'], capture_output=True)
                    self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                    self.assertEqual(before, {rel: p.read_bytes() for rel, p in files(sibling).items()})


class TestPromptEditionSwitch(unittest.TestCase):
    LOCK = '.claude/asterbraid.lock.json'
    PROMPT = '.claude/asterbraid.md'
    MANAGER = '.claude/agents/manager.md'

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.target = Path(tmp.name) / 'project'
        self.target.mkdir()

    def run_tool(self, edition, mode, *args, target=None):
        return subprocess.run([sys.executable, str(edition / 'asterbraid.py'), mode,
                               str(target or self.target), *args], stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, encoding='utf-8')

    def ok(self, edition, mode, *args, target=None):
        r = self.run_tool(edition, mode, *args, target=target)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout

    def lock(self):
        return json.loads((self.target / self.LOCK).read_text(encoding='utf-8'))

    def write_lock(self, lock):
        (self.target / self.LOCK).write_text(json.dumps(lock), encoding='utf-8')

    def snapshot(self):
        return {rel: p.read_bytes() for rel, p in files(self.target).items()}

    def refused(self, edition, mode, *args, path=None, target=None):
        before = self.snapshot()
        r = self.run_tool(edition, mode, *args, target=target)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        if path:
            self.assertIn(path, r.stdout + r.stderr)
        self.assertEqual(before, self.snapshot())

    def test_switch_both_directions_and_same_edition_update(self):
        for source, dest, source_lang, dest_lang in ((KO, EN, 'ko', 'en'), (EN, KO, 'en', 'ko')):
            with self.subTest(source=source.name):
                self.ok(source, 'install', '--yes')
                self.ok(dest, 'update', '--switch-language', '--yes')
                self.assertEqual(self.lock()['language'], dest_lang)
                for rel in (self.PROMPT, self.MANAGER):
                    self.assertEqual((self.target / rel).read_bytes(), (dest / rel).read_bytes())
                self.ok(dest, 'check')
                before = self.snapshot()
                self.ok(dest, 'update', '--yes')
                self.assertEqual(before, self.snapshot())
                self.refused(source, 'update', '--yes', '--replace')
                self.ok(source, 'update', '--switch-language', '--yes')
                self.assertEqual(self.lock()['language'], source_lang)
                self.assertEqual((self.target / self.MANAGER).read_bytes(), (source / self.MANAGER).read_bytes())
                self.ok(source, 'check')
                shutil.rmtree(self.target)
                self.target.mkdir()

    def test_switch_requires_installed_opposite_edition(self):
        self.refused(EN, 'update', '--switch-language', '--yes')
        self.ok(KO, 'install', '--yes')
        for mode in ('install', 'check', 'rollback'):
            self.refused(EN, mode, '--switch-language', '--yes')
        self.refused(KO, 'update', '--switch-language', '--yes')
        self.refused(EN, 'update', '--switch-language', '--replace', '--yes')
        original = self.lock()
        for invalid in ('xx', 'en', None):
            self.write_lock(dict(original, language=invalid))
            self.refused(EN, 'update', '--switch-language', '--yes')
        for invalid in ('not json', '[]', '{"language":"ko","files":[]}'):
            (self.target / self.LOCK).write_text(invalid, encoding='utf-8')
            self.refused(EN, 'update', '--switch-language', '--yes')
        self.write_lock(original)
        (self.target / self.PROMPT).write_bytes((EN / self.PROMPT).read_bytes())
        self.refused(EN, 'update', '--switch-language', '--yes')

    def test_switch_legacy_lock_and_crlf(self):
        import hashlib
        self.ok(KO, 'install', '--yes')
        lock = self.lock()
        del lock['language']
        for rel in lock['files']:
            p = self.target / rel
            crlf = p.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n')
            p.write_bytes(crlf)
            lock['files'][rel] = hashlib.sha256(crlf).hexdigest()
        self.write_lock(lock)
        self.ok(EN, 'update', '--switch-language', '--yes')
        self.assertEqual(self.lock()['language'], 'en')
        self.ok(EN, 'check')
        self.ok(KO, 'update', '--switch-language', '--yes')
        self.ok(KO, 'check')

    def test_switch_refuses_all_on_custom_harness_conflicts(self):
        import hashlib
        self.ok(KO, 'install', '--yes')
        p = self.target / self.MANAGER
        original = p.read_bytes()
        p.write_bytes(original + b'\ncustom instructions\n')
        self.refused(EN, 'update', '--switch-language', '--yes', path=self.MANAGER)
        p.write_bytes(original)
        lock = self.lock()
        missing = dict(lock['files'])
        del missing[self.MANAGER]
        self.write_lock(dict(lock, files=missing))
        self.refused(EN, 'update', '--switch-language', '--yes', path=self.MANAGER)
        retired = '.claude/agents/retired.md'
        (self.target / retired).write_bytes(b'modified')
        lock['files'][retired] = hashlib.sha256(b'original').hexdigest()
        self.write_lock(lock)
        self.refused(EN, 'update', '--switch-language', '--yes', path=retired)
        (self.target / retired).write_bytes(b'original')
        custom = self.target / '.claude/agents/my-custom.md'
        custom.write_bytes(b'user prompt')
        self.ok(EN, 'update', '--switch-language', '--yes')
        self.assertFalse((self.target / retired).exists())
        self.assertEqual(custom.read_bytes(), b'user prompt')

    def test_switch_preview_is_read_only(self):
        self.ok(KO, 'install', '--yes')
        before = self.snapshot()
        out = self.ok(EN, 'update', '--switch-language')
        self.assertIn('ko -> en', out)
        self.assertIn(self.MANAGER, out)
        self.assertEqual(before, self.snapshot())
        self.ok(EN, 'update', '--switch-language', '--yes')
        self.assertEqual(self.lock()['language'], 'en')

    def git(self, *args, target=None):
        r = subprocess.run(['git', '-C', str(target or self.target), *args],
                           capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        return r.stdout.strip()

    def init_repo(self):
        self.git('init')
        self.git('config', 'user.name', 'Test')
        self.git('config', 'user.email', 'test@example.invalid')

    def write_state(self, state):
        d = self.target / '.git/claude-auto'
        d.mkdir(parents=True, exist_ok=True)
        (d / 'state.json').write_text(json.dumps(state), encoding='utf-8')
        return d

    def test_switch_rejects_linked_worktree_and_subdirectory(self):
        self.ok(KO, 'install', '--yes')
        self.init_repo()
        self.git('add', '.')
        self.git('commit', '-m', 'initial')
        worktree = self.target.parent / 'worktree'
        self.git('worktree', 'add', '-b', 'task', str(worktree))
        before = {rel: p.read_bytes() for rel, p in files(worktree).items()}
        self.refused(EN, 'update', '--switch-language', '--yes', target=worktree)
        self.assertEqual(before, {rel: p.read_bytes() for rel, p in files(worktree).items()})
        nested = self.target / 'nested'
        nested.mkdir()
        self.ok(KO, 'install', '--yes', target=nested)
        self.refused(EN, 'update', '--switch-language', '--yes', target=nested)

    def test_switch_refuses_unpaused_active_or_corrupt_state(self):
        self.ok(KO, 'install', '--yes')
        self.init_repo()
        for state in ('RESEARCHING', 'DESIGNING', 'PREVIEWING', 'IMPLEMENTING', 'VERIFYING', 'MERGING', 'UNKNOWN'):
            with self.subTest(state=state):
                self.write_state({'paused': {'reason': 'maintenance'}, 'tasks': {'T': {'state': state}}})
                self.refused(EN, 'update', '--switch-language', '--yes')
        for bad in ({'paused': None, 'tasks': {}}, {'paused': True, 'tasks': {}},
                    {'paused': {'reason': 'maintenance'}, 'tasks': []},
                    {'paused': {'reason': 'maintenance'}, 'tasks': {'T': {}}}):
            self.write_state(bad)
            self.refused(EN, 'update', '--switch-language', '--yes')
        folder = self.write_state({'paused': {'reason': 'maintenance'}, 'tasks': {}})
        (folder / 'state.json').write_text('not JSON', encoding='utf-8')
        self.refused(EN, 'update', '--switch-language', '--yes')
        self.write_state({'paused': {'reason': 'maintenance'}, 'tasks': {}})
        for lock in ('state.lock', 'integrate.lock', 'models.lock'):
            path = folder / lock
            path.write_text('held', encoding='utf-8')
            self.refused(EN, 'update', '--switch-language', '--yes')
            path.unlink()

    def test_switch_preserves_paused_pending_state(self):
        self.ok(KO, 'install', '--yes')
        self.init_repo()
        folder = self.write_state({'paused': {'reason': 'maintenance'}, 'tasks': {
            'T1': {'state': 'PENDING'}, 'T2': {'state': 'AWAITING_APPROVAL'},
            'T3': {'state': 'READY_TO_MERGE'}, 'T4': {'state': 'BLOCKED'}}})
        (folder / 'dashboard.json').write_bytes(b'{"uiLanguage":"ko"}')
        (folder / 'preview.html').write_bytes(b'<html>preview</html>')
        before = {rel: p.read_bytes() for rel, p in files(folder).items()}
        self.ok(EN, 'update', '--switch-language', '--yes')
        self.assertEqual(before, {rel: p.read_bytes() for rel, p in files(folder).items()})

    def test_switch_rechecks_before_apply(self):
        import importlib.util
        from unittest import mock
        self.ok(KO, 'install', '--yes')
        self.init_repo()
        self.write_state({'paused': {'reason': 'maintenance'}, 'tasks': {}})
        spec = importlib.util.spec_from_file_location('edition_switch_test', EN / 'asterbraid.py')
        tool = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(tool)

        def resume_during_confirmation():
            self.write_state({'paused': None, 'tasks': {}})
            return True

        before = (self.target / self.PROMPT).read_bytes(), (self.target / self.LOCK).read_bytes()
        with mock.patch.object(tool.sys, 'argv', ['asterbraid.py', 'update', str(self.target), '--switch-language']), \
                mock.patch.object(tool, 'confirm', resume_during_confirmation):
            self.assertEqual(tool.main(), 2)
        self.assertEqual(before, ((self.target / self.PROMPT).read_bytes(), (self.target / self.LOCK).read_bytes()))
