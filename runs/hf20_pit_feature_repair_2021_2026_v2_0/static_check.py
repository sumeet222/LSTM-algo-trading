"""Run the repository's Pylance basic profile in bounded batches with portable paths."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from .contract import OUT,CODE


def check(dist: Path):
    root=Path.cwd()
    names=subprocess.check_output(["git","ls-files","--cached","--others","--exclude-standard","-z","*.py"],text=True).strip("\0").split("\0")
    files=sorted(set(names)|{str(p.relative_to(root)) for p in CODE.resolve().glob("*.py")})
    diagnostics=[];summaries=[]
    with tempfile.TemporaryDirectory() as tmp:
        folder=Path(tmp)
        for i in range(0,len(files),100):
            group=files[i:i+100]
            cfg=dict(include=[os.path.relpath(root/p,folder) for p in group],typeCheckingMode="basic",pythonVersion=f"{sys.version_info.major}.{sys.version_info.minor}",
                venvPath=str(root),venv=".venv",extraPaths=[str(root/"src")],stubPath=str(dist/"bundled/stubs"),typeshedPath=str(dist/"typeshed-fallback"),
                executionEnvironments=[dict(root=str(root),extraPaths=[str(root/"src")])])
            config=folder/"pyright.json";config.write_text(json.dumps(cfg))
            proc=subprocess.run([".venv/bin/pyright","--project",str(config),"--outputjson"],capture_output=True,text=True)
            result=json.loads(proc.stdout)
            summaries.append(result["summary"])
            for issue in result["generalDiagnostics"]:
                issue["file"]=str(Path(issue["file"]).relative_to(root));diagnostics.append(issue)
    (OUT/"STATIC_QA.json").write_text(json.dumps(dict(files=len(files),batches=summaries,diagnostics=diagnostics,
        owned_errors=sum(str(CODE.relative_to(root)) in v["file"] and v["severity"]=="error" for v in diagnostics)),indent=2))


if __name__=="__main__":
    check(Path(sys.argv[1]).resolve())
