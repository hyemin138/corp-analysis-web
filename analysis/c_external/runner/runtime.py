"""Explicit, isolated output roots; no dependency on a previous workstation."""
import os
from pathlib import Path


def area_root(area):
    return Path(os.environ.get('TAEWOONG_WORKDIR', '_local/work')).resolve()/area


def prepare(area):
    root=area_root(area)
    for name in ('inputs','sources','results','analysis','logs','audit','dashboard'):
        (root/name).mkdir(parents=True,exist_ok=True)
    return root
