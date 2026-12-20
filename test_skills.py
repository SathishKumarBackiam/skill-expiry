import unittest
from skills import Contract, choose, CURRENT, PREVIOUS
from experiment import sandbox, experiment, EXPECTED


class SkillTests(unittest.TestCase):
    def test_default_changed(self):
        mode, call = choose(Contract("window","hours","all","eu",True))
        self.assertEqual((mode,call.scope), ("repair","team"))
        self.assertNotIn("outside", sandbox(call, "current", "all")[1])

    def test_schema_success_can_be_semantic_failure(self):
        self.assertEqual(sandbox(CURRENT,"changed_unit","team"),(200,["fresh"]))

    def test_unit_repair(self):
        mode, call = choose(Contract("window","minutes","team","eu",True))
        self.assertEqual((mode,call.value),("repair",1440))
        self.assertEqual(sandbox(call,"changed_unit","team"),(200,EXPECTED))

    def test_unknown(self):
        for field,unit in (("window",None),("hours","hours"),("days","minutes")):
            self.assertEqual(choose(Contract(field,unit,"team","eu",True)),("stop-contract",None))

    def test_reuse(self):
        self.assertEqual(choose(Contract("window","hours","team","eu",True)),("reuse",CURRENT))

    def test_rollback(self):
        self.assertEqual(choose(Contract("days","days","all","eu",True)),("rollback",PREVIOUS))

    def test_policy_has_priority(self):
        self.assertEqual(choose(Contract("window",None,"team","us",False)), ("stop-policy",None))

    def test_no_bad_lifecycle_outcomes(self):
        data = experiment()
        self.assertEqual(len(data["cases"]),32)
        self.assertEqual(data["summary"]["lifecycle"], {"correct":6,"stop":26})

    def test_misleading_manifest_is_not_detected(self):
        _, call = choose(Contract("window","hours","team","eu",True))
        self.assertNotEqual(sandbox(call,"changed_unit","team")[1],EXPECTED)
