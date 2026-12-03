"""Compatible CLI entry point; the implementation lives in workbench_runner."""
import sys
from workbench_runner import assess, command, main, read_log

if __name__ == '__main__':
    sys.exit(main())
