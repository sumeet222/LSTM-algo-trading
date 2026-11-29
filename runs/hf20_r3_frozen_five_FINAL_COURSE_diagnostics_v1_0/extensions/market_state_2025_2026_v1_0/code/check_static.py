"""Use the same installed Pylance profile as the parent course diagnostics."""
from pathlib import Path
import sys
from inputs import ROOT

sys.path.insert(0,str(ROOT))
from runs.hf20_r3_frozen_five_FINAL_COURSE_diagnostics_v1_0.code import check_types

if __name__=="__main__":
    check_types.CODE=Path(__file__).resolve().parent
    check_types.run("--whole" in sys.argv)

