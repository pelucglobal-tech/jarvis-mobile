"""Run exact production SQL against isolated local SQLite, never D1."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import sqlite3
import re
import unittest

HERE = Path(__file__).parent
SOURCE = (HERE / "regi032_durable_guard.mjs").read_text()
SQL = {key: re.search(r"const " + key + r" = `([^`]+)`;", SOURCE).group(1) for key in ("CLAIM","FINISH","STOP")}
MODEL="@cf/zai-org/glm-4.7-flash"
ID="a"*32

class LeaseTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.db=Path(self.tmp.name)/"test.db"
        with sqlite3.connect(self.db) as c:
            c.executescript((HERE/"d1-regi032-lease-schema.sql").read_text())
            c.execute("INSERT INTO regi032_leases VALUES(?,?,?,?,?,?,0,0,NULL)",(ID,MODEL,3,100,1000,100))
    def claim(self,i,now=200):
        with sqlite3.connect(self.db,timeout=10) as c:
            return c.execute(SQL["CLAIM"],(f"{i:032x}",now,ID,MODEL,now,now)).rowcount
    def rows(self):
        with sqlite3.connect(self.db) as c:
            return c.execute("SELECT used,stopped,nonce FROM regi032_leases").fetchone()
    def finish(self,nonce,now=300):
        with sqlite3.connect(self.db) as c:
            return c.execute(SQL["FINISH"],(now,ID,nonce,now,now)).rowcount
    def test_concurrent_atomic_single_claim(self):
        with ThreadPoolExecutor(12) as pool:
            result=list(pool.map(self.claim,range(1,33)))
        self.assertEqual(sum(result),1)
        used,stopped,nonce=self.rows()
        self.assertEqual((used,stopped),(1,0))
        self.assertEqual(self.finish(nonce),1)
        self.assertEqual(self.claim(33,301),1)
    def test_cap_across_connections(self):
        for i in range(1,4):
            self.assertEqual(self.claim(i,200+i),1)
            self.assertEqual(self.finish(self.rows()[2],200+i),1)
        self.assertEqual(self.claim(4,300),0)
        self.assertEqual(self.rows(),(3,0,None))
    def test_stopped_and_wrong_nonce(self):
        self.assertEqual(self.claim(1),1)
        self.assertEqual(self.finish("f"*32),0)
        with sqlite3.connect(self.db) as c:c.execute(SQL["STOP"],(ID,))
        self.assertEqual(self.finish(self.rows()[2]),0)
        self.assertEqual(self.claim(2),0)
        self.assertEqual(self.rows()[1],1)
    def test_rollback_expiry_and_missing(self):
        self.assertEqual(self.claim(1,99),0)
        self.assertEqual(self.claim(2,1000),0)
        with sqlite3.connect(self.db) as c:c.execute("DELETE FROM regi032_leases")
        self.assertEqual(self.claim(3),0)
        self.assertIsNone(self.rows())
    def test_schema_refuses_cap_and_long_lease(self):
        with sqlite3.connect(self.db) as c:
            for sql in ("UPDATE regi032_leases SET cap=4","UPDATE regi032_leases SET expires_at=1000000","UPDATE regi032_leases SET nonce='bad'"):
                with self.assertRaises(sqlite3.IntegrityError):c.execute(sql)
    def test_refund_renewal_and_resurrection_refused(self):
        self.assertEqual(self.claim(1),1)
        with sqlite3.connect(self.db) as c:
            c.execute(SQL["STOP"],(ID,))
            for sql in ("UPDATE regi032_leases SET used=0,nonce=NULL",
                        "UPDATE regi032_leases SET expires_at=1100",
                        "UPDATE regi032_leases SET cap=2",
                        "UPDATE regi032_leases SET stopped=0",
                        "UPDATE regi032_leases SET last_seen=100"):
                with self.assertRaises(sqlite3.IntegrityError):c.execute(sql)
        self.assertEqual(self.rows()[0:2],(1,1))
if __name__=="__main__":unittest.main()
