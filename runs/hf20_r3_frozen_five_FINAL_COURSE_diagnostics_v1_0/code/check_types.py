"""Check the current bundle or the entire repository under its installed Pylance profile."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[3]
CODE=Path(__file__).resolve().parent
def run(whole):
    dist=next((Path.home()/".vscode/extensions").glob("ms-python.vscode-pylance-*/dist"))
    files=set(p.relative_to(ROOT).as_posix() for p in CODE.glob("*.py"))
    if whole:
        files.update(subprocess.check_output(["git","ls-files","--cached","--others","--exclude-standard","-z","*.py"],text=True).strip("\0").split("\0"))
    names=sorted(files)
    findings=[]
    summaries=[]
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(0,len(names),100):
            cfg=dict(include=[os.path.relpath(ROOT/p,tmp) for p in names[i:i+100]],typeCheckingMode="basic",pythonVersion=f"{sys.version_info.major}.{sys.version_info.minor}",venvPath=str(ROOT),venv=".venv",extraPaths=[str(ROOT/"src")],stubPath=str(dist/"bundled/stubs"),typeshedPath=str(dist/"typeshed-fallback"),executionEnvironments=[dict(root=str(ROOT),extraPaths=[str(ROOT/"src")])])
            path=Path(tmp)/"config.json";path.write_text(json.dumps(cfg))
            res=subprocess.run([".venv/bin/pyright","--project",str(path),"--outputjson"],text=True,capture_output=True)
            report=json.loads(res.stdout);summaries.append(report["summary"])
            for issue in report["generalDiagnostics"]:
                issue["file"]=str(Path(issue["file"]).relative_to(ROOT));findings.append(issue)
    errors=[v for v in findings if v["severity"]=="error"]
    result=dict(files=len(names),summaries=summaries,errors=len(errors),owned_errors=sum(str(CODE.relative_to(ROOT)) in v["file"] for v in errors),diagnostics=findings)
    (CODE.parent/("STATIC_QA.json" if whole else "STATIC_LOCAL.json")).write_text(json.dumps(result,indent=2)+"\n")
    print(result["files"],result["errors"],result["owned_errors"])
if __name__=="__main__":
    parser=argparse.ArgumentParser();parser.add_argument("--whole",action="store_true");run(parser.parse_args().whole)
