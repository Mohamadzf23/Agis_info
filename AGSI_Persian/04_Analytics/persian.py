from pathlib import Path
import pandas as pd
from html import escape
T=dict(zip('summary key_metrics products families months channels mochi_29 mochi_month mochi_bridge mochi_segments mochi_basket weekly wape skin_pair child returns return_pair zero_amount followup skin_targets comparison_by_account channel_review'.split(),'خلاصه فروش|شاخص‌های کلیدی|محصولات|خانواده کالا|ماهانه|کانال‌های فروش|مقایسه ۲۹ روزه موچی|فروش ماهانه موچی|عوامل تغییر مبلغ موچی|گروه‌های خریداران موچی|سبد همراه موچی|آزمون هفتگی موچی|خطای پیش‌بینی|خریداران دو محصول پوستی|مادر و کودک|اسناد برگشتی|مقایسه فاکتورهای ۱۱۴۹ و ۱۱۵۰|اقلام مبلغ صفر|پیگیری خرید مجدد|فروش مکمل پوست|مقایسه حساب‌ها|بررسی کانال'.split('|')))
D=dict(line.split(':',1) for line in '''period:دوره گزارش
bills:تعداد فاکتور
clients:تعداد حساب
codes:تعداد کد کالا
gross:مبلغ ناخالص
disc:مبلغ تخفیف
pre:مبلغ قبل از مالیات
tax:مالیات
amount:مبلغ با مالیات
qty:تعداد کل
pos:تعداد با مبلغ مثبت
free:تعداد هدیه با مبلغ صفر
ret:تعداد برگشتی
net:تعداد پس از برگشت
posnet:تعداد با مبلغ مثبت پس از برگشت
freenet:تعداد هدیه پس از برگشت
days:تعداد روز دارای فاکتور
pbills:فاکتور دارای قلم با مبلغ مثبت
pclients:حساب دارای خرید با مبلغ مثبت
share:سهم از مبلغ با مالیات
pshare:سهم از مبلغ قبل از مالیات
reach:سهم از تعداد فاکتورها
preach:سهم از فاکتورهای دارای مبلغ مثبت
qshare:سهم از تعداد پس از برگشت
per:میانگین مبلغ واحد قبل از مالیات
disc_share:سهم از کل تخفیف
channel:کانال فروش
sku:کد کالا
product:نام کالا
family:خانواده کالا
month:ماه
metric:شاخص
value:مقدار
rows:تعداد ردیف
top10_sku_share:سهم ده کالای اول از مبلغ با مالیات
top10_accounts:سهم ده حساب اول از مبلغ با مالیات
discount_100_share:سهم ردیف‌های با تخفیف کامل از کل تخفیف
ret_1149_1150_share:سهم فاکتورهای ۱۱۴۹ و ۱۱۵۰ از تعداد برگشتی
child_clients_remaining:حساب‌های دارای قلم کودک با مبلغ مثبت باقی‌مانده پس از برگشت
child_bills_remaining:فاکتورهای دارای قلم کودک با مبلغ مثبت باقی‌مانده پس از برگشت
mochi_regular:حساب‌های دارای دست‌کم پنج روز خرید موچی با مبلغ مثبت
mochi_review:حساب‌های نیازمند پیگیری خرید مجدد موچی
missing_distribution:فاکتورهای فاقد تاریخ توزیع
batch_missing:ردیف‌های فاقد شماره سری ساخت
bills_with_due:فاکتورهای دارای سررسید
representatives:تعداد نمایندگان
effect:عامل تغییر
rials:تغییر مبلغ به ریال
volume:اثر تغییر تعداد
unit_amount_and_mix:اثر تغییر مبلغ واحد و ترکیب فروش
total_change:کل تغییر مبلغ قبل از مالیات
segment:گروه خریداران
accounts:تعداد حساب
aban:تعداد با مبلغ مثبت در آبان
azar:تعداد با مبلغ مثبت در آذر
change:تغییر تعداد از آبان به آذر
pair:تعداد فاکتور مشترک با موچی
attach:سهم این کالا در فاکتورهای موچی
ratio:سهم موچی در فاکتورهای این کالا
week_end:تاریخ پایان هفته
actual:تعداد واقعی با مبلغ مثبت
last:هفته قبل
avg4:میانگین چهار هفته قبل
med4:میانه چهار هفته قبل
method:روش پیش‌بینی
WAPE:درصد خطای مطلق وزنی
date:تاریخ فاکتور
bill:شماره فاکتور
ret_free:تعداد هدیه برگشتی
pre_rows:مبلغ قبل از مالیات ردیف‌های دارای برگشت
rate:نرخ تخفیف به درصد
account:کد حساب
gap:میانه فاصله خرید به روز
elapsed:روزهای سپری‌شده از آخرین خرید
limit:آستانه پیگیری به روز
1405/08:تعداد آبان ۱۴۰۵
1405/09:تعداد آذر ۱۴۰۵
520706:تعداد کد ۵۲۰۷۰۶
520722:تعداد کد ۵۲۰۷۲۲'''.splitlines())
for k,v in [('1149','۱۱۴۹'),('1150','۱۱۵۰')]:
    for a in ['qty','ret','amount']: D[a+'_'+k]=D[a]+' فاکتور '+v
