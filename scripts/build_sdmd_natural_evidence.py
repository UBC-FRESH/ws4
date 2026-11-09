"""Build natural-origin SDMD AU evidence slices from the public FAIB PSP compilation.

The implementation lives in :mod:`ws4.sdmd.au_evidence`; this script keeps the
stable command-line entry point used by the evidence report.

Run from the repository root:

    python scripts/build_sdmd_natural_evidence.py \
        --psp-dir /path/to/psp-public \
        --out-dir ws4/sdmd/data/pilot-bc-natural
"""

from __future__ import annotations


def main() -> None:
    """Run the packaged natural-evidence builder."""
    from ws4.sdmd.au_evidence import main as build

    build()


if __name__ == "__main__":
    main()
