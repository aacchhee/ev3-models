"""Shared helpers for the insertion check: model rows and the loaded library.

Call audit_geometry.setup(LIBRARY_ZIP) first.
"""
import sys, re, collections
from functools import cache
from pathlib import Path
sys.dont_write_bytecode = True
import numpy as np, audit_geometry as g
from connections import placed, reference


def rows(path):
    """[(n, step, part, colour, matrix)] in order, n from 1"""
    out = []; st = 1; n = 0
    for l in open(path, encoding='utf-8-sig'):
        x = l.split()
        if x[:2] == ['0', 'STEP']:
            st += 1
        elif x and x[0] == '1':
            n += 1; name, t = reference(x); out.append((n, st, Path(name).stem, int(x[1]), t))
    return out


@cache
def title(p):
    return g.lib.title(p + '.dat')
