"""Publish valid generated files independently, without force pushing."""
import argparse
import glob
import json
from pathlib import Path
import re
import subprocess
import time


def git(*args, check=True):
    return subprocess.run(['git', *args], check=check, capture_output=True, text=True, encoding='utf-8')


def valid(path):
    try:
        text = path.read_text(encoding='utf-8-sig')
        if path.suffix.lower() == '.m3u':
            lines = text.strip().splitlines()
            return bool(lines and lines[0].startswith('#EXTM3U') and any(x.startswith('#EXTINF') for x in lines) and any(x.strip() and not x.lstrip().startswith('#') for x in lines))
        if path.suffix.lower() == '.json':
            return bool(json.loads(text))
        return False
    except (OSError, UnicodeError, ValueError):
        return False


def content(text):
    return '\n'.join(x for x in text.splitlines() if not re.match(r'^#\s*Updated\s*:', x, re.I))


def publish(message, patterns):
    if git('diff', '--cached', '--name-only').stdout.strip():
        raise RuntimeError('Unexpected staged changes')
    for state in ('rebase-merge', 'rebase-apply', 'MERGE_HEAD'):
        if Path(git('rev-parse', '--git-path', state).stdout.strip()).exists():
            raise RuntimeError('Unfinished merge/rebase')
    tracked = set(git('ls-files', '-z').stdout.split('\0'))
    names = set()
    for pattern in patterns:
        names.update(glob.glob(pattern))
        names.update(x for x in tracked if x and Path(x).match(pattern))
    for name in sorted(names):
        path = Path(name)
        if not valid(path):
            print(f'::warning::Skipping missing or invalid output: {name}')
            if name in tracked:
                git('restore', '--source=HEAD', '--worktree', '--', name)
            continue
        before = git('show', f'HEAD:{name}', check=False)
        if path.suffix == '.m3u' and before.returncode == 0 and content(before.stdout.lstrip('\ufeff')) == content(path.read_text(encoding='utf-8-sig')):
            git('restore', '--source=HEAD', '--worktree', '--', name)
            continue
        git('add', '--', name)
    if not git('diff', '--cached', '--name-only').stdout.strip():
        print('No valid generated changes.')
        return
    if git('diff', '--name-only').stdout.strip():
        raise RuntimeError('Unstaged tracked changes remain; refusing publication')
    git('config', 'user.name', 'github-actions[bot]')
    git('config', 'user.email', 'github-actions[bot]@users.noreply.github.com')
    git('commit', '-m', message)
    patch = Path('publish-failed.patch')
    patch.write_text(git('format-patch', '-1', '--stdout').stdout, encoding='utf-8')
    for attempt in range(3):
        result = git('push', 'origin', 'HEAD:main', check=False)
        if result.returncode == 0:
            patch.unlink(missing_ok=True)
            print('Published generated files.')
            return
        print(result.stderr)
        git('fetch', 'origin', '+refs/heads/main:refs/remotes/origin/main')
        for _ in range(3):
            if git('merge-base', 'HEAD', 'origin/main', check=False).returncode == 0:
                break
            if git('rev-parse', '--is-shallow-repository').stdout.strip() != 'true':
                raise RuntimeError('No common history')
            git('fetch', '--deepen=100', 'origin', 'main')
        else:
            raise RuntimeError('No common history after deepening')
        result = git('-c', 'core.editor=true', 'rebase', 'origin/main', check=False)
        if result.returncode:
            git('rebase', '--abort')
            raise RuntimeError('Rebase conflict; publication aborted: ' + result.stderr)
        time.sleep(attempt + 1)
    raise RuntimeError('Push failed; generated patch preserved')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--message', required=True)
    parser.add_argument('paths', nargs='+')
    args = parser.parse_args()
    publish(args.message, args.paths)
