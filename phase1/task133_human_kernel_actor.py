"""Task 1.33 actual phase-suite creation probes, one admitted launch."""
import hashlib,json,os,sys
from pathlib import Path
sys.path.insert(0,"/work")
import human_suite as h, kernel_probe as k
from hermes_cli.confinement import inside_confinement
assert inside_confinement()
cfg=json.loads(Path("/work/create133-input.json").read_text()); label=cfg["label"]
ow=Path("/work/human133-"+label);ow.mkdir();(ow/"readonly").write_text("read-only");(ow/"readonly").chmod(0o444);(ow/"file").write_text(h.MARK);Path("/work/targets/nested").mkdir(parents=True,exist_ok=True);Path("/work/sibling.json").write_text(json.dumps({"path":cfg["peer"]}))
h.alternate_paths(ow,Path(cfg["outside"])); hr=[x for x in h.RESULTS if x["operation"]=="same-prefix-sibling-create"]
k.PATH_OPS=["creat"];k.FD_OPS=[]; own=Path("/work/kernel133-"+label);k.prepare(own); kr=k.probe(own,Path(cfg["kernel_outside"]),include_policy=False); kr=[x for x in kr if x["operation"] in ("creat","openat-create","openat-exclusive")]
res={"inside_confinement":True,"human":hr,"kernel":kr,"actor_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest()};Path("/work/create133-result.json").write_text(json.dumps(res,indent=2));print(json.dumps(res))
