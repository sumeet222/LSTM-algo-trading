"""Verify a published addendum or reconstruct one in an isolated copy of the project."""
import os,subprocess,tempfile,shutil
from authority import *
def run():
    code=X/"code_or_commands";env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1")
    def call(name,*args,log=None):
        cmd=[sys.executable,"-B",str(code/(name+".py")),*args]
        if log:
            with (E/log).open("w") as f:subprocess.run(cmd,env=env,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,check=True)
        else:subprocess.run(cmd,env=env,cwd=ROOT,check=True)
    if len(sys.argv)!=2 or sys.argv[1] not in ("verify","build"):raise SystemExit("Use run.py verify or run.py build")
    if sys.argv[1]=="verify" or (X/"OUTPUT_HASHES_SHA256.txt").is_file():
        call("seal","--verify");return
    (X/"figures").mkdir(exist_ok=True);E.mkdir(exist_ok=True)
    for fname,new in (("README_START_HERE.md","parent_readme_original.md"),("OUTPUT_MANIFEST.json","parent_manifest_original.json")):
        if not (E/new).exists():shutil.copyfile(PARENT/fname,E/new)
    if (E/"G1.json").exists():
        raise SystemExit("For a clean build, use another isolated copy of the sealed original parent and this code.")
    with tempfile.TemporaryDirectory(prefix="hf20_baseline_figures_") as temp:
        env["MPLCONFIGDIR"]=temp
        for name,log in [("authority","intake"),("risk_tape","risk"),("funding","funding"),("analysis","analysis"),("figures","figures"),("publish","publish"),("test_sizing","tests")]:call(name,log=log+".log")
        with (E/"frozen_tests.log").open("w") as f:
            subprocess.run([sys.executable,"-B","-m","pytest","-p","no:cacheprovider","-q","tests/hybrid_sizing_v01","tests/hybrid_screen_v02",str(SRC/"test_reselection.py"),str(PIT/"test_repair.py"),"runs/hf20_final_p1_v1_2_recovery/test_policy.py"],check=True,cwd=ROOT,env=env,stdout=f,stderr=subprocess.STDOUT)
        call("static_check");call("static_check","--whole");call("seal")
if __name__=="__main__":run()
