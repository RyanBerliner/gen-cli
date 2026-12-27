import os
import subprocess


class NotARepository(Exception):
    pass


def git_diff():

    try:
        existing_result = subprocess.run(
            ['git', 'diff', 'HEAD'],
            capture_output=True,
            check=True
        ).stdout.decode()
    except subprocess.CalledProcessError:
        # this could be a valid path for newly initialized repos
        existing_result = ''

    try:
        new_files_result = subprocess.run(
            [
                'git',
                'ls-files',
                '--other',
                '--exclude-standard',
                '-z',
                '--',
                ':/'
            ],
            capture_output=True,
            check=True
        )
    except subprocess.CalledProcessError:
        # no catch on this guy, as it should fail if the user tries when not in
        # a git repo
        raise NotARepository

    new_files_diffs = []
    for path in new_files_result.stdout.split(b'\0'):
        if not path:
            continue

        command = ['git', 'diff', '--no-index', '--', '/dev/null']
        if path == b'-':
            command.append('./-')
        else:
            command.append(os.fsdecode(path))

        new_file_diff = subprocess.run(command, capture_output=True)
        new_files_diffs.append(new_file_diff.stdout.decode())

    new_files_diff = ''.join(new_files_diffs)
    return existing_result + new_files_diff
