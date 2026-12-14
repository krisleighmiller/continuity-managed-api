"""Fast tests for the 1b.07 runtime-view GC (flock semantics)."""
import fcntl

from hermes_cli import confinement as c


def make_view(cache, key, ready=True):
    view = cache / key
    view.mkdir(parents=True)
    if ready:
        (view / '.ready').write_text('{}\n')
    return view


def test_gc_removes_obsolete_keeps_current(tmp_path):
    cache = tmp_path / 'cache'
    old = make_view(cache, 'oldkey')
    make_view(cache, 'newkey')
    (cache / '.build.lock').write_text('')
    c._gc_views(cache, 'newkey')
    assert not old.exists()


def test_gc_keeps_live_holder(tmp_path):
    cache = tmp_path / 'cache'
    old = make_view(cache, 'oldkey')
    lock = (old / c._VIEW_LOCK_NAME).open('a')
    fcntl.flock(lock, fcntl.LOCK_SH)
    try:
        c._gc_views(cache, 'newkey')
        assert old.exists(), 'live sandbox view must survive'
    finally:
        fcntl.flock(lock, fcntl.LOCK_UN)
        lock.close()
    c._gc_views(cache, 'newkey')
    assert not old.exists(), 'released view is collectable'


def test_gc_skips_dot_entries(tmp_path):
    cache = tmp_path / 'cache'
    dot = cache / '.something'
    dot.mkdir(parents=True)
    (dot / '.ready').write_text('{}\n')
    c._gc_views(cache, 'newkey')
    assert dot.exists()
