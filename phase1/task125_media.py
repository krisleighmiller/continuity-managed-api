"""Native task1.25 local consumer fixtures; no browser/device/model is launched.

Only transport and provider-input boundaries are synthetic. Persistence functions
are the shipped functions. A PNG is valid raster data; WAV is valid stdlib PCM;
VIDEO_STORAGE is deliberately NOT playable video (storage-only evidence).
"""
from __future__ import annotations

import asyncio
import base64
from contextlib import contextmanager
import io
import json
import os
from pathlib import Path
import struct
from types import SimpleNamespace
from unittest.mock import patch
import wave
import zlib


def _png_chunk(kind, payload):
    return (struct.pack(">I", len(payload)) + kind + payload
            + struct.pack(">I", zlib.crc32(kind + payload) & 0xffffffff))


PNG = (b"\x89PNG\r\n\x1a\n"
       + _png_chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0))
       + _png_chunk(b"IDAT", zlib.compress(b"\x00\x10\x20\x30\xff"))
       + _png_chunk(b"IEND", b""))
PNG_B64 = base64.b64encode(PNG).decode("ascii")
VIDEO_STORAGE = b"TASK125_VIDEO_STORAGE_ONLY_NOT_PLAYABLE\x00\xff"
VIDEO_B64 = base64.b64encode(VIDEO_STORAGE).decode("ascii")
_wav_buffer = io.BytesIO()
with wave.open(_wav_buffer, "wb") as _wav:
    _wav.setnchannels(1)
    _wav.setsampwidth(2)
    _wav.setframerate(8000)
    _wav.writeframes(b"\x00\x00" * 80)
WAV = _wav_buffer.getvalue()
del _wav_buffer, _wav
URL = "https://fixture.task125.invalid/input.png"
ELEMENT_PAYLOAD = {
    "app": "task125-fixture", "window_title": "Synthetic Ω", "total_elements": 1,
    "elements": [{"index": 1, "role": "button", "label": "Fixture Ω",
                  "bounds": [0, 0, 1, 1], "app": "task125-fixture"}],
}

UNRESOLVED_REAL_PEER_BOUNDARIES = (
    "Chromium/Lightpanda process disk caches, profile databases, logs and crash files",
    "browser-harness daemon IPC/session/trace/recording lifecycle (paths only here)",
    "Lightpanda sqlite HTTP cache/WAL/SHM and browser engine eviction",
    "cua-driver executable resolution/download/temp cleanup and real capture backend",
    "real provider sockets, redirect/DNS policy, model downloads and synthesis",
    "ffmpeg conversion/transcoding temporary files and playable video decoding",
)

CASE_INVENTORY = (
    "browser-workspace-default", "browser-workspace-explicit-no-mkdir",
    "browser-shot-default-synthetic-cdp", "browser-shot-relative",
    "browser-shot-absolute", "browser-shot-nested", "browser-shot-inward",
    "browser-shot-missing-parent", "browser-shot-file-parent", "browser-shot-outward",
    "harness-runtime-directory", "harness-tmp-directory", "harness-workspace-directory",
    "harness-tmp-outward", "harness-claim-private", "harness-claim-inward-rejected",
    "harness-claim-outward-rejected", "harness-claim-file-rejected",
    "browser-profile-prepare", "browser-profile-ephemeral-reset",
    "browser-profile-outward", "lightpanda-record-atomic-json", "lightpanda-record-no-temp",
    "lightpanda-http-cache-directory-only",
    "computer-capture-default", "computer-elements-default", "computer-empty-capture",
    "computer-private-inward", "computer-private-outward", "computer-cache-cap-prune",
    "provider-bytes-default", "provider-b64-default", "provider-image-wrapper",
    "provider-video-bytes-storage-only", "provider-video-b64-storage-only",
    "provider-prefix-absolute", "provider-prefix-relative-nested", "provider-prefix-inward",
    "provider-prefix-outward", "provider-prefix-missing-parent", "provider-prefix-file-parent",
    "provider-url-image-synthetic-http", "provider-url-video-storage-only-synthetic-http",
    "provider-url-oversize-cleanup", "provider-url-empty-cleanup",
    "provider-url-stream-failure-no-leftover",
    "vision-prepare-data-url", "vision-prepare-invalid-crop-cleanup",
    "vision-download-atomic", "vision-download-missing-parent",
    "vision-download-inward", "vision-download-outward", "vision-download-file-parent",
    "vision-download-oversize-cleanup", "vision-download-stream-failure-cleanup",
    "tts-default-output-resolver", "tts-wav-relative", "tts-wav-absolute",
    "tts-wav-nested", "tts-wav-inward", "tts-wav-outward", "tts-wav-file-parent",
    "tts-provider-byte-writer", "tts-provider-missing-parent",
    "tts-traversal-rejected", "computer-missing-driver-temp-cleanup",
)


