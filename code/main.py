#!/usr/bin/env python3

import os
import sys
from gui_interface import run_gui_mode


def main():
    # Check for root privileges
    if os.geteuid() != 0:
        print("This program must be run as root!")
        sys.exit(1)

    # Run the GUI version
    run_gui_mode()


if __name__ == "__main__":
    main()