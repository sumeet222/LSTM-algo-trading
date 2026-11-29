"""Financial, causal, integrity and handoff checks on the delivered artifact."""
import re
import unittest
from pathlib import Path
from common import *
from mechanisms import require_later,excursions,KEY

class CourseDiagnostics(unittest.TestCase):
    def test_freeze_and_parent_hashes(self):
        self.assertEqual(sha(SRC/"NEW_FIVE_FREEZE.json"),"474961935cd26035840f76a388e451cf7b208ed189681af8342a785731a65b20")
        for n,obj in read(SRC/"BUNDLE_SHA256.json")["files"].items():self.assertEqual(sha(SRC/n),obj["sha256"],n)
    def test_funded_periods(self):
        s=pd.read_csv(T/"FUNDED_ACCOUNT_PERIOD_SCORECARD.csv")
        self.assertEqual(len(s.drop_duplicates(["account_id","period"])),45)
        z=s.pivot(index="account_id",columns="period",values="net_USD")
        np.testing.assert_allclose(z.LATER,z["2025"]+z.Q1_CARRIED,atol=1e-7)
        self.assertTrue(s[s.period.isin(["DEV","LATER","Q1_FRESH"])].start_NAV.eq(100000).all())
    def test_r07_actual_short_support(self):
        s=pd.read_csv(T/"LONG_SHORT_TRADE_STATS.csv");s=s[(s.account_id==IDS[0])&(s.side=="SHORT")].set_index("period")
        self.assertEqual(s.at["LATER","N"],1);self.assertEqual(s.at["Q1_FRESH","N"],0)
        self.assertTrue(np.isnan(s.at["Q1_FRESH","win_rate"]))
    def test_no_development_event_study(self):
        with self.assertRaises(ValueError):require_later(pd.DataFrame({"entry_date":["2024-12-30"],"design":["DEVELOPMENT"]}))
        require_later(pd.read_parquet(L/"LATER_EPISODE_EVENTS.parquet"))
    def test_sign_and_excursion(self):
        a=np.array([[100.],[90.],[110.]])
        v=excursions(a,0,3,0,-1,100.);self.assertAlmostEqual(v[0],-np.log(1.1));self.assertAlmostEqual(v[1],-np.log(.9))
        self.assertAlmostEqual(v[2],np.log(110/90));self.assertEqual(v[3],3)
    def test_censoring(self):
        x=pd.read_csv(L/"ENTRY_RETURNS_1_5_10_20_SESSIONS.csv")
        self.assertEqual(len(x),4140);self.assertFalse(x.duplicated(KEY+["h"]).any())
        self.assertTrue(x[x.status.ne("MATURED")].signed_log.isna().all());self.assertLessEqual(x.target_date.dropna().max(),"2026-03-31")
        ex=pd.read_csv(L/"MINUTE_CLOSE_MAE_MFE.csv");self.assertEqual(set(ex.window),{"actual_held",*[f"entry_plus_{h}" for h in [1,5,10,20]],*[f"post_exit_plus_{h}" for h in [5,10,20]]})
    def test_exact_entries_and_finance(self):
        q=read(OUT/"QA_AND_RECONCILIATION.json");self.assertEqual(q["account_days"],6885);self.assertLess(float(q["Decimal_max_residual"]),1e-8)
        self.assertEqual(q["closed_clock_and_terminal_reason_matches"],3616)
        c=q["actual_later_coverage"];self.assertEqual((c["attempts"],c["first_missing"],c["opened"]),(1028,71,860))
    def test_decision_times(self):
        e=pd.read_parquet(L/"LATER_EPISODE_EVENTS.parquet")
        self.assertTrue((e.origin<=e.entry_decision).all() and (e.entry_decision<e.entry_minute).all())
        np.testing.assert_allclose(e.q,np.clip(e.b/np.maximum(e.magnitude,e.floor),.5,1.5))
        for d in ("CONTINUOUS","FRESH"):
            s=pd.read_parquet(T/"event_evidence"/f"{d}_stops.parquet")
            self.assertTrue((s.mark_received<=s.minute).all())
    def test_matched_forecasts(self):
        f=pd.read_csv(T/"FORECAST_MAGNITUDE_SKILL.csv").set_index("period")
        self.assertEqual(f.at["Development","n"],80260);self.assertEqual(f.at["Later pooled","n"],42675)
        self.assertEqual(read(OLD/"data/forecast_qa.json")["frontier_censored"],80)
    def test_presentation(self):
        figs=read(OUT/"FIGURE_DATA.json");self.assertTrue(30<=len(figs)<=60)
        for f in figs:
            for s in [f["png"],f["svg"],*f["tables"]]:self.assertTrue((OUT/s).is_file(),s)
        self.assertEqual(len(list((STD/"profiles").glob("*.md"))),5)
        self.assertEqual(len(re.findall(r"^## \d+\.",(OUT/"PRESENTATION_STORYBOARD.md").read_text(),re.M)),16)
if __name__=="__main__":unittest.main(verbosity=2)
