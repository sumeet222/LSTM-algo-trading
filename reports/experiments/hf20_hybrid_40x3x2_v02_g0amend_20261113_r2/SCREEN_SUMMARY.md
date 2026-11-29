# FULL_RUN_HOLD — amended G0 passed, dependent technical gate failed

{
  "type": "AttributeError",
  "message": "'datetime.date' object has no attribute 'startswith'",
  "traceback": "Traceback (most recent call last):\n  File \"/Users/pradeepgupta/Desktop/Quant /Projects/LSTM/src/lstm_data/trading/track2/hybrid_screen_v02/cli.py\", line 92, in execute\n    qa[\"source_fixtures\"] = source_fixtures(data)\n                            ~~~~~~~~~~~~~~~^^^^^^\n  File \"/Users/pradeepgupta/Desktop/Quant /Projects/LSTM/src/lstm_data/trading/track2/hybrid_screen_v02/fixtures.py\", line 141, in verify\n    action = next(a for _, _, kind, a in e.actions if kind == \"EX\" and a.action_type == \"CASH_DIVIDEND\" and a.ex_date and a.ex_date.startswith(\"2024\") and a.payable_date and a.amount is not None)\n  File \"/Users/pradeepgupta/Desktop/Quant /Projects/LSTM/src/lstm_data/trading/track2/hybrid_screen_v02/fixtures.py\", line 141, in <genexpr>\n    action = next(a for _, _, kind, a in e.actions if kind == \"EX\" and a.action_type == \"CASH_DIVIDEND\" and a.ex_date and a.ex_date.startswith(\"2024\") and a.payable_date and a.amount is not None)\n                                                                                                                          ^^^^^^^^^^^^^^^^^^^^\nAttributeError: 'datetime.date' object has no attribute 'startswith'\n"
}

No held lane has a fabricated zero return. G0waiver is not a waiver of this systemic gate. See RESOURCE_AND_INTEGRITY for actual stages/partial economic execution, if any. Prior G0receipts and all original sources remain unchanged.
