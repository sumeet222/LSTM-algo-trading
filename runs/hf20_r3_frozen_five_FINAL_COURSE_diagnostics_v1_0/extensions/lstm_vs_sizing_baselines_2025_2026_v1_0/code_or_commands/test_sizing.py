"""Bounded receipt, counterfactual-book and source-clock tests."""
from authority import *
import unittest
from risk_tape import estimate,history_window
from runs.hf20_final_p1_v1_2_recovery.engine import distance
class SizingTests(unittest.TestCase):
    def test_strict_maturity(self):
        t=np.arange(100);a=t+4;s=np.repeat("10:30",100)
        w=history_window(t,a,s,"10:30",80);self.assertEqual((len(w),int(w[-1])),(60,75))
    def test_finite_support(self):
        s=np.full((60,2),np.nan);s[:39]=.03;s[59,1]=.06;v=estimate(s)
        self.assertTrue(np.isnan(v["rolling"][0]));self.assertEqual(v["rolling"][1],.03)
        self.assertGreater(v["ewma"][1],.03)
    def test_funded_arm_identity(self):
        s=pd.read_csv(X/"ACCOUNT_PERIOD_SCORECARD.csv")
        self.assertEqual(len(s),80);self.assertEqual(s.book_id.nunique(),40)
        self.assertTrue((s[s.period.isin(["LATER","Q1_FRESH"])].start_NAV==100000).all())
    def test_source_masks(self):
        r=pd.read_parquet(E/"risk_tape.parquet");self.assertEqual(len(r),6220)
        self.assertTrue((r.latest_endpoint_receipt<r.decision).all())
        self.assertTrue(r.EQUAL.dropna().eq(1).all())
        self.assertTrue(r.COMMON_S2C_ADMISSIBLE.equals(r.FOUR_WAY_COMMON_SUPPORT))
        self.assertTrue(r[r.S2C_RISK.isna()][list(ARMS)].isna().all().all())
        self.assertTrue(r[r.date=="2026-01-02"].earliest_origin.max()<r[r.date=="2025-12-31"].origin.max())
    def test_saved_order_digests(self):
        self.assertEqual(sha(SRC/"NEW_FIVE_FREEZE.json"),read(E/"G0.json")["freeze"])
        for design in ("CONTINUOUS","FRESH"):
            proof=read(T/"event_evidence"/f"{design}_parity.json")["proof"]
            for y,v in proof.items():self.assertEqual(v["order_digest"],read(SRC/f"{design}_{y}_YEAR.json")["qa"]["order_digest"])
    def test_B_rank_independence(self):
        for policy in five:
            for sign in [-1,1]:
                def evaluate(rank):
                    return distance(sign,2.,.3,100.,101.,rank,"B",policy["long_k"],policy["short_k"])
                self.assertEqual(evaluate(-1.),evaluate(np.nan));self.assertEqual(evaluate(1.),evaluate(-1.))
    def test_q1_carry(self):
        s=pd.read_csv(X/"ACCOUNT_PERIOD_SCORECARD.csv").pivot(index=["policy","sizing"],columns="period",values="net_USD")
        np.testing.assert_allclose(s.LATER,s["2025"]+s.Q1_CARRIED,atol=1e-7)
    def test_sparse_reference(self):
        s=pd.read_csv(X/"ACCOUNT_PERIOD_SCORECARD.csv")
        self.assertTrue(s[(s.policy==IDS[0])&(s.period=="Q1_FRESH")].annualized_Sharpe.isna().all())
    def test_matched_daily(self):
        r=pd.read_parquet(E/"PAIRED_CALENDAR_RETURNS.parquet")
        self.assertFalse(r.duplicated(["date","policy","control","period"]).any())
        self.assertEqual(len(r[r.period=="LATER"]),311*15)
        np.testing.assert_allclose(r.S2C_return-r.control_return,r.paired_difference)
if __name__=="__main__":unittest.main(verbosity=2)
