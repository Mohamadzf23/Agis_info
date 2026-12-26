"""Rebuild aggregate results from the enclosed private Rastak snapshot (not live data).
python run.py              # validation + aggregate csv in results/
python run.py --private    # additionally export coded account review files locally
"""
from pathlib import Path
import argparse
import pandas as pd
import numpy as np
import jdatetime
from agsi_analysis import load,check,summarize,repeat_queue,basket,forecast,comparison,SOURCE
from areas import tables

ROOT=Path(__file__).resolve().parent

def jalali(t):
    return jdatetime.date.fromgregorian(date=t.date()).strftime('%Y/%m/%d')

def contribution(pre,credit,variable_cogs,gift_cost,delivery,commission,other):
    """Rials. Net credit not already reversed, net variable goods (excluding gifts), net gifts, unrepeated costs."""
    vals=[pre,credit,variable_cogs,gift_cost,delivery,commission,other]
    if any(pd.isna(v) or not np.isfinite(v) or v<0 for v in vals):
        raise ValueError('Complete non-negative inputs required. Unknown cost is not zero.')
    sales=pre-credit
    cm=sales-variable_cogs-gift_cost-delivery-commission-other
    return {'revenue':sales,'contribution':cm,'margin':cm/sales if sales>0 else None}

def impact(nt,nc,before_t,after_t,before_c,after_c,extra):
    """Group counts and total contribution in two equal windows. Exclude common launch cost until last step."""
    if not all(pd.notna(v) and np.isfinite(v) for v in [nt,nc,before_t,after_t,before_c,after_c,extra]) or min(nt,nc)<=0 or nt%1 or nc%1 or extra<0:
        raise ValueError('Check counts, periods and costs.')
    return (after_t-before_t)-nt*(after_c-before_c)/nc-extra

def skin(d):
    k=[520706,520722]
    p=d[(d.amount>0)&d.sku.isin(k)].pivot_table(index='account',columns='sku',values='pos',aggfunc='sum',fill_value=0)
    p['segment']=np.select([p[k[0]].eq(0),p[k[1]].eq(0)],['فقط ۵۲۰۷۲۲','فقط ۵۲۰۷۰۶'],default='هر دو')
    return p

def private_tables(d):
    """Customer IDs are source codes, not identities; nevertheless treat all outputs as confidential."""
    q=repeat_queue(d).query('flag').copy().sort_values('elapsed',ascending=False)
    q['last']=q['last'].map(jalali)
    s=skin(d); c=comparison(d)
    return {'followup':q.drop(columns='flag'),'skin_targets':s[s.segment!='هر دو'],'comparison_by_account':c,
            'channel_review':summarize(d[d.channel=='نیازمند بررسی'],'account',d)[['bills','amount','share','posnet']]}

