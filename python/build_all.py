"""Generate anonymized website aggregates from the verified local Olist data.
Run from any folder. Does not edit source files. New category/route samples
are explicitly different from the earlier regional analysis.
"""
import argparse, json, math, re, urllib.request, hashlib
from pathlib import Path
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs'/'data'
EXPECTED_COUNTS=(96470,96470,93350,7826)

def stats(g):
    rated=g['average_review_score'].dropna()
    return dict(orders=int(len(g)),late_count=int(g.late_delivery.sum()),late_rate=100*float(g.late_delivery.mean()) if len(g) else None,actual_days=g.delivery_time_days.mean(),promised_days=g.promised_days.mean(),freight=g.total_freight.mean(),rating=rated.mean(),rated_orders=int(len(rated)),negative_rate=100*float((rated<=2).mean()) if len(rated) else None)

def clean(x):
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
    if isinstance(x,list):return [clean(v) for v in x]
    if isinstance(x,np.generic):x=x.item()
    if isinstance(x,float) and not math.isfinite(x):return None
    return x

def build(src):
    def read(name,**kw):return pd.read_csv(src/name,**kw)
    orders=read('M1_rebuilt_delivered_orders.csv')
    if (len(orders),orders.order_id.nunique(),orders.customer_unique_id.nunique(),orders.late_delivery.sum())!=EXPECTED_COUNTS or not orders.late_delivery.isin([0,1]).all():raise ValueError('Order dataset differs from the verified report. No new export written.')
    orders['promised_days']=(pd.to_datetime(orders.order_estimated_delivery_date,format='mixed')-pd.to_datetime(orders.order_purchase_timestamp,format='mixed')).dt.total_seconds()/86400
    items=read('olist_order_items_dataset.csv').merge(read('olist_sellers_dataset.csv')[['seller_id','seller_state']],on='seller_id',how='left',validate='many_to_one').merge(read('olist_products_dataset.csv')[['product_id','product_category_name','product_weight_g']],on='product_id',how='left',validate='many_to_one').merge(read('product_category_name_translation.csv'),on='product_category_name',how='left',validate='many_to_one')
    items=items[items.order_id.isin(orders.order_id)].copy()
    items['category']=items.product_category_name_english.fillna(items.product_category_name).fillna('Unknown')
    def unique_complete(s):return s.iloc[0] if s.notna().all() and s.nunique()==1 else None
    attrs=items.groupby('order_id').agg(origin=('seller_state',unique_complete),category=('category',unique_complete)).reset_index()
    order=orders.merge(attrs,on='order_id',how='left',validate='one_to_one')
    route=[]
    for (a,b),g in order.dropna(subset=['origin','customer_state']).groupby(['origin','customer_state']):
        s=stats(g);route.append(dict(Origin_Region=a,Destination_Region=b,Total_Orders=s['orders'],Late_Orders=s['late_count'],Late_Rate=s['late_rate'],Average_Delivery_Days=s['actual_days'],Average_Estimated_Days=s['promised_days'],Average_Freight=s['freight'],Average_Review=s['rating'],Negative_Review_Rate=s['negative_rate']))
    # Single-category, single-origin orders: disjoint category-specific route groups.
    product_routes={}
    for (name,a,b),g in order.dropna(subset=['category','origin','customer_state']).groupby(['category','origin','customer_state']):
        q=stats(g)
        product_routes.setdefault(str(name),[]).append(dict(Origin_Region=a,Destination_Region=b,Total_Orders=q['orders'],Late_Orders=q['late_count'],Late_Rate=q['late_rate'],Average_Delivery_Days=q['actual_days'],Average_Estimated_Days=q['promised_days'],Average_Freight=q['freight'],Average_Review=q['rating'],Negative_Review_Rate=q['negative_rate']))
    reviews=read('olist_order_reviews_dataset.csv')
    print('Raw review records:',len(reviews))
    written=set(reviews.loc[reviews.review_comment_message.fillna('').str.strip().ne(''),'order_id'])
    review_order=order[['order_id','category']].dropna()
    cat_reviews=reviews.merge(review_order,on='order_id',how='inner',validate='many_to_one')
    category=[]
    for name,g in items.groupby('category'):
        q=order[order.category.eq(name)];s=stats(q);r=cat_reviews[cat_reviews.category.eq(name)]
        s.update(category=name,sales=float(g.price.sum()),items=int(len(g)),written_reviews=int(q.order_id.isin(written).sum()),rating_counts={str(i):int((r.review_score==i).sum()) for i in range(1,6)},rating_count_unit='review records',themes=[],average_item_price=g.price.mean(),average_item_weight_kg=g.product_weight_g.where(g.product_weight_g.gt(0)).mean()/1000,weight_known_items=int(g.product_weight_g.gt(0).sum()),sentiment_counts=None)
        category.append(s)
    # Optional additional theme calculation: existing Gemini scores and dictionary.
    # Do not silently change R regex semantics: unsupported patterns are reported.
    m4=src/'Olist_Final_Submission'/'M4_Results'; notes=[]
    if (m4/'gemini_reviews.csv').exists() and (m4/'M4c_theme_dictionary.csv').exists():
        gem=pd.read_csv(m4/'gemini_reviews.csv'); dic=pd.read_csv(m4/'M4c_theme_dictionary.csv')
        gem['sentiment_score']=pd.to_numeric(gem.sentiment_score,errors='coerce')
        gem=gem[gem.sentiment_score.between(0,100)&gem.review_comment_message.fillna('').str.strip().ne('')].drop_duplicates(['review_id','order_id'])
        gem=gem.merge(review_order,on='order_id',how='inner',validate='many_to_one')
        by={r['category']:r for r in category}
        for name,g in gem.groupby('category'):
            if name in by:
                by[name]['sentiment_counts']={'Positive':int((g.sentiment_score>60).sum()),'Neutral':int(g.sentiment_score.between(40,60).sum()),'Negative':int((g.sentiment_score<40).sum())}
        for _,r in dic.iterrows():
            try:
                pattern=re.compile(str(r.Pattern),re.I)
                hits=gem[gem.review_comment_message.fillna('').map(lambda x:bool(pattern.search(x)))]
            except re.error as e:notes.append(f'Skipped theme {r.Theme}: {e}');continue
            for name,g in hits.groupby('category'):
                if name in by:by[name]['themes'].append(dict(theme=str(r.Theme),mentions=int(len(g)),negative_share=float(100*(g.sentiment_score<40).mean())))
        notes.append('Category theme extension: Python regex on existing Gemini-scored written review records; negative score <40. Not a reproduction of the original overall theme analysis.')
    else:notes.append('Category sentiment source files unavailable.')
    # Curated paraphrases only. Verify the original text hash before attaching a rating/category.
    review_cards=json.loads((ROOT/'docs'/'data'/'review_examples.json').read_text(encoding='utf-8'))
    gold=src/'Olist_Final_Submission'/'gold_set.csv'
    if gold.exists():
        try:
            labels=pd.read_csv(gold,dtype=str).fillna('')
            picks=json.loads((ROOT/'python'/'review_selections.json').read_text(encoding='utf-8'))
            enriched=[]
            for pick,public in zip(picks,review_cards):
                rec=dict(public)
                match=labels[labels.Sample_ID.eq(pick['sample'])]
                if len(match)==1:
                    row=match.iloc[0]
                    digest=hashlib.sha256(' '.join(row.Original_Portuguese.split()).encode()).hexdigest()
                    if digest==pick['hash']:
                        hit=reviews[(reviews.review_id==row.Review_ID)&(reviews.order_id==row.Order_ID)]
                        vals=hit.review_score.dropna().unique()
                        if len(vals)==1 and vals[0] in [1,2,3,4,5]:rec['rating']=int(vals[0])
                        cat=review_order.loc[review_order.order_id.eq(row.Order_ID),'category'].unique()
                        if len(cat)==1:
                            rec['category']=str(cat[0])
                            outcome=orders.loc[orders.order_id.eq(row.Order_ID),'late_delivery']
                            if len(outcome)==1:rec['late_delivery']=int(outcome.iloc[0])
                enriched.append(rec)
            review_cards=enriched
        except (ValueError,KeyError,AttributeError,TypeError) as exc:notes.append('Review card metadata unavailable: '+str(exc))
    data=clean(dict(export_version=4,state_routes=route,product_routes=product_routes,categories=category,review_cards=review_cards,notes=notes,source_counts=dict(orders=len(orders),state_route_orders=sum(r['Total_Orders'] for r in route),category_orders=sum(r['orders'] for r in category))))
    OUT.mkdir(exist_ok=True,parents=True); tmp=OUT/'local.tmp';tmp.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False),encoding='utf-8');tmp.replace(OUT/'local.json')
    print('Exported',len(route),'state connections and',len(category),'categories to',OUT/'local.json');print(data['source_counts']); print('\n'.join(notes))

def boundaries():
    url='https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR?formato=application/vnd.geo+json&qualidade=minima&intrarregiao=UF'
    try:
        with urllib.request.urlopen(url,timeout=20) as response:d=json.load(response)
        if d.get('type')!='FeatureCollection' or len(d.get('features',[]))!=27:raise ValueError('Expected 27 state features')
        (OUT/'brazil_states.geojson').write_text(json.dumps(d),encoding='utf-8');print('Saved IBGE boundaries')
    except Exception as e:print('Optional state boundary download unavailable:',e,'; base map still works offline.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',required=True,type=Path,help='Existing Brazilian E-Commerce Dataset folder');p.add_argument('--boundaries',action='store_true');args=p.parse_args();build(args.source.resolve());
    if args.boundaries:boundaries()
