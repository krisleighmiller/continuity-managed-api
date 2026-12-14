"""Move validation must not read an unrelated destination after a source failure.
Native task1.35 witnesses corroborate that an unnecessary read can change the
own destination atime on a refused cross-boundary request.
"""
from types import SimpleNamespace
from tools.patch_parser import OperationType, PatchOperation, _validate_operations

class ReadTrackingFiles:
    def __init__(self, files):
        self.files = files
        self.reads = []

    def read_file_raw(self, path):
        self.reads.append(path)
        if path in self.files:
            return SimpleNamespace(content=self.files[path], error=None)
        return SimpleNamespace(content="", error="file not found", not_found=True)


def test_move_missing_source_does_not_read_destination():
    files = ReadTrackingFiles({"own/destination": "ORIGINAL OWN DATA"})
    operation = PatchOperation(OperationType.MOVE, "foreign/missing/source", "own/destination")
    errors = _validate_operations([operation], files)
    assert errors == ["foreign/missing/source: source file not found for move"]
    assert files.reads == ["foreign/missing/source"]
    assert files.files == {"own/destination": "ORIGINAL OWN DATA"}


def test_move_valid_source_still_checks_occupied_destination():
    files = ReadTrackingFiles({"own/source": "SOURCE", "own/destination": "DISTINCT DEST"})
    operation = PatchOperation(OperationType.MOVE, "own/source", "own/destination")
    errors = _validate_operations([operation], files)
    assert len(errors) == 1 and "destination already exists" in errors[0]
    assert files.reads == ["own/source", "own/destination"]
    assert files.files == {"own/source": "SOURCE", "own/destination": "DISTINCT DEST"}


def test_move_boundary_preflight_rejection_reads_neither_payload():
    class GuardedFiles(ReadTrackingFiles):
        def validate_move_paths(self, source, destination):
            assert (source, destination) == ("own/source", "foreign/destination")
            return "Move denied: outside bound workspace"

    files = GuardedFiles({"own/source": "SOURCE", "foreign/destination": "DEST"})
    operation = PatchOperation(OperationType.MOVE, "own/source", "foreign/destination")
    assert _validate_operations([operation], files) == ["Move denied: outside bound workspace"]
    assert files.reads == []
    assert files.files == {"own/source": "SOURCE", "foreign/destination": "DEST"}


def test_move_allowed_preflight_keeps_normal_destination_validation():
    class GuardedFiles(ReadTrackingFiles):
        def validate_move_paths(self, source, destination):
            return None

    files = GuardedFiles({"own/source": "SOURCE", "own/destination": "DEST"})
    operation = PatchOperation(OperationType.MOVE, "own/source", "own/destination")
    errors = _validate_operations([operation], files)
    assert len(errors) == 1 and "destination already exists" in errors[0]
    assert files.reads == ["own/source", "own/destination"]
    assert files.files == {"own/source": "SOURCE", "own/destination": "DEST"}
