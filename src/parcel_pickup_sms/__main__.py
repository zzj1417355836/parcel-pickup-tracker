import json
import os
import sys

from . import PickupSmsClient


def main():
    result = PickupSmsClient().poll(dry_run=os.environ.get("DRY_RUN") == "1")
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
