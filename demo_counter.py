"""Reproducible, provider-free counter walkthrough using approved browser checks.

Prepare a scratch folder, observe the deliberately seeded behavior failure,
correct the draft by hand, and export only after the same checks pass.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import uuid

from browser_safety import ERROR_KINDS
from demo_self_heal import BROKEN_COUNTER
from intent_checks import check_intent, describe_check, validate_checks
from web_documents import MAX_CODE_CHARS


DEFAULT_DIRECTORY = Path(__file__).resolve().parent / 'artifacts' / 'counter-demo'
DRAFT_NAME = 'counter-draft.html'
CHECKS_NAME = 'checks.json'
EXPORT_NAME = 'counter-verified.html'

# Reuse the project's controlled example; its title/comment remain accurate
# before and after the one-line manual correction.
DEMO_SOURCE = BROKEN_COUNTER.replace(
    'Controlled demo - deliberately seeded logic bug',
    'Controlled demo - counter behavior exercise',
).replace(
    '// Intentional demo bug: the requirement says add one.',
    '// Requirement: add exactly one.',
) + '\n'
BUG = 'count += 2;'
FIX = 'count += 1;'
CORRECTED_SOURCE = DEMO_SOURCE.replace(BUG, FIX, 1)

CHECKS = [
    {'action': 'expect_text', 'by': 'css', 'selector': '#count', 'text': '0',
     'description': 'Counter starts at 0'},
    {'action': 'click', 'by': 'role', 'role': 'button', 'name': 'Increase',
     'description': 'Press Increase'},
    {'action': 'expect_text', 'by': 'css', 'selector': '#count', 'text': '1',
     'description': 'Increase changes 0 to 1'},
    {'action': 'click', 'by': 'role', 'role': 'button', 'name': 'Increase',
     'description': 'Press Increase again'},
    {'action': 'expect_text', 'by': 'css', 'selector': '#count', 'text': '2',
     'description': 'Increase changes 1 to 2'},
    {'action': 'click', 'by': 'role', 'role': 'button', 'name': 'Decrease',
     'description': 'Press Decrease'},
    {'action': 'expect_text', 'by': 'css', 'selector': '#count', 'text': '1',
     'description': 'Decrease changes 2 to 1'},
    {'action': 'click', 'by': 'role', 'role': 'button', 'name': 'Reset',
     'description': 'Press Reset'},
    {'action': 'expect_text', 'by': 'css', 'selector': '#count', 'text': '0',
     'description': 'Reset changes 1 to 0'},
]


def canonical_checks(checks):
    return json.dumps(checks, sort_keys=True, separators=(',', ':')).encode('utf-8')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_new(path, data):
    # Exclusive creation preserves an existing draft, export or report.
    with path.open('xb') as handle:
        handle.write(data)


def prepare(directory):
    if DEMO_SOURCE.count(BUG) != 1:
        raise ValueError('The controlled fixture no longer contains exactly one seeded bug.')
    directory.mkdir(parents=True, exist_ok=False)
    write_new(directory / DRAFT_NAME, DEMO_SOURCE.encode('utf-8'))
    write_new(directory / CHECKS_NAME, (json.dumps(CHECKS, indent=2) + '\n').encode('utf-8'))
    print(f'Created {directory / DRAFT_NAME} with the intentional Increase bug.')
    print(f'Review the fixed plan in {directory / CHECKS_NAME}.')
    print('The draft is untested. Run check with --approve to collect real browser evidence.')
    return 0


def load_inputs(directory):
    plan = directory / CHECKS_NAME
    if plan.stat().st_size > 100_000:
        raise ValueError('The fixed demo plan is unexpectedly large. Prepare a new demo folder.')
    checks = validate_checks(json.loads(plan.read_text(encoding='utf-8')))
    if checks != CHECKS:
        raise ValueError('The fixed demo plan changed. Restore checks.json or prepare a fresh folder; do not weaken the assertions.')
    draft = directory / DRAFT_NAME
    if draft.stat().st_size > MAX_CODE_CHARS * 4 + 3:
        raise ValueError('Keep the demo draft under 100,000 characters.')
    source = draft.read_bytes()
    # Text editors may save Windows CRLF or a UTF-8 BOM. Keep the exact bytes
    # in evidence and exports, but normalize the text for fixture comparison.
    document = source.decode('utf-8-sig').replace('\r\n', '\n')
    if len(document) > MAX_CODE_CHARS:
        raise ValueError('Keep the demo draft under 100,000 characters.')
    return checks, source, document


def verified(report, checks):
    expected = [describe_check(check) for check in checks]
    return (
        report.get('passed') is True
        and report.get('status') == 'passed'
        and report.get('checks_passed') == expected
        and report.get('checks_not_run') == []
        and all(report.get(kind) == [] for kind in ERROR_KINDS)
    )


def run_approved(directory, export=False):
    checks, source, document = load_inputs(directory)
    target = directory / EXPORT_NAME
    if export:
        if target.exists():
            raise FileExistsError(f'{target} already exists. The previous export was not overwritten.')
        if document.rstrip('\n') != CORRECTED_SOURCE.rstrip('\n'):
            raise ValueError(
                f'For this standalone demo, export only the original sample after changing {BUG!r} to {FIX!r}.'
            )

    result = check_intent(document, checks)
    passed = verified(result, checks)
    # A dated, unique report records the exact tested bytes and same-plan
    # fingerprint. The failing report is never erased by a later passing run.
    observed_at = datetime.now(timezone.utc)
    report_path = directory / (
        'report-' + observed_at.strftime('%Y%m%dT%H%M%S%fZ') + '-' + uuid.uuid4().hex[:8] + '.json'
    )
    evidence = {
        'demo': 'counter-manual-checks',
        'observed_at_utc': observed_at.isoformat(),
        'approved': True,
        'source_file': DRAFT_NAME,
        'source_sha256': digest(source),
        'checks_file': CHECKS_NAME,
        'checks_sha256': digest(canonical_checks(checks)),
        'checks': checks,
        'selected_checks_verified': passed,
        'browser_report': result,
    }
    write_new(report_path, (json.dumps(evidence, indent=2) + '\n').encode('utf-8'))
    print(f'Evidence: {report_path}')

    if not passed:
        if result.get('execution_errors') or result.get('status') == 'error':
            print('COULD NOT RUN: browser execution failed. See the report.')
            return 2
        if result.get('status') == 'failed' and any(result.get(kind) for kind in ERROR_KINDS):
            failed = result.get('behavior_errors') or []
            if failed:
                print(f'CHECK FAILED: {failed[0].get("step", "Behavior assertion")}')
                print(str(failed[0].get('details', ''))[:500])
            else:
                print('CHECK FAILED: runtime errors were observed.')
            print('Correct the draft manually, then rerun the same approved plan.')
            return 1
        print('INCOMPLETE: the browser did not establish all selected assertions.')
        return 2

    print(f'PASS: all {len(checks)} selected checks passed; no runtime errors observed.')
    if export:
        # Check the local inputs again after Chromium completes. Never label a
        # source modified in the meantime with the preceding evidence.
        current_checks, current_source, _ = load_inputs(directory)
        if current_source != source or current_checks != checks:
            raise ValueError('The draft or plan changed during verification. Rerun export.')
        write_new(target, source)
        print(f'Exported the verified self-contained HTML: {target}')
    print('This establishes the selected counter behavior only, not general site correctness.')
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    for command, help_text in (
        ('prepare', 'Create a new intentionally broken draft and the fixed plan.'),
        ('check', 'Run the reviewed plan and preserve a report.'),
        ('export', 'Rerun all checks and export only the corrected sample on a complete pass.'),
    ):
        subparser = commands.add_parser(command, help=help_text)
        subparser.add_argument('--directory', type=Path, default=DEFAULT_DIRECTORY,
                               help='Demo scratch directory (default: artifacts/counter-demo).')
        if command != 'prepare':
            subparser.add_argument('--approve', action='store_true',
                                   help='Explicitly approve the reviewed fixed browser checks.')
    args = parser.parse_args(argv)
    try:
        if args.command == 'prepare':
            return prepare(args.directory)
        if not args.approve:
            raise ValueError('Review checks.json, then rerun with --approve to execute the fixed plan.')
        return run_approved(args.directory, export=args.command == 'export')
    except (OSError, ValueError) as error:
        print(f'ERROR: {error}')
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
