"""Write development-only trial summaries before any later financial evaluation."""
import pandas as pd
from .shared import OUT,read
def write():
    screen=pd.read_csv(OUT/"SCREEN_216_ACCOUNT_SCORES.csv")
    variants=pd.read_csv(OUT/"VARIANT_120_ACCOUNT_SCORES.csv")
    ranks=pd.read_csv(OUT/"SCREEN_36_ID_RANKING.csv")
    assert screen.last_date.max()==variants.last_date.max()=="2024-12-31"
    h2=read(OUT/"SHORT_H2_DIRECTION_LOCK.json")
    text=f"# Development results\n\nAll 216 screen and 120 intervention accounts ran for 1,005 sessions, with $100,000 initial cash each. {sum(screen.net_USD>0)} screen lanes and {sum(variants.net_USD>0)} intervention lanes finished above starting capital. {sum(screen.entries==0)} screen lanes made no opening trades. {sum(screen.entries>=40)} met the 40-entry preference.\n\nThe pooled short-stop diagnostic included {h2['n']} supported observations, with {h2['positive']} positive ten-session signed returns. This selected {h2['short_k']:.2f} as the short H2/J1 intercept.\n\n| Rank | Native | Cadence | Exit | Four-year net | Sharpe | Entries | Positive years |\n|---:|---|---|---|---:|---:|---:|---:|\n"
    for _,r in ranks.iterrows():
        text+=f"| {int(r['rank'])} | {r.native} | {r.cadence} | {r.method} | {r.net_USD:,.2f} | {r.Sharpe:.3f} | {int(r.entries)} | {int(r.positive_years)} |\n"
    text+="\nThe first ten rows advance. The screen and variant scorecards retain every trial. VARIANT_PROMOTION_AUDIT.csv compares each variant to its matching BASE and lists the annual deltas and selection gates.\n"
    (OUT/"DEVELOPMENT_RESULTS.md").write_text(text)
if __name__=="__main__":write()
