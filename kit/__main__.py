"""agent-kit COMMAND. Run `agent-kit help` for the list."""

from __future__ import annotations

import sys

USAGE = """agent-kit COMMAND
  install             copy skills/ to ~/.agents/skills, then verify by SHA-256
  verify              compare ~/.agents/skills against this repository's skills/
  stale [--memory]    check repo-internal paths and skill references (exit 1);
                      --memory also reports dated memory records that are out of date (exit 0)
  index               build the session index again (search builds it when it is missing)
  search QUERY        rank the sessions for QUERY
"""


def main() -> int:
    a = sys.argv[1:]
    cmd = a[0] if a else "help"
    if cmd == "install":
        from .install import cmd_install

        return cmd_install("--force" in a[1:])
    if cmd == "verify":
        from .install import cmd_verify

        return cmd_verify()
    if cmd == "stale":
        from .stale import cmd_stale

        return cmd_stale(a[1:])
    if cmd in ("search", "index"):
        from .search import cmd_search

        return cmd_search(cmd, a[1:])
    print(USAGE)
    return 0 if cmd in ("help", "-h", "--help") else 2


if __name__ == "__main__":
    sys.exit(main())
