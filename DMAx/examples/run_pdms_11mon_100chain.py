"""Run the DMAx2 PDMS 11-monomer/100-chain example."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from dmax2.config import DMAx2WorkflowSpec
from dmax2.workflow import DMAx2Workflow


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default=Path(__file__).with_name("pdms_11mon_100chain.yaml"))
    parser.add_argument("--workdir", default="PDMS_11mon_100chain_dmax2")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--synthetic", action="store_true")
    args = parser.parse_args()

    spec = DMAx2WorkflowSpec.from_file(args.config)
    result = DMAx2Workflow(spec).run_all(args.workdir, dry_run=args.dry_run, synthetic=args.synthetic)
    print(json.dumps(result.to_dict(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
