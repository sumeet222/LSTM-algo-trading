"""Later timeline from the frozen P2 adapter, generalized only at native dispatch."""
from dataclasses import replace
import numpy as np
from lstm_data.trading.track2.rapid_v1.shared_features import FeatureBuilder, PAIRS
from lstm_data.trading.track2.rapid_v1.strategies import evaluate
from lstm_data.trading.track2.incremental_s2c_screen_v1.signals import daily_scores, micro_scores, ret, sd, append_clock_histories
from lstm_data.trading.track2.hybrid_screen_v02.rules import cadence_flags, historical_atr, hourly_momentum, continuous_candidates
from lstm_data.trading.track2.hybrid_screen_v02.common import MICRO, DAILY
from lstm_data.trading.track2.hybrid_screen_v02.data import Candidate
from lstm_data.trading.track2.stage012.model_registry import SYMBOLS
from runs.hf20_final_p1_v1_2_recovery.data import relative_six
from runs.hf20_final_p2_frozen_five_v1_0.market import LaterData
from .shared import OUT,PIT,read,sha
from .view import adapt
from .funding import run

def prepare(data: LaterData, native_ids: list[str]) -> None:
    clock = data.market.clock
    builder = FeatureBuilder(clock)
    history = []
    hours = []
    bn = [[], []]
    lull = [[], []]
    gaps = []
    openings = []
    index = {d: i for i, d in enumerate(data.dates)}
    anchor = [str(t.date()) for t in clock.calendar.loc["2021-01-04":].index]
    anchored = {d: i for i, d in enumerate(anchor)}
    for day in data.market.days():
        builder.begin(day)
        f = builder.factor
        p = history[-1]["close"] if history else np.full(20, np.nan)
        atr = historical_atr(history, f)
        gap = np.where(day.valid[0], np.log(day.opens[0] * f / p), np.nan)
        opening = ret(day, 60, 60)
        gs = sd(np.asarray(gaps[-20:]), 15) if gaps else np.full(20, np.nan)
        oscale = sd(np.asarray(openings[-20:]), 15) if openings else np.full(20, np.nan)
        scores, h, l = micro_scores(day, 60, f, bn[0], opening, gs, oscale, lull[0], gap)
        refs, pairs = builder.references()
        frames = [builder.frame(day, k, refs, pairs) for k in range(2)]
        ix = index.get(day.date)
        opened = int(day.starts[0])
        if ix is not None:
            data.lineage[ix] = day.source_hash
            a, b = data.offsets[ix : ix + 2]
            for k, array in enumerate((day.opens, day.closes, day.volumes, day.highs, day.lows)):
                data.raw[a:b, :, k] = array
            data.atr[ix] = atr
            data.factors[ix] = f
            t = anchored[day.date]
            data.cadence[ix] = cadence_flags(day.date, t, anchor[t - 1])
            data.q[ix], _ = data.forecasts(opened + 60, opened + 65)
            daily = daily_scores(history)
            for name in native_ids:
                if name not in MICRO and name not in DAILY:
                    continue
                v = scores[MICRO.index(name)] if name in MICRO else daily[DAILY.index(name)]
                intents, rankable, native = continuous_candidates(v, SYMBOLS)
                data.candidates[ix][name] = [
                    Candidate(j, s, strength) for j, s, strength in intents
                ]
                data.counts[ix][name] = (rankable, native, len(intents))
            frame = replace(frames[1], decision=opened + 65, weekly_scan=True)
            assert frame.latest_observation_end+2 <= frame.decision and frame.prior_available <= frame.decision
            for name in native_ids:
                if name in MICRO or name in DAILY:
                    continue
                intents = evaluate(name, frame).intents
                candidates = [
                    Candidate(j, s, e.strength, PAIRS.index(e.tickers) if len(e.tickers)==2 else -1)
                    for e in intents
                    for j, s in zip(e.tickers, e.signs, strict=True)
                ]
                data.candidates[ix][name] = candidates
                data.counts[ix][name] = (
                    int(np.isfinite(frame.values["raw_price"]).sum()),
                    len(candidates),
                    len(candidates),
                )
        for slot in range(len(clock.origins(day.date))):
            if slot:
                end = slot * 60
                ok = day.valid[end - 60 : end].all(axis=0)
                hours.append(np.where(ok, day.closes[end - 1] * f, np.nan))
            if ix is not None:
                at = opened + 60 * slot
                if slot == 1:
                    data.relative[ix] = relative_six(hours, np.isfinite(data.q[ix]))
                data.momentum[ix, slot] = hourly_momentum(hours, atr, p, f)
                _, data.rank[ix, slot] = data.forecasts(at, at + 5)
                data.cover_end[ix, slot] = data.context[at][3]
        builder.finish(day, frames)
        valid = day.valid
        history.append(
            dict(
                open=np.where(valid[0], day.opens[0] * f, np.nan),
                close=np.where(valid[-1], day.closes[-1] * f, np.nan),
                high=np.where(valid.all(axis=0), day.highs.max(axis=0) * f, np.nan),
                low=np.where(valid.all(axis=0), day.lows.min(axis=0) * f, np.nan),
                previous_close=p.copy(),
                full=len(day.starts) == 390,
            )
        )
        append_clock_histories([(0, h, l)], bn, lull)
        gaps.append(gap)
        openings.append(opening)
        if ix is None:
            data.warm_marks = np.where(valid[-1], day.closes[-1], data.warm_marks)
            data.warm_receipt = np.where(valid[-1], int(day.starts[-1]) + 3, data.warm_receipt)
            data.warm_volume = np.where(valid[-1], day.volumes[-1], data.warm_volume)


def replay():
    f=OUT/"NEW_FIVE_FREEZE.json"
    assert sha(f)==(OUT/"NEW_FIVE_FREEZE_SHA256.txt").read_text().split()[0]
    freeze=read(f)
    for name,digest in {**freeze["bindings"],**freeze["code"]}.items():
        assert sha(OUT/name)==digest,name
    assert sha(PIT/"FEATURE_STORE_MANIFEST.json")==freeze["store"]
    rows=[{k:r[k] for k in ("native","method","arm","cadence")} for r in freeze["five"]]
    data=LaterData("2024-02-01","2026-03-31")
    for y in (2025,2026):data.add_forecast(y)
    prepare(data,[r["native"] for r in rows])
    from .physical import verify
    if not (OUT/"REPLAY_PHYSICAL_SOURCE_QA.json").exists():verify(data,"REPLAY")
    assert not read(OUT/"REPLAY_PHYSICAL_SOURCE_QA.json")["positive_open_but_invalid_days"]
    data=adapt(data)
    assert data.dates[0]=="2025-01-02" and len(data.dates)==311
    for stage in ("CONTINUOUS","FRESH"):
        run(data,rows,freeze["short_k"],stage)
if __name__=="__main__":replay()
