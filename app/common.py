#!/usr/bin/env python
# encoding: utf-8

from pathlib import Path


def open(path, mode='r'):
    return Path(path).open(mode=mode, encoding='utf-8')
