"""Compile maintained sources in memory, without bytecode/cache writes."""
from pathlib import Path
paths=[*Path("phase1").glob("task136139*.py"),Path("tools/file_operations.py"),Path("tools/file_operations_native.py"),Path("tests/tools/test_atomic_write_parent_custody.py")]
for path in paths:compile(path.read_text(),str(path),"exec")
print({"syntax_compiled":len(paths),"bytecode_written":False})
