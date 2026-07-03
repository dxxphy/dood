#!/usr/bin/env python3
import sys
import os

os.environ.setdefault("GDK_BACKEND", "x11")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import TodoApp


def main():
    app = TodoApp()
    app.run(sys.argv)


if __name__ == "__main__":
    main()
