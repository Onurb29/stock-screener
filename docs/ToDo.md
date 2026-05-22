
1. Add tests next
    - tests/test_indicators.py
    - tests/test_signal_score.py
    - tests/test_report_builder.py

    The first tests should protect exactly what just caused pain:
    - macd_bullish_cross fires only once
    - new_breakout_20d fires only on the transition day
    - strong_relative_strength_turn_positive fires only when crossing above threshold
    - report_builder returns expected table keys
    - signal_score creates technical_score, risk_level, what_matters, why, watch_next

    That will prevent future Codex or human edits from silently breaking your logic.

2. add a date filter filter: (done)
    - Last 30 days
    - Last 90 days
    - ALL

3. Add event_type / event_reason in report_builder.py or a new technical_events.py

4. Add basic pytest tests for indicator event flags

5. Bigger next step

- Now you’re ready for a small daily report generator.
- Not full AI yet. First create a plain Python report string from the machine diagnosis:

    "DEFI.NE is showing a strong bullish breakout setup with moderate risk.
    Volume is 3.79x normal, classified as a major volume spike.
    The move is supported by bullish pressure, but 20-day relative strength remains negative at -2.72%.
    Watch for continuation above the breakout level or failure back into the previous range."

5. Stabilize → test → document → then add AI reporter