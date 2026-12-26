"""تحلیل قابل تکرار ویژه ساختار فعلی خروجی رستاک؛ اجرا در محیط مجاز داخلی."""
from pathlib import Path
import pandas as pd
import numpy as np
import jdatetime

SOURCE=Path(__file__).resolve().parents[1]/'05_Originals_PRIVATE'

def load(root=SOURCE):
    """Load the supplied snapshot only. Use a new mapping and new checks for a different year/schema."""
    if not __debug__:
        raise RuntimeError('Run without -O: assertions are part of the input checks.')
    root=Path(root)
    ix=[0,1,2,7,9,10,11,14,18,20,25,27,28,29,30,31,34,39,43,44]
    x=pd.read_csv(root/'movement _of_goods.csv',encoding='utf-8-sig',sep='\x1b',thousands=',',usecols=ix,low_memory=False)
    assert x.columns[0].startswith('شماره فاکتور') and x.columns[6]=='نام کالا' and x.columns[16]=='مبلغ خالص'
    x.columns='bill date account rep store sku product batch qty ret price gross disc rate extra tax amount due dispatch distdate'.split()
    footer=x[x.bill.isna()]; d=x.dropna(subset=['bill']).copy()
    assert len(footer)==1, 'ساختار ردیف جمع نیاز به بررسی دارد'
    for k in 'bill account rep sku qty ret price gross disc rate extra tax amount'.split():
        assert (d[k]%1==0).all(),k
        d[k]=d[k].astype('int64')
    for k in ['qty','ret','gross','disc','tax','amount']:
        assert d[k].sum()==footer[k].iloc[0],k
    assert (d.gross-d.disc+d.extra+d.tax==d.amount).all() and d.extra.eq(0).all()
    assert (d.ret<=d.qty).all() and (d.amount>=0).all()
    assert d.groupby('bill')[['date','account']].nunique().max().max()==1
    ref=pd.read_excel(root/'AGIS_sales.xlsx',sheet_name='همه مشتریان',usecols=['کد مشتری','کانال']).set_index('کد مشتری')['کانال']
    ref.index=ref.index.astype(int); assert ref.index.is_unique
    d['channel']=d.account.map(ref).fillna('نیازمند بررسی')
    d['product']=d['product'].str.replace('ي','ی').str.replace('ك','ک').str.strip()
    d['family']=np.select([d.sku.isin([900153,900154]),d.sku//10000==51,d.sku//10000==52,(d.sku//10000==90)|(d.sku==810053)],['هدیه','مادر و کودک','مراقبت پوست','غذایی'],default='نیازمند بررسی')
    d['pre']=d.amount-d.tax; d['net']=d.qty-d.ret
    for k,c in [('pos',d.amount>0),('free',d.amount==0)]:
        d[k]=d.qty.where(c,0); d[k+'net']=d.net.where(c,0)
    d['month']=d.date.str.slice(0,7); d['day']=d.date.str[-2:].astype(int)
    d['dt']=pd.to_datetime(d.date.map({i:jdatetime.date(*map(int,i.split('/'))).togregorian() for i in d.date.unique()}))
    return d

def summarize(d,key,base=None):
    if base is None:base=d
    p=d.groupby(key).agg(bills=('bill','nunique'),clients=('account','nunique'),codes=('sku','nunique'),gross=('gross','sum'),disc=('disc','sum'),pre=('pre','sum'),tax=('tax','sum'),amount=('amount','sum'),qty=('qty','sum'),pos=('pos','sum'),free=('free','sum'),ret=('ret','sum'),net=('net','sum'),posnet=('posnet','sum'),freenet=('freenet','sum'),days=('date','nunique'))
    for n,c in [('pbills','bill'),('pclients','account')]:p[n]=d[d.amount>0].groupby(key)[c].nunique().reindex(p.index,fill_value=0)
    p['share']=p.amount/base.amount.sum(); p['pshare']=p.pre/base.pre.sum();p['reach']=p.bills/base.bill.nunique();p['preach']=p.pbills/base[base.amount>0].bill.nunique();p['qshare']=p.net/base.net.sum();p['per']=p.pre/p.pos.replace(0,np.nan)
    return p.sort_values('amount',ascending=False)

def repeat_queue(d,sku=900131,minimum=5,floor=14,mult=1.5):
    x=d[(d.sku==sku)&(d.amount>0)].groupby(['account','dt']).pos.sum().reset_index()
    x['gap']=x.groupby('account').dt.diff().dt.days
    r=x.groupby('account').agg(days=('dt','size'),gap=('gap','median'),last=('dt','max'),volume=('pos','sum'))
    r['elapsed']=(d.dt.max()-r['last']).dt.days
    r['limit']=(r.gap*mult).clip(lower=floor)
    r['flag']=(r.days>=minimum)&(r.elapsed>r.limit)
    return r

def comparison(d,sku=900131):
    v=d[(d.sku==sku)&(d.amount>0)&(d.day<=29)&(d.month.isin(['1405/08','1405/09']))]
    t=v.pivot_table(index='account',columns='month',values='pos',aggfunc='sum',fill_value=0)
    t['segment']=np.select([t.iloc[:,0].eq(0),t.iloc[:,1].eq(0)],['فقط آذر','فقط آبان'],default='مشترک')
    t['change']=t['1405/09']-t['1405/08']; return t

def forecast(d,metric='pos'):
    x=d[d.sku==900131].groupby('dt')[metric].sum().reindex(pd.date_range(d.dt.min(),d.dt.max()),fill_value=0)
    # هفته کامل شنبه تا جمعه، روز بی‌سند برابر صفر ثبت‌شده است
    w=x.resample('W-FRI').agg(['sum','size']).query('size==7')['sum']
    t=pd.DataFrame({'actual':w,'last':w.shift(1),'avg4':w.shift(1).rolling(4).mean(),'med4':w.shift(1).rolling(4).median()}).dropna().tail(8)
    e=t[['last','avg4','med4']].sub(t.actual,axis=0).abs().sum()/t.actual.sum()
    return t,e

def basket(d):
    p=d[d.amount>0].groupby('bill').sku.agg(set)
    other=d.loc[(d.sku!=900131)&(d.family=='غذایی')&(d.amount>0),'sku'].unique()
    s=p[p.apply(lambda a:900131 in a)]
    res=[]
    for i in other:
        b=p.apply(lambda a:i in a).sum(); pair=s.apply(lambda a:i in a).sum();res.append([i,b,pair,pair/len(s),pair/b])
    return pd.DataFrame(res,columns=['sku','bills','pair','attach','ratio']).sort_values('pair',ascending=False)

def check(root,d):
    p=summarize(d,'sku'); prior=pd.read_excel(Path(root)/'AGIS_sales.xlsx',sheet_name='کالا بر اساس مبلغ').set_index('کد کالا'); prior.index=prior.index.astype(int)
    assert set(prior.index)==set(p.index)
    for a,b in [('amount','مبلغ خالص'),('bills','فاکتور'),('ret','تعداد برگشتی کل'),('qty','تعداد کل'),('pos','تعداد با مبلغ مثبت')]:
        assert (p[a]==prior.loc[p.index,b]).all(),a
    return True
