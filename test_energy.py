import unittest, csv, random
from pathlib import Path
from fractions import Fraction
from energy import estimate, power_w

def rows(*items):
    return [dict(zip(("elapsed_s","power","unit"),map(str,x))) for x in items]

class Tests(unittest.TestCase):
    def test_irregular(self):
        r=estimate(rows((0,600,"W"),(60,100,"W"),(180,900,"W")),120)
        self.assertEqual(r["net_Wh"],"40/3")
        self.assertEqual(r["coverage_fraction"],"1")
    def test_gap(self):
        r=estimate(rows((0,600,"W"),(60,900,"W"),(420,0,"W"),(480,100,"W")),120)
        self.assertEqual(r["net_Wh"],"10")
        self.assertEqual(r["coverage_fraction"],"1/4")
        self.assertIsNone(r["full_window_net_Wh"])
        self.assertEqual(r["uncovered_s"],360)
    def test_zero_covered(self):
        r=estimate(rows((0,0,"W"),(60,0,"W")),120)
        self.assertEqual(r["covered_s"],60)
        self.assertEqual(r["full_window_net_Wh"],"0")
    def test_opposite_flows(self):
        r=estimate(rows((0,600,"W"),(60,-600,"W"),(120,1,"W")),120)
        self.assertEqual((r["net_Wh"],r["throughput_Wh"]),("0","20"))
    def test_unit(self):
        self.assertEqual(power_w("1.2","kW"),1200)
        self.assertEqual(power_w("1000","mW"),1)
        with self.assertRaises(ValueError): power_w("1","kWh")
    def test_single(self):
        self.assertIsNone(estimate(rows((0,100,"W")),60)["full_window_net_Wh"])
        self.assertIsNone(estimate([],60)["coverage_fraction"])
    def test_bad_values(self):
        for v in ("NaN","inf","3e2","1/2"):
            with self.assertRaises(ValueError): power_w(v,"W")
    def test_bad_time(self):
        for x in (rows((60,1,"W"),(60,2,"W")), rows((60,1,"W"),(30,2,"W"))):
            with self.assertRaises(ValueError): estimate(x,60)
    def test_bound(self):
        r=estimate(rows((0,3600,"W"),(1,3600,"W"),(3,3600,"W")),1)
        self.assertEqual(r["net_Wh"],"1")
        self.assertIsNone(r["full_window_net_Wh"])
    def test_equal_partial_and_complete(self):
        base = Path(__file__).resolve().parent
        def read(name):
            with (base/name).open(newline="") as f:
                return list(csv.DictReader(f))
        partial=estimate(read("sample.csv"),120)
        complete=estimate(read("complete-sample.csv"),120)
        self.assertEqual(partial["net_Wh"],"12")
        self.assertEqual(complete["net_Wh"],"12")
        self.assertEqual((partial["coverage_fraction"],complete["coverage_fraction"]),("1/2","1"))
        self.assertIsNone(partial["full_window_net_Wh"])
        self.assertEqual(complete["full_window_net_Wh"],"12")
    def test_gap_policy(self):
        for invalid in (0,-1,False,"1",1.5):
            with self.assertRaises(ValueError): estimate([],invalid)
        for t in ("+1","-1","1.5","", "NaN"):
            with self.assertRaises(ValueError): estimate(rows((t,1,"W")),10)
    def test_invariants(self):
        rng=random.Random(1837)
        for _ in range(100):
            samples=[(0,rng.randint(-1000,1000),"W")]
            for __ in range(12):
                samples.append((samples[-1][0]+rng.randint(1,20),rng.randint(-1000,1000),"W"))
            result=estimate(rows(*samples),10)
            covered=[(a,b) for a,b in zip(samples,samples[1:]) if b[0]-a[0]<=10]
            seconds=sum(b[0]-a[0] for a,b in covered)
            expected=Fraction(sum(a[1]*(b[0]-a[0]) for a,b in covered),3600)
            self.assertEqual(Fraction(result["net_Wh"]),expected)
            self.assertEqual(result["covered_s"],seconds)
            self.assertEqual(result["uncovered_s"]+seconds,result["span_s"])
            imp,exp=map(Fraction,(result["import_Wh"],result["export_Wh"]))
            self.assertGreaterEqual(imp,0)
            self.assertGreaterEqual(exp,0)
            self.assertEqual(imp-exp,expected)
            self.assertEqual(imp+exp,Fraction(result["throughput_Wh"]))
if __name__=="__main__":
    unittest.main()
