# Actual gates and reference parity

|Gate|Actual status|
|---|---|
|G0|PASS_FROZEN_ORIGINAL_AND_CONTROL_CONTRACT| 
|G1|PASS_UNITS_SOURCE_CONTROL_AND_ARCHIVED_S2C_PARITY| 
|G2|NOT_REACHED| 
|G3|NOT_REACHED| 
|G4|NOT_REACHED| 

Original216 S2-C references, frozen native signals, physical money/stop kernel and neural C exit ranks remain unchanged. Only current input q is replaced inside a context restored after each arm. Three classical source-only ticker reviews remain held; no exact four-arm causal claim is made for mismatched inputs. Held historical IDs are not zero-return books.

Bounded S2-C parity compares stored daily money and stored pilot order digest plus the authenticated unmodified original-kernel stop-state replay. The archived receipt did not persist a bounded stop-state snapshot; the source-verified old-kernel replay supplies that additional witness, not a falsely claimed saved stop digest.

Exact source/financial/restart/test/resource details in RESOURCE_AND_INTEGRITY.json and CONTROL_SOURCE_QA.json. Any local hypothetical C locked-level counter is withheld; allocation-bound fresh240m exposure/per-lot/bin net remains unavailable. No Stage6/NBBO/locate certification.

## Blocker
{
  "type": "AssertionError",
  "message": "RESTART_EXACT_STATE_PARITY",
  "traceback": "Traceback (most recent call last):\n  File \"/Users/pradeepgupta/Desktop/Quant /Projects/LSTM/src/lstm_data/trading/track2/hybrid_sizing_v01/cli.py\", line 142, in execute\n    qa['G2_pilot']=pilot(data,provider,run);qa['G2']='PASS_36_PATH_SOURCE_PILOT_RESOURCE_RESTART'\n                   ~~~~~^^^^^^^^^^^^^^^^^^^\n  File \"/Users/pradeepgupta/Desktop/Quant /Projects/LSTM/src/lstm_data/trading/track2/hybrid_sizing_v01/cli.py\", line 96, in pilot\n    ra=aa.run_days(boundary,restart_check=True);rb=bb.run_days(boundary)\n  File \"/Users/pradeepgupta/Desktop/Quant /Projects/LSTM/src/lstm_data/trading/track2/hybrid_sizing_v01/engine.py\", line 30, in run_days\n    result=super().run_days(indices,restart_check)\n  File \"/Users/pradeepgupta/Desktop/Quant /Projects/LSTM/src/lstm_data/trading/track2/hybrid_screen_v02/engine.py\", line 747, in run_days\n    assert self.state_bytes() == payload, \"RESTART_EXACT_STATE_PARITY\"\n           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^\nAssertionError: RESTART_EXACT_STATE_PARITY\n"
}