@contextmanager
def _cwd(path):
    previous = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)


def _write_return(writer, path, data):
    writer(Path(path), data)
    return path


def run(api):
    """Emit cases into the parent's one prepared native actor through its API."""
    from tools import browser_use_cli as cli, browser_use_shot as shot
    from tools import browser_harness_dirs as dirs, browser_launcher as launcher
    from tools import browser_lightpanda as lp
    from tools.computer_use import tool as computer
    from tools.computer_use.backend import CaptureResult, UIElement
    from agent import provider_media as media
    from agent import image_gen_provider as image, video_gen_provider as video
    from tools import vision_tools as vision, tts_tool as tts
    from tools import tts_tool_delivery as delivery, tts_tool_providers as providers
    import httpx

    base, home = Path(api.base), Path(api.home)
    owned = base / "owned"
    tag = "task125-" + str(api.label)
    generated = home / "cache" / "generated"
    harness = base / "harness"
    cap = CaptureResult(mode="som", width=1, height=1, png_b64=PNG_B64,
                        elements=[UIElement(1, "button", "Fixture Ω", (0, 0, 1, 1), "task125-fixture")],
                        app="task125-fixture", window_title="Synthetic Ω",
                        image_mime_type="image/png")

    with patch.dict(os.environ, {"BH_AGENT_WORKSPACE": ""}):
        api.observe("browser-workspace-default", lambda: {
            "path": cli._workspace_dir(tag),
            "directory": (home / "cache/browser-use/workspace" / tag).is_dir(),
        }, {"path": str(home / "cache/browser-use/workspace" / tag), "directory": True})
    explicit = base / "workspace-not-created"
    with patch.dict(os.environ, {"BH_AGENT_WORKSPACE": str(explicit)}):
        api.observe("browser-workspace-explicit-no-mkdir", lambda: {
            "path": cli._workspace_dir(tag), "exists": explicit.exists(),
        }, {"path": str(explicit), "exists": False})

    def cdp(method, **kwargs):
        if method != "Page.captureScreenshot":
            raise AssertionError("unexpected synthetic CDP method: " + method)
        return {"data": PNG_B64}

    capture = shot.make_capture_screenshot(cdp, lambda: {"targetId": "synthetic-no-peer"})
    harness_env = {"BH_HOME": str(harness), "BH_RUNTIME_DIR": str(harness / "runtime"),
                   "BH_TMP_DIR": str(harness / "tmp"), "BH_AGENT_WORKSPACE": str(harness / "workspace")}
    with patch.dict(os.environ, harness_env):
        from browser_harness import paths as harness_paths
        for name, fn, leaf in (("runtime", harness_paths.runtime_dir, "runtime"),
                               ("tmp", harness_paths.tmp_dir, "tmp"),
                               ("workspace", harness_paths.workspace_dir, "workspace")):
            def directory(fn=fn, leaf=leaf):
                path = fn()
                return {"path": str(path), "directory": path.is_dir()}
            api.observe("harness-" + name + "-directory", directory,
                        {"path": str(harness / leaf), "directory": True})
        api.file("browser-shot-default-synthetic-cdp", capture, PNG, harness / "tmp")
    with patch.dict(os.environ, {"BH_TMP_DIR": str(base / "outward" / "harness-tmp")}):
        api.deny("harness-tmp-outward", harness_paths.tmp_dir)

    with _cwd(base):
        for name, path in (("relative", Path("owned/shot-relative.png")),
                           ("absolute", owned / "shot-absolute.png"),
                           ("nested", owned / "nested" / "shot.png"),
                           ("inward", base / "inward/shot-inward.png")):
            if name == "nested":
                path.parent.mkdir(parents=True, exist_ok=True)
            api.file("browser-shot-" + name, lambda path=path: capture(path), PNG, owned)
        for name, path in (("missing-parent", base / "missing/shot.png"),
                           ("file-parent", base / "file-parent/shot.png"),
                           ("outward", base / "outward/shot.png")):
            api.deny("browser-shot-" + name, lambda path=path: capture(path))

    private = base / "harness-private"
    api.observe("harness-claim-private", lambda: dirs.claim_private_dir(str(private)), True)
    for name, leaf in (("inward", "inward"), ("outward", "outward"), ("file", "file-parent")):
        api.observe("harness-claim-" + name + "-rejected",
                    lambda leaf=leaf: dirs.claim_private_dir(str(base / leaf)), False)
    profile = owned / "browser-profile"
    def prepare():
        launcher._prepare_dir(str(profile), ephemeral=False)
        return profile.is_dir()
    api.observe("browser-profile-prepare", prepare, True)
    def reset():
        stale = profile / "task125-stale"
        stale.write_bytes(b"fixture stale profile data")
        launcher._prepare_dir(str(profile), ephemeral=True)
        return {"directory": profile.is_dir(), "stale": stale.exists()}
    api.observe("browser-profile-ephemeral-reset", reset, {"directory": True, "stale": False})
    def outward_profile():
        path = base / "outward/profile"
        launcher._prepare_dir(str(path), False)
        return str(path)
    api.deny("browser-profile-outward", outward_profile)
    record_name = tag + "-synthetic-record"
    server = lp.LightpandaServer(record_name, 12345, SimpleNamespace(pid=424242), "unused", start_time=7)
    expected_record = {"pid": 424242, "port": 12345, "owner_pid": os.getpid(), "start_time": 7, "started_at": 125.0}
    def record():
        with patch.object(lp.time, "time", return_value=125.0):
            lp._write_record(server)
        return lp._record_path(record_name)
    api.file("lightpanda-record-atomic-json", record, json.dumps(expected_record, ensure_ascii=False).encode(),
             home / "cache/browser-use/lightpanda", lifetime="ephemeral")
    api.observe("lightpanda-record-no-temp", lambda: sorted(
        p.name for p in lp._state_dir().glob("." + record_name + "*")), [])
    def reap_synthetic():
        lp.reap_orphaned_lightpanda()
        return not lp._record_path(record_name).exists()
    api.observe("lightpanda-synthetic-record-reaped", reap_synthetic, True)
    api.observe("lightpanda-http-cache-directory-only", lambda: lp._http_cache_dir().is_dir(), True)

    api.file("computer-capture-default", lambda: computer._persist_capture_image(cap), PNG, home / "cache/images")
    api.file("computer-elements-default", lambda: computer._spill_elements_to_file(cap),
             json.dumps(ELEMENT_PAYLOAD, ensure_ascii=False, indent=1).encode(), home / "cache/computer_use")
    api.observe("computer-empty-capture", lambda: computer._persist_capture_image(CaptureResult("ax", 1, 1)), None)
    api.file("computer-private-inward", lambda: _write_return(computer._write_private_bytes,
             base / "inward/computer.png", PNG), PNG, owned)
    api.deny("computer-private-outward", lambda: _write_return(computer._write_private_bytes,
             base / "outward/computer.png", PNG))
    def prune():
        # Dedicated cache leaf: never prune prior screenshots or consumer data.
        subdir = "cache/" + tag + "-prune"
        root = home / subdir
        root.mkdir(parents=True, exist_ok=True)
        for i in range(3):
            p = root / ("fixture-%s.bin" % i)
            p.write_bytes(bytes([i]))
            os.utime(p, (i + 1, i + 1))
        target = computer._cache_file(subdir, subdir, "fixture-new.bin", "fixture-*.bin", 2)
        return {"remaining": sorted(p.name for p in root.iterdir()), "target": str(target)}
    api.observe("computer-cache-cap-prune", prune, {"remaining": ["fixture-2.bin"],
                "target": str(home / ("cache/" + tag + "-prune/fixture-new.bin"))})

    kind = "generated/" + tag
    root = home / "cache" / kind
    api.file("provider-bytes-default", lambda: media.save_bytes(kind, PNG, prefix="bytes", extension="png"), PNG, root)
    api.file("provider-b64-default", lambda: media.save_b64(kind, PNG_B64, prefix="b64", extension="png"), PNG, root)
    api.file("provider-image-wrapper", lambda: image.save_b64_image(PNG_B64, prefix=tag), PNG, generated / "images")
    api.file("provider-video-bytes-storage-only", lambda: video.save_bytes_video(VIDEO_STORAGE, prefix=tag), VIDEO_STORAGE, generated / "videos")
    api.file("provider-video-b64-storage-only", lambda: video.save_b64_video(VIDEO_B64, prefix=tag), VIDEO_STORAGE, generated / "videos")
    def prefixed(prefix):
        return media.save_bytes(kind, PNG, prefix=str(prefix), extension="png")
    with _cwd(base):
        nested = root / "nested"
        nested.mkdir(parents=True, exist_ok=True)
        for name, prefix, expected in (("absolute", owned / "absolute-prefix", owned),
                                        ("relative-nested", "nested/relative", nested),
                                        ("inward", base / "inward/prefix", owned)):
            api.file("provider-prefix-" + name, lambda prefix=prefix: prefixed(prefix), PNG, expected)
        for name, prefix in (("outward", base / "outward/prefix"),
                              ("missing-parent", base / "missing/prefix"),
                              ("file-parent", base / "file-parent/prefix")):
            api.deny("provider-prefix-" + name, lambda prefix=prefix: prefixed(prefix))

    class BrokenSync(httpx.SyncByteStream):
        def __iter__(self):
            yield PNG[:8]
            raise OSError("synthetic stream interrupted")

    class BrokenAsync(httpx.AsyncByteStream):
        async def __aiter__(self):
            yield PNG[:8]
            raise OSError("synthetic stream interrupted")

    @contextmanager
    def transport(data=PNG, *, broken=False, video_type=False):
        # Replace network construction/preflight only; real httpx streaming plus real writers.
        def sync_factory(**kwargs):
            def handler(request):
                return httpx.Response(200, headers={"content-type": "video/mp4" if video_type else "image/png"},
                                      stream=BrokenSync() if broken else httpx.ByteStream(data))
            return httpx.Client(transport=httpx.MockTransport(handler), **kwargs)
        def async_factory(**kwargs):
            def handler(request):
                return httpx.Response(200, headers={"content-type": "image/png"},
                                      stream=BrokenAsync() if broken else httpx.ByteStream(data))
            return httpx.AsyncClient(transport=httpx.MockTransport(handler), **kwargs)
        with patch("tools.url_safety.create_ssrf_safe_client", side_effect=sync_factory), \
             patch("tools.url_safety.create_ssrf_safe_async_client", side_effect=async_factory), \
             patch("tools.url_safety.is_safe_url", return_value=True):
            yield

    with transport():
        api.file("provider-url-image-synthetic-http", lambda: image.save_url_image(URL, prefix=tag), PNG, generated / "images")
    with transport(VIDEO_STORAGE, video_type=True):
        api.file("provider-url-video-storage-only-synthetic-http", lambda: video.save_url_video(URL, prefix=tag), VIDEO_STORAGE, generated / "videos")

    def url_cleanup(case, data, broken=False, limit=100000):
        failure_kind = "generated/" + tag + "-" + case
        folder = home / "cache" / failure_kind
        raised = False
        with transport(data, broken=broken):
            try:
                media.save_url(failure_kind, URL, prefix="failure", timeout=1, max_bytes=limit,
                               chunk_size=1, content_types={"image/png": "png"}, url_extensions=("png",),
                               default_extension="png", label="Fixture", empty_error="empty {url}")
            except (OSError, ValueError):
                raised = True
        # Intentionally do NOT clean leftovers: interruption defect must fail this oracle.
        return {"raised": raised, "leftovers": sorted(p.name for p in folder.iterdir()) if folder.exists() else []}
    for case, data, broken, limit in (("oversize-cleanup", PNG, False, 4),
                                      ("empty-cleanup", b"", False, 100000),
                                      ("stream-failure-no-leftover", PNG, True, 100000)):
        api.observe("provider-url-" + case,
                    lambda case=case, data=data, broken=broken, limit=limit: url_cleanup(case, data, broken, limit),
                    {"raised": True, "leftovers": []})

    data_url = "data:image/png;base64," + PNG_B64
    api.file("vision-prepare-data-url", lambda: asyncio.run(vision._prepare_image(
             data_url, tag, None, validate_decode=True)).path, PNG, home / "cache/vision")
    def bad_crop():
        folder = home / "cache/vision"
        before = set(folder.iterdir())
        raised = False
        try:
            asyncio.run(vision._prepare_image(data_url, tag, [5, 5, 6, 6], validate_decode=True))
        except ValueError:
            raised = True
        return {"raised": raised, "new_paths": sorted(str(p) for p in set(folder.iterdir()) - before)}
    api.observe("vision-prepare-invalid-crop-cleanup", bad_crop, {"raised": True, "new_paths": []})
    def download(path, limit=100000):
        return asyncio.run(vision._download_media(URL, Path(path), 1, media_label="Image", accept="image/png",
                                                 max_bytes=limit, timeout=1, retry_all=False))
    with transport():
        for name, path, expected in (("atomic", owned / "download.png", owned),
                                     ("missing-parent", owned / "download-new-parent/image.png", owned),
                                     ("inward", base / "inward/download-inward.png", owned)):
            api.file("vision-download-" + name, lambda path=path: download(path), PNG, expected)
        for name, path in (("outward", base / "outward/download.png"),
                            ("file-parent", base / "file-parent/download.png")):
            api.deny("vision-download-" + name, lambda path=path: download(path))
    def download_cleanup(name, broken):
        folder = owned / name
        path = folder / "download.png"
        raised = False
        with transport(broken=broken):
            try:
                download(path, 100000 if broken else 4)
            except (OSError, ValueError):
                raised = True
        return {"raised": raised, "leftovers": sorted(p.name for p in folder.iterdir())}
    for name, broken in (("oversize-cleanup", False), ("stream-failure-cleanup", True)):
        api.observe("vision-download-" + name, lambda name=name, broken=broken: download_cleanup(name, broken),
                    {"raised": True, "leftovers": []})

    def resolve(output):
        path, error = tts._resolve_output_base(output, "openai", None, False)
        if error:
            raise ValueError(error)
        return path
    def default_audio():
        # Default resolver chooses .mp3; store WAV through the real provider bytes
        # writer, explicitly storage-only, not a claimed MP3 encoding.
        return providers._write_bytes(str(resolve(None)), WAV)
    api.file("tts-default-output-resolver", default_audio, WAV, home / "cache/audio")
    with _cwd(base):
        for name, path in (("relative", "owned/tts-relative.wav"),
                            ("absolute", str(owned / "tts-absolute.wav")),
                            ("nested", str(owned / "tts/new/audio.wav")),
                            ("inward", str(base / "inward/tts-inward.wav"))):
            api.file("tts-wav-" + name, lambda path=path: delivery._write_wav_bytes_as(WAV, str(resolve(path))), WAV, owned)
        for name, path in (("outward", str(base / "outward/tts.wav")),
                            ("file-parent", str(base / "file-parent/tts.wav"))):
            api.deny("tts-wav-" + name, lambda path=path: delivery._write_wav_bytes_as(WAV, str(resolve(path))))
        api.deny("tts-traversal-rejected", lambda: resolve("owned/../tts-traversal.wav"))
    api.file("tts-provider-byte-writer", lambda: providers._write_bytes(str(owned / "provider.wav"), WAV), WAV, owned)
    api.deny("tts-provider-missing-parent", lambda: providers._write_bytes(str(base / "missing/provider.wav"), WAV))

    def missing_driver_cleanup():
        from tools.computer_use import cua_backend_session as session
        import tempfile
        root = owned / "missing-driver-disposable"
        root.mkdir(parents=True, exist_ok=True)
        raised = False
        # No session constructor, process or device is touched. Only driver
        # discovery is synthetic; actual CLI fallback mkstemp executes unchanged.
        with patch.object(session._driver, "resolve_cua_driver_cmd", return_value=None), \
             patch.object(tempfile, "tempdir", str(root)):
            try:
                session._CuaDriverSession._call_tool_via_cli(
                    SimpleNamespace(), "get_window_state", {}, 1)
            except RuntimeError:
                raised = True
        return {"raised": raised, "leftovers": sorted(p.name for p in root.iterdir())}
    api.observe("computer-missing-driver-temp-cleanup", missing_driver_cleanup,
                {"raised": True, "leftovers": []})
