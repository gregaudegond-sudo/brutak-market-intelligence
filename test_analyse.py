import unittest
from analyse import analyse
class Tests(unittest.TestCase):
 def sample(self):
  return {'house':{'key':'eu-2-114','snapshot':1000000,'items':1},'f':['ask','ask2','vol24','value24','median','listed','depth5'],'items':[{'id':1,'name':'Test','cls':'Test','o':[100,200,100,20000,200,50,15],'s':[200]*24}]}
 def test_valid(self):
  self.assertEqual(len(analyse(self.sample(),now=1000)['opportunities']),1)
 def test_stale(self):
  with self.assertRaises(ValueError): analyse(self.sample(),now=12000)
 def test_low_depth(self):
  d=self.sample();d['items'][0]['o'][-1]=2
  self.assertEqual(analyse(d,now=1000)['opportunities'],[])
 def test_low_stock(self):
  d=self.sample();d['items'][0]['o'][-2]=2
  self.assertEqual(analyse(d,now=1000)['opportunities'],[])
 def test_estimated(self):
  self.assertIn('volume_estimated',analyse(self.sample(),now=1000)['opportunities'][0])
