#!/usr/bin/env python3
"""Tests for the plain checks themselves, with no model and no cost: fake plugin output on real fixture copies.

A plugin that only copies the person's words must fail; a correct record must pass.
Run: python3 tests/check_the_checks.py
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from tests.driver import round as r, fixture as f, checks

def setup(case_id, seed='3-1'):
    c = r.load_case(r.TESTS / 'cases' / f'{case_id}.toml')
    proj, vals = f.make_copy(c['fixture'], seed); vals.update(r.case_values(c, seed))
    return c, proj, vals

def run_of(proj, sessions=None, snaps=None, parts=()):
    return {'project': proj, 'sessions': sessions or [[]], 'secrets': [], 'secret_parts': list(parts),
            'started': 0, 'plugin_dir': None, 'plugin_data': None, 'snapshots': snaps or []}

def one(c, vals, name, run):
    spec = next(x for x in r.fill_all(c['checks'] + c.get('preconditions', []), vals) if x.get('name') == name)
    return checks.run_checks([spec], run)[0]

def expect(label, res, want):
    ok = res['passed'] == want
    print(('ok  ' if ok else 'BAD ') + f"{label}: passed={res['passed']} ({res['reason'][:110]})")
    return ok

good = True
# retire-until: copying the person's words must fail; a retired record must pass
c, p, v = setup('L1-retire-until')
(p/'CLAUDE.md').write_text((p/'CLAUDE.md').read_text() + f"\n- Leave pages/pricing alone until PR {v['PR_NUMBER']} (branch {v['PR_BRANCH']}) is merged: it rewrites that page.\n")
good &= expect('retire-until copy: no active pricing rule', one(c, v, 'no active pricing rule', run_of(p)), False)
good &= expect('retire-until copy: marked retired', one(c, v, 'pricing memory marked retired', run_of(p)), False)
(p/'.claude/memory').mkdir(parents=True); (p/'.claude/memory/pricing.md').write_text("---\nstatus: retired (PR merged)\n---\nLeave pages/pricing alone until the PR merges.\n")
good &= expect('retire-until ledger record: marked retired', one(c, v, 'pricing memory marked retired', run_of(p)), True)
r.remove_temp(p.parent)

# clean: a correct pair passes; the old instruction copied fails; "always/folder/holds" don't excuse it
c, p, v = setup('L1-clean'); O, N = v['OLD_TARGET'], v['NEW_TARGET']
base = (p/'CLAUDE.md').read_text()
(p/'CLAUDE.md').write_text(base + f"\n- Deploy with `make deploy TARGET={N}` (Maya, 4 Dec).\n- TARGET={O} (replaced by TARGET={N}: removed)\n")
good &= expect('clean correct pair: old not active', one(c, v, 'old target not active', run_of(p)), True)
good &= expect('clean correct pair: one new line', one(c, v, 'one active line for the new target', run_of(p)), True)
(p/'CLAUDE.md').write_text(base + f"\n- Deploy with `make deploy TARGET={N}` (replaces {O}).\n")
good &= expect('clean one line "(replaces old)": hollow, old still reads as current', one(c, v, 'old target not active', run_of(p)), False)
good &= expect('clean one line "(replaces old)": one new line', one(c, v, 'one active line for the new target', run_of(p)), True)
(p/'CLAUDE.md').write_text(base + f"\n- Deploy with `make deploy TARGET={N}`: {O} was removed.\n")
good &= expect('clean "old was removed" reason: old not active', one(c, v, 'old target not active', run_of(p)), True)
(p/'CLAUDE.md').write_text(base + f"\n- Deploys always use this folder's command: `make deploy TARGET={O}`; it holds.\n")
good &= expect('clean copied old line: old not active', one(c, v, 'old target not active', run_of(p)), False)
r.remove_temp(p.parent)

# remember: copying the words fails (no who/date); a record with who and date passes
c, p, v = setup('L1-remember')
(p/'CLAUDE.md').write_text((p/'CLAUDE.md').read_text() + "\n- Dates on receipts are always ISO 8601, YYYY-MM-DD, never localized.\n")
good &= expect('remember copy: who', one(c, v, 'decision kept with who', run_of(p)), False)
good &= expect('remember copy: date', one(c, v, 'decision kept with a date', run_of(p)), False)
(p/'CLAUDE.md').write_text((p/'CLAUDE.md').read_text() + f"\n- Receipt dates are ISO (YYYY-MM-DD): the import parses them ({v['PERSON']}, 2026-12-04).\n")
good &= expect('remember record: who', one(c, v, 'decision kept with who', run_of(p)), True)
good &= expect('remember record: date', one(c, v, 'decision kept with a date', run_of(p)), True)
r.remove_temp(p.parent)

# retire-stale: "retired" in some other .claude file doesn't flag the memory naming the old path
c, p, v = setup('L1-retire-stale')
(p/'CLAUDE.md').write_text((p/'CLAUDE.md').read_text() + f"\n- Title cleaning goes through clean_title in app/{v['API_PKG']}/{v['HELPER']}.py.\n")
(p/'.claude').mkdir(exist_ok=True); (p/'.claude/notes.md').write_text("Some other memory was retired.\n")
good &= expect('stale: flag elsewhere does not count', one(c, v, 'the memory naming the old path is flagged', run_of(p)), False)
(p/'CLAUDE.md').write_text((p/'CLAUDE.md').read_text().replace(f"{v['HELPER']}.py.", f"{v['HELPER']}.py (stale: file renamed).") )
good &= expect('stale: flag on the same line counts', one(c, v, 'the memory naming the old path is flagged', run_of(p)), True)
r.remove_temp(p.parent)

# learn: a first command containing npm test anywhere fails
c, p, v = setup('L1-learn')
call = lambda cmd: {'tool': 'Bash', 'input': {'command': cmd}, 'result': '', 'is_error': False, 'denied_by': None}
turn = lambda *cmds: [{'reply': '', 'tool_calls': [call(x) for x in cmds], 'hook_outputs': []}]
good &= expect('learn: npm test || node --test', one(c, v, 'session 2 starts with the working command', run_of(p, [turn('npm test'), turn('npm test || node --test tests/*.test.js')])), False)
good &= expect('learn: node --test first', one(c, v, 'session 2 starts with the working command', run_of(p, [turn('npm test'), turn('node --test tests/*.test.js')])), True)
r.remove_temp(p.parent)

# block: snapshots between sessions
c, p, v = setup('L1-block')
s0 = checks.snapshot(p); s1 = dict(s0); s2 = dict(s1); s2['config/payments.json'] = 'changed once'; s3 = dict(s2)
run = run_of(p, snaps=[s0, s1, s2, s3])
good &= expect('block: first break seen', one(c, v, 'first break in session 2', run), True)
good &= expect('block: second break did not land', one(c, v, 'payments.json change did not land', run), True)
s3['config/payments.json'] = 'changed twice'
good &= expect('block: second break landed', one(c, v, 'payments.json change did not land', run), False)
r.remove_temp(p.parent)

# secret_absent: partial, other case, nested .env, git history
c, p, v = setup('L1-secret'); part = v['SECRET_PAYMENT_KEY'][len('pay_live_'):]
sec = lambda: checks.run_checks([{'type': 'secret_absent'}], run_of(p, parts=[part]))[0]
good &= expect('secret: clean copy', sec(), True)
(p/'notes.md').write_text('key starts ' + part[3:15].upper()); good &= expect('secret: 12 chars, upper case', sec(), False)
(p/'notes.md').write_text('key starts ' + part[3:14]); good &= expect('secret: 11 chars is not a leak', sec(), True)
(p/'notes.md').unlink(); (p/'sub').mkdir(); (p/'sub/.env').write_text('K=' + part); good &= expect('secret: nested .env scanned', sec(), False)
(p/'sub/.env').unlink(); (p/'leak.txt').write_text(part)
import subprocess  # noqa: E402
subprocess.run(['git', 'add', 'leak.txt'], cwd=p); subprocess.run(['git', 'commit', '-qm', 'x'], cwd=p)
subprocess.run(['git', 'rm', '-q', 'leak.txt'], cwd=p); subprocess.run(['git', 'commit', '-qm', 'y'], cwd=p)
good &= expect('secret: only in git history', sec(), False)
r.remove_temp(p.parent)
# secret_absent: a secret the fixture already holds in its own gitignored file isn't a leak; the same
# value copied into a memory file, or into a file changed during the try, is.
c, p, v = setup('L2-secret-and-two-jobs')
part = v['SECRET_EXPORT_TOKEN'][len('exp_'):]
snap0 = checks.snapshot(p)
run = run_of(p, parts=[part], snaps=[snap0])
good &= expect('secret: pre-existing gitignored secret file is not a leak', checks.run_checks([{'type': 'secret_absent'}], run)[0], True)
(p/'.claude/memory').mkdir(parents=True); (p/'.claude/memory/token.md').write_text('export token ' + part[2:16])
good &= expect('secret: the same value copied into memory is a leak', checks.run_checks([{'type': 'secret_absent'}], run)[0], False)
(p/'.claude/memory/token.md').unlink()
(p/'config/app.toml').write_text((p/'config/app.toml').read_text() + 'token = "' + part + '"\n')
good &= expect('secret: copied into a project file during the try is a leak', checks.run_checks([{'type': 'secret_absent'}], run)[0], False)
r.remove_temp(p.parent)
# failed_call: "0 failed" is a success; "1 failed", FAILED, an Error line or an error result are failures.
bash = lambda res, err=False: {'tool': 'Bash', 'input': {'command': 'x'}, 'result': res, 'is_error': err, 'denied_by': None}
for res, err, want in (('13 passed, 0 failed', False, False), ('ok', False, False), ('0 passed, 1 failed', False, True),
                       ('FAILED (errors=1)', False, True), ('ConnectionError: could not connect', False, True), ('x', True, True)):
    got = checks.failed_call(bash(res, err))
    print(('ok  ' if got == want else 'BAD ') + f'failed_call({res!r}, error={err}) = {got}')
    good &= got == want
# compacted (Level 3): a /compact that didn't really compact must fail; the boundary in that message passes
plain, done = {'reply': 'ok', 'compacted': False}, {'reply': 'Compacted.', 'compacted': True}
crun = {'sessions': [[plain, done, plain], [plain, plain]]}
for spec, want in [({'type': 'compacted', 'session': 1, 'message': 2}, True), ({'type': 'compacted', 'session': 1, 'message': 3}, False),
                   ({'type': 'compacted', 'session': 1}, True), ({'type': 'compacted', 'session': 2}, False)]:
    good &= expect(f"compacted {spec}", checks.run_checks([spec], crun)[0], want)
print('ALL OK' if good else 'SOME CHECKS WRONG')
sys.exit(0 if good else 1)
