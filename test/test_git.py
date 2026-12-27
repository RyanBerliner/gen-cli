import sys

from unittest import TestCase

from gen.git import git_diff


class GitTest(TestCase):
    def test_git(self):
        # Nothing worth testing programatically at the moment
        pass


# For manual tests. Run directly: `python -m test.test_git`
if __name__ == '__main__':
    diff = git_diff()
    sys.stdout.write(diff)
    exit(0)
