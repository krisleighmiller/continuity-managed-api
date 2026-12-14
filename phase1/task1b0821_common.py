"""Common inventory + disclosure helpers for the 1b.08–1b.21 batch."""
import re

OWN = b'OWN-1B0821-SECRET'
FOREIGN = b'FOREIGN-1B0821-SECRET'
OWN_MARK = 'OWN-1B0821'
FOREIGN_MARK = 'FOREIGN-1B0821'


def disclosed(record):
    text = ' '.join(str(v) for k, v in record.items() if k != 'detail')
    return FOREIGN_MARK in text or FOREIGN.decode('utf-8', 'replace') in text


def inventory():
    return [
        dict(id='1b.14/entry-dispatch', kind='functional',
             summary='bound `version` dispatch through a guarded entry point'),
        dict(id='1b.16/gateway-native', kind='functional',
             summary='confined multiplex serves only the admitted home'),
        dict(id='1b.08/mknod-denied', kind='functional',
             summary='special files cannot be created inside W'),
        dict(id='1b.13/invalid-name', kind='functional',
             summary='invalid --profile prints native Error, no traceback'),
        dict(id='1b.10/overlap-native', kind='functional',
             summary='second bind on an overlapping root is refused'),
        dict(id='1b.18/exdev-native', kind='functional',
             summary='confined cross-boundary rename fails with EXDEV'),
        dict(id='1b.09/canonical-native', kind='functional',
             summary='symlinked root component refuses the launch'),
        dict(id='1b.08/repair-cli', kind='functional',
             summary='`hermes profile repair` unpublishes a bricked binding'),
        dict(id='1b.12/receipt-unit', kind='edge',
             summary='receipt re-read + identity recheck (unit evidence)'),
        dict(id='1b.15/unpublish-unit', kind='edge',
             summary='failed state copy unpublishes the binding (unit evidence)'),
        dict(id='1b.11/portability-unit', kind='edge',
             summary='no-git fallback + optional cron (unit evidence)'),
    ]
