"""Synthetic unit-test inputs only; no simulated records are shipped as research data."""
import importlib.util, json, pathlib, tempfile, unittest
from unittest.mock import patch
import pandas as pd
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('build_all',ROOT/'python/build_all.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
class ProductTests(unittest.TestCase):
 def test_weights(self):
  w=json.loads((ROOT/'docs/data/base.json').read_text())['weights'];self.assertEqual(sum(r['orders'] for r in w),94113);self.assertEqual(w[-1]['freight'],105.48)
 def test_pipeline(self):
  with tempfile.TemporaryDirectory() as temp:
   src=pathlib.Path(temp);out=src/'export';m4=src/'Olist_Final_Submission/M4_Results';m4.mkdir(parents=True)
   def write(p,rows):pd.DataFrame(rows).to_csv(src/p,index=False)
   orders=[dict(order_id=f'o{i}',customer_unique_id=f'c{i}',customer_state='RJ',late_delivery=int(i==1),delivery_time_days=12+i,order_purchase_timestamp='2018-01-01',order_estimated_delivery_date='2018-01-15',total_freight=10,average_review_score=2 if i==1 else 5) for i in range(1,5)]
   write('M1_rebuilt_delivered_orders.csv',orders)
   # o1 one category/origin, o2 one category but mixed origins, o3 mixed categories, o4 beauty.
   write('olist_order_items_dataset.csv',[dict(order_id=o,product_id=p,seller_id=s,price=price) for o,p,s,price in [('o1','p1','s1',10),('o1','p1','s1',20),('o2','p1','s1',10),('o2','p1','s2',10),('o3','p1','s1',10),('o3','p2','s1',20),('o4','p2','s1',20)]])
   write('olist_sellers_dataset.csv',[dict(seller_id='s1',seller_state='SP'),dict(seller_id='s2',seller_state='MG')]);write('olist_products_dataset.csv',[dict(product_id='p1',product_category_name='f',product_weight_g=1000),dict(product_id='p2',product_category_name='b',product_weight_g=100)])
   write('product_category_name_translation.csv',[dict(product_category_name='f',product_category_name_english='office_furniture'),dict(product_category_name='b',product_category_name_english='health_beauty')]);reviews=[dict(review_id='r'+str(i),order_id='o'+str(i),review_score=2 if i==1 else 5,review_comment_message='entrega') for i in range(1,5)];write('olist_order_reviews_dataset.csv',reviews);write('Olist_Final_Submission/M4_Results/gemini_reviews.csv',[dict(**r,sentiment_score=20 if i==0 else 90) for i,r in enumerate(reviews)]);write('Olist_Final_Submission/M4_Results/M4c_theme_dictionary.csv',[dict(Theme='Delivery',Pattern='entrega')]);write('Olist_Final_Submission/gold_set.csv',[dict(Sample_ID='R001',Review_ID='r1',Order_ID='o1',Original_Portuguese='fui muito bem atendido,tanto virtual com por telefone')])
   with patch.object(mod,'EXPECTED_COUNTS',(4,4,4,1)),patch.object(mod,'OUT',out):mod.build(src)
   data=json.loads((out/'local.json').read_text());self.assertEqual(data['export_version'],4);self.assertEqual(data['source_counts']['state_route_orders'],3);self.assertEqual(sum(r['Total_Orders'] for v in data['product_routes'].values() for r in v),2)
   f=next(r for r in data['categories'] if r['category']=='office_furniture');self.assertEqual(f['orders'],2);self.assertEqual(f['sales'],60);self.assertEqual(f['sentiment_counts'],{'Positive':1,'Neutral':0,'Negative':1});self.assertEqual(f['themes'][0]['mentions'],2);self.assertEqual(data['review_cards'][0]['category'],'office_furniture');self.assertEqual(data['review_cards'][0]['rating'],2);self.assertEqual(data['review_cards'][0]['late_delivery'],1)
   self.assertNotIn('order_id',(out/'local.json').read_text());self.assertNotIn('review_id',(out/'local.json').read_text())
if __name__=='__main__':unittest.main()