P=set('share pshare reach preach qshare disc_share attach ratio WAPE top10_sku_share top10_accounts discount_100_share ret_1149_1150_share'.split())
NOTES={'returns':'مبلغ ردیف دارای برگشت، لزوماً مبلغ اصلاحیه مالی نیست.','mochi_29':'روزهای اول تا بیست‌ونهم آبان و آذر؛ تعداد با مبلغ مثبت پیش از برگشت است.','mochi_basket':'مبنای مقایسه فقط ردیف‌های با مبلغ مثبت است. دو ستون آخر مخرج متفاوتی دارند.','zero_amount':'ردیف‌های مبلغ صفر طبق توضیح شرکت هدیه‌اند؛ هزینه واقعی آن‌ها از فاکتور مشخص نمی‌شود.','months':'فروردین و آذر ناقص‌اند. تعداد حساب‌ها را بین ماه‌ها جمع نزنید.','skin_pair':'هر حساب در یک گروه قرار دارد. فقط ردیف‌های با مبلغ مثبت در نظر گرفته شده‌اند.','wape':'خطای کمتر بهتر است. آزمون برای هشت هفته کامل انجام شده است.','child':'پیش از تصمیم فروش، برگشت‌ها را با رسید انبار و سند اصلاحی تطبیق دهید.'}
def frame(k,t):
    a=t.reset_index().copy()
    for b in ('metric','effect','method'):
        if b in a:a[b]=a[b].map(D.__getitem__)
    m=D.copy()
    if k=='followup':m.update(last='تاریخ آخرین خرید',volume='تعداد خرید با مبلغ مثبت',days='تعداد روز خرید')
    a.columns=[m[str(c)] for c in a.columns]
    return a

def save_fa(t,dest):
    dest=Path(dest);dest.mkdir(exist_ok=True,parents=True)
    for k,v in t.items():frame(k,v).to_csv(dest/(T[k]+'.csv'),index=False,encoding='utf-8-sig')

def rows(k,t):
    a=frame(k,t); cols=list(t.reset_index().columns)
    for i,row in enumerate(a.itertuples(index=False,name=None)):
        out=[]
        for c,x in zip(cols,row):
            q=t.index[i] if c=='value' else c
            kind='pct' if q in P else 'id' if c in ['sku','bill','account'] else 'num'
            if pd.isna(x):x='—'
            out.append((x,'str' if isinstance(x,str) else kind))
        yield out

def digits(x):return str(x).translate(str.maketrans('0123456789%,','۰۱۲۳۴۵۶۷۸۹٪٬'))
def html(k,t):
    def cell(x,kind):
        v=str(x) if kind in ['id','str'] else format(x,'.2%' if kind=='pct' else ',.0f')
        return '<td style="padding:7px;border:1px solid #d3e3e6;text-align:right;white-space:nowrap"><bdi>'+escape(digits(v))+'</bdi></td>'
    head=''.join('<th style="min-width:105px;padding:9px;color:white;background:#106c68;text-align:right">'+c+'</th>' for c in frame(k,t).columns)
    data=''.join('<tr style="background:'+('#eff6f7' if i%2 else '#fff')+'">'+''.join(cell(*z) for z in row)+'</tr>' for i,row in enumerate(rows(k,t)))
    return f'<div dir="rtl" style="font:14px Tahoma,sans-serif;color:#133347;text-align:right;background:white;padding:8px"><h3>{T[k]}</h3>{NOTES.get(k,"")}<div style="overflow:auto;max-height:540px"><table dir="rtl" style="border-collapse:collapse;color:#133347;font:14px Tahoma"><thead style="position:sticky;top:0"><tr>{head}</tr></thead><tbody>{data}</tbody></table></div></div>'

