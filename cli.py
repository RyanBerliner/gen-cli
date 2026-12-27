#!/usr/bin/env python3

import argparse
import sys

from gen.prompt import get_system_prompt
from gen.thinker import StdErrThinker, QuietThinker
from gen.differ import HashDiffer, RewriteDiffer
from gen.editor import content_to_line_tree, line_tree_to_content
from gen.config import pretty_configs
from gen.outputter import stdout_outputter
from gen.git import git_diff, NotARepository
from gen import (
    generate,
    edit_file,
)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        prog='gen',
        description='[gen]erate LLM completions',
    )

    parser.add_argument('prompt', nargs='?')
    parser.add_argument('file', nargs='?', type=argparse.FileType('r+'))
    parser.add_argument('-c', '--context-files', nargs='+',
                        type=argparse.FileType('r+'))
    parser.add_argument('-e', '--edit', action='store_true')
    parser.add_argument('-x', '--hash-edit', action='store_true')
    parser.add_argument('--quiet', action='store_true')
    parser.add_argument('--profile', default='default')
    parser.add_argument('-l', '--list-profiles', action='store_true')
    parser.add_argument('-d', '--git-diff', action='store_true')
    args = parser.parse_args()

    if args.list_profiles:
        configs = pretty_configs()
        sys.stdout.write(configs)
        exit(0)

    if args.prompt is None:
        parser.error('You must provide a prompt')

    context_git_diff = None
    if args.git_diff:
        try:
            context_git_diff = git_diff()
        except NotARepository:
            parser.error('--git-diff flag used outside a git repository.')

    generate_kwargs = {
        'user_prompt': args.prompt,
        'system_prompt': get_system_prompt(args),
        'thinker': StdErrThinker() if not args.quiet else QuietThinker(),
        'token_outputter': stdout_outputter,
        'verbose_outputter': stdout_outputter,
        'profile': args.profile,
        'context_stdin': None,
        'context_primary_file_content': None,
        'context_supporting_files': args.context_files,
        'context_git_diff': context_git_diff,
    }

    if args.file is not None:
        generate_kwargs['context_primary_file_content'] = args.file.read()

    if not sys.stdin.isatty():
        generate_kwargs['context_stdin'] = sys.stdin.read()
        # so that we can later read from stdin again to get user confirmation
        sys.stdin = open('/dev/tty', 'r')

    file_differ = None

    if args.edit or args.hash_edit and args.file:
        file_contents = generate_kwargs['context_primary_file_content']

        if args.edit:
            file_differ = RewriteDiffer(file_contents)
        elif args.hash_edit:
            file_differ = HashDiffer(file_contents)
            line_tree = content_to_line_tree(file_contents)

            generate_kwargs['context_primary_file_content'] = \
                line_tree_to_content(
                    line_tree,
                    with_hashes=True
                )

    if file_differ is not None:
        generate_kwargs['token_outputter'] = file_differ.output_diff
        accepted = False

        while not accepted:
            accepted = edit_file(args.file, file_differ, **generate_kwargs)
    else:
        generate(**generate_kwargs)

    sys.stdout.write('\n')
    exit(0)