def aggregate(d):
    total=d.assign(period='1405/01/09 - 1405/09/29')
    child=d[d.family=='مادر و کودک']; mo=d[d.sku==900131]
    p=summarize(d,['sku','product','family']); m=summarize(mo[mo.day.le(29)&mo.month.isin(['1405/08','1405/09'])],'month',d).sort_index()
    m=m[['pos','pbills','pclients','pre','per','free','days','amount']]
    price=m['per']; qty=m.pos
    bridge=pd.Series({'volume':(qty.iloc[1]-qty.iloc[0])*price.iloc[0], 'unit_amount_and_mix':(price.iloc[1]-price.iloc[0])*qty.iloc[1], 'total_change':m.pre.diff().iloc[-1]},name='rials').rename_axis('effect')
    t,e=forecast(d); t.index=pd.Index([jalali(i) for i in t.index],name='week_end')
    c=comparison(d); s=skin(d); q=repeat_queue(d)
    review=d[d.ret>0].groupby(['date','bill']).agg(codes=('sku','nunique'),ret=('ret','sum'),ret_free=('free',lambda col:d.loc[col.index].query('amount==0').ret.sum()),pre_rows=('pre','sum'))
    both=d[d.bill.isin([1149,1150])].pivot_table(index='sku',columns='bill',values=['qty','ret','amount'],aggfunc='sum',fill_value=0)
    both.columns=['_'.join(map(str,x)) for x in both.columns]
    free=d[d.amount==0].groupby('rate').agg(rows=('bill','size'),bills=('bill','nunique'),qty=('qty','sum'),ret=('ret','sum'),net=('net','sum'),disc=('disc','sum'))
    channel=summarize(d,'channel');channel['disc_share']=channel.disc/d.disc.sum()
    metrics={'rows':len(d),'top10_sku_share':p.share.head(10).sum(),'top10_accounts':summarize(d,'account').share.head(10).sum(),
             'discount_100_share':d[d.rate==100].disc.sum()/d.disc.sum(),'ret_1149_1150_share':both.filter(like='ret_').sum().sum()/d.ret.sum(),
             'child_clients_remaining':child[child.posnet>0].account.nunique(),'child_bills_remaining':child[child.posnet>0].bill.nunique(),
             'mochi_regular':int((q.days>=5).sum()),'mochi_review':int(q.flag.sum()),'missing_distribution':d[d.distdate.isna()].bill.nunique(),
             'batch_missing':d.batch.isna().sum(),'bills_with_due':d[d.due.notna()].bill.nunique(),'representatives':d.rep.nunique()}
    return {'summary':summarize(total,'period'),'key_metrics':pd.Series(metrics,name='value').rename_axis('metric').to_frame(),
        'products':p,'families':summarize(d,'family'),'months':summarize(d,'month').sort_index(),'channels':channel,
        'mochi_29':m,'mochi_month':summarize(mo,'month',d).sort_index(),'mochi_bridge':bridge.to_frame(),
        'mochi_segments':c.groupby('segment').agg(accounts=('change','size'),aban=('1405/08','sum'),azar=('1405/09','sum'),change=('change','sum')),
        'mochi_basket':basket(d).set_index('sku'),'weekly':t,'wape':e.rename('WAPE').rename_axis('method').to_frame(),
        'skin_pair':s.groupby('segment').size().rename('accounts').to_frame(), 'child':summarize(child,['sku','product'],d),
        'returns':review, 'return_pair':both,'zero_amount':free}

def validate(d,t,source=SOURCE):
    check(source,d)
    assert (len(d),d.bill.nunique(),d.account.nunique(),d.sku.nunique())==(21021,9660,889,63)
    assert (d.amount.sum(),d.pre.sum(),d.disc.sum(),d.tax.sum())==(685713921235,640777151454,88000439005,44936769781)
    assert (d.qty.sum(),d.ret.sum(),d.net.sum(),d.free.sum(),d.freenet.sum())==(229955,3408,226547,16082,14456)
    assert (d.posnet+d.freenet==d.net).all() and (d.pos+d.free==d.qty).all()
    for key in ('families','products','channels','months'):
        assert t[key].amount.sum()==d.amount.sum() and np.isclose(t[key].share.sum(),1)
    assert t['mochi_29'].pos.tolist()==[15960,12593]
    br=t['mochi_bridge'].rials; assert np.isclose(br.iloc[:2].sum(),br.iloc[-1])
    assert t['key_metrics'].loc['mochi_review','value']==120 and t['key_metrics'].loc['child_clients_remaining','value']==6
    assert t['skin_pair'].accounts.sort_values().tolist()==[64,117,219]
    pair=t['return_pair']; assert len(pair)==22 and (pair.qty_1149==pair.qty_1150).all() and (pair.ret_1150==pair.qty_1150).all() and (pair.ret_1149==pair.qty_1149).all()
    assert len(t['weekly'])==8 and round(t['wape'].loc['last','WAPE']*100,2)==11.30
    assert tuple(map(len,tables()))==(48,144,96,16)
    return True

def save(results,dest):
    dest=Path(dest); dest.mkdir(exist_ok=True,parents=True)
    for name,f in results.items():f.to_csv(dest/(name+'.csv'),encoding='utf-8-sig')

if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__);arg.add_argument('--private',action='store_true');args=arg.parse_args()
    d=load(); t=aggregate(d);validate(d,t); save(t,ROOT/'results')
    if args.private:save(private_tables(d),ROOT/'PRIVATE')
    print(f'Validated {len(d):,} lines. {len(t)} aggregate tables saved to results/.')