def excel(t,path):
    import xlsxwriter as xl
    w=xl.Workbook(str(path));g=w.add_worksheet('راهنما')
    def f(bg,fg='#153246',bold=False,sz=11,fmt='General'):
        return w.add_format(dict(font_name='Tahoma',font_size=sz,font_color=fg,bg_color=bg,bold=bold,reading_order=2,align='right',valign='vcenter',num_format=fmt,text_wrap=True))
    h=f('#122d45','white',True,15);bar=f('#006d67','white',True);note=f('#e2f2ee');link=f('#cfeee7','#065a57',True)
    fm=[{k:f(bg,fmt=n) for k,n in [('id','0'),('str','General'),('pct','0.00%'),('num','#,##0;[Red](#,##0);0')]} for bg in ['#f0f6f8','#ffffff']]
    def setup(s):
        s.right_to_left();s.hide_gridlines(2);s.set_zoom(85);s.set_landscape();s.set_paper(8);s.fit_to_pages(1,0);s.repeat_rows(0,3);s.set_tab_color('#047770');s.set_row(0,36);s.set_row(1,32);s.set_row(2,32);s.set_row(3,56)
    setup(g);g.set_column(0,0,10);g.set_column(1,1,36);g.set_column(2,2,90);g.freeze_panes(4,0)
    g.merge_range('A1:C1','آیگون سلامت ایرانیان   |   گزارش تحلیلی فروش رستاک',h)
    g.merge_range('A2:C2','۹ فروردین تا ۲۹ آذر ۱۴۰۵   •   مبالغ به ریال   •   محرمانه، ویژه استفاده داخلی',note)
    g.merge_range('A3:C3','برای باز کردن هر جدول، روی عنوان آن بزنید. مبلغ فاکتور نه سود است و نه وجه وصول‌شده.',note)
    g.write_row(3,0,['ردیف','عنوان جدول','راهنمای خواندن'],bar)
    for i,(k,v) in enumerate(t.items()):
        title=T[k];s=w.add_worksheet(title);setup(s);a=frame(k,v);n=len(a.columns);end=max(4,n-1)
        tip=NOTES.get(k,'تعداد حساب‌ها و فاکتورها در گروه‌های مختلف ممکن است هم‌پوشانی داشته باشد.' if 'bills' in v else 'مبنای گزارش، داده‌های ثبت‌شده در رستاک در دوره مورد بررسی است.')
        g.set_row(i+4,35);g.write(i+4,0,i+1,fm[i%2]['id']);g.write_url(i+4,1,"internal:'"+title+"'!A1",link,title);g.write(i+4,2,tip,fm[i%2]['str'])
        s.set_column(0,end,20);s.merge_range(0,0,0,3,title,h);s.write_url(0,4,"internal:'راهنما'!A1",link,'بازگشت به فهرست');s.merge_range(1,0,1,4,tip,note);s.merge_range(2,0,2,4,'مبالغ به ریال   |   درصدها بر مبنای کل دوره، مگر در موارد مشخص‌شده   |   محرمانه',note)
        s.write_row(3,0,a.columns.tolist(),bar);s.freeze_panes(4,2 if 'product' in v.index.names else 1);s.autofilter(3,0,len(a)+3,n-1)
        for j,c in enumerate(a.columns):s.set_column(j,j,64 if c==D['metric'] else 43 if c in [D['product'],D['effect']] else 30 if j==0 else max(18,min(26,len(c))))
        for z,row in enumerate(rows(k,v)):
            s.set_row(4+z,42 if 'product' in v.index.names else 32)
            for j,(x,fmt) in enumerate(row):s.write(z+4,j,x,fm[z%2][fmt])
    w.close()
