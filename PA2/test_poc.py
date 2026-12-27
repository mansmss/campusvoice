import unittest
from poc.core import rank, tokens, priority, ordered, rows, STATES
from poc.demo import Demo


class Ranking(unittest.TestCase):
    def setUp(self):
        self.q = rows("queries.csv")[0]
        self.pool = rows("cases.csv")

    def test_wifi(self):
        self.assertEqual(tokens("The Wi-Fi, WIFI!"), {"wifi"})

    def test_match(self):
        self.assertEqual(rank(self.q, self.pool)[0][0], 1)

    def test_no_shared_terms(self):
        self.assertFalse(rank(dict(self.q, title="boiler"), self.pool))

    def test_hidden_and_resolved(self):
        self.pool[0]["hidden"] = True
        self.pool[12]["state"] = "Resolved"
        self.assertFalse({1,13} & {i for i,s in rank(self.q,self.pool)})

    def test_limit_and_tie(self):
        same = [dict(self.pool[0], id=i) for i in range(8, 0, -1)]
        self.assertEqual([i for i,s in rank(self.q,same)], [1,2,3])

    def test_cutoff(self):
        q = dict(self.q,location="A",category="Facilities",title="drops plus noise")
        self.assertFalse(rank(q,self.pool[:1]))

    def test_title_twins(self):
        self.assertEqual(rank(rows("queries.csv")[1],self.pool)[0][0],2)

    def test_sc11(self):
        qs = rows("queries.csv")
        self.assertGreaterEqual(len(qs), 10)
        found = sum(int(q["target"]) in dict(rank(q,self.pool)) for q in qs)
        self.assertGreaterEqual(found/len(qs),.7)

    def test_priority(self):
        self.assertEqual(priority(3,5,"Equipment",True),23)
        self.assertEqual(priority(3,50,"Equipment",False),22)
        with self.assertRaises(ValueError):
            priority(-1,0,"Equipment",False)

    def test_order(self):
        items = [dict(id=i,score=priority(4,d,"Equipment",u))
                 for i,d,u in [(2,1,False),(1,1,False),(3,2,True)]]
        self.assertEqual([r["id"] for r in ordered(items)],[3,1,2])


class Workflow(unittest.TestCase):
    def setUp(self):
        self.demo = Demo()

    def call(self, op, actor="Student A", **params):
        return self.demo.act(dict(op=op,actor=actor,**params))

    def test_mask(self):
        created = self.call("create",title="Noise",location="Library",category="Facilities",
                            details="Reading room",masked=True)
        self.assertEqual(created["author"],"Anonymous")
        self.assertNotIn("owner",created)
        self.assertNotIn("voters",created)
        self.assertEqual(next(r["author"] for r in self.call("feed","Moderator")
                              if r["id"]==created["id"]), "Student A")

    def test_validation(self):
        with self.assertRaises(ValueError):
            self.call("create",title="  ",location="Hall",category="Equipment",details="A")
        self.assertEqual(len(self.call("feed")),24)

    def test_vote(self):
        a = self.call("vote",id=1,enabled=True)
        b = self.call("vote",id=1,enabled=True)
        c = self.call("vote",id=1,enabled=False)
        self.assertEqual(a["votes"],b["votes"])
        self.assertEqual(c["score"],a["score"]-2)

    def test_comment(self):
        with self.assertRaises(ValueError):
            self.call("comment",id=1,comment="  ")
        self.assertEqual(self.call("comment",id=1,comment="Confirmed")["comments"],["Confirmed"])

    def test_access(self):
        for op in ("advance","urgent","hide"):
            with self.assertRaises(PermissionError):
                self.call(op,id=1)

    def test_states(self):
        for s in STATES[1:]:
            self.assertEqual(self.call("advance","Administrator",id=1)["state"],s)
        with self.assertRaises(ValueError):
            self.call("advance","Administrator",id=1)

    def test_moderate(self):
        self.call("hide","Moderator",id=1)
        self.assertNotIn(1,[r["id"] for r in self.call("feed")])
        with self.assertRaises(ValueError):
            self.call("vote",id=1,enabled=True)
        self.assertEqual(len(self.call("feed","Moderator")),24)

    def test_urgency(self):
        a=self.call("urgent","Administrator",id=1)
        self.assertEqual(a["score"]-10,self.call("urgent","Administrator",id=1)["score"])


if __name__ == "__main__":
    unittest.main()
