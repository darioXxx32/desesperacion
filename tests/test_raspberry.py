"""Hardware plan coverage and rejection of corrupted acceptance evidence."""
import copy
import unittest
from unittest import mock
from experiments.raspberry import audit_run, plan


class HardwareTests(unittest.TestCase):
    def test_cenfl_server_does_not_load_client_data(self):
        from semifl.tcp import build_core
        cfg = plan('smoke')[0][1]
        with mock.patch('semifl.data.load_dataset', side_effect=AssertionError('server loaded data')):
            server = build_core(cfg,'server')
        self.assertEqual(server.n_samples,0)

    def test_plan_is_paired_and_covers_every_method_and_policy(self):
        jobs = plan('pi')
        self.assertEqual(len(jobs), 64)
        self.assertEqual(len({k for k, _ in jobs}), 64)
        clean = [c for _, c in jobs if not c.faults and c.paradigm != 'traditional' and c.alpha == .5]
        for method in ('fedavg','fedavgm','fedadam'):
            for seed in (11,22,33):
                cell = [c for c in clean if c.method == method and c.seed == seed]
                self.assertEqual(len(cell), 5)
                self.assertTrue(all(c.rounds == 8 and c.max_train == 1200 and c.runtime == 'tcp' for c in cell))
        self.assertEqual(len(plan('smoke')), 5)
        self.assertEqual(len(plan('lan')), 11)

    def test_audit_rejects_duplicate_commits_and_wrong_payload(self):
        cfg = plan('smoke')[0][1]
        commits = [{'type':'round_committed','seq':i,'round':i,'aggregator':'server','participants':['c1','c2','c3','c4']}
                   for i in (1,2)]
        events = commits + [{'type':'run_finished','seq':3}]
        summary = {'status':'completed','config':cfg.to_dict(),'time_kind':'measured',
                   'test':{'accuracy':.5},'rounds_committed':2,'total_bytes':1600,
                   'bytes':{'up':800,'down':800,'state':0,'wasted':0},'model_bytes':100,
                   'handoffs':0,'state_bytes':100,'updates_ok':8,'updates_per_mib':8*2**20/1600}
        self.assertEqual(audit_run(cfg,summary,events), [])
        bad = copy.deepcopy(events)
        bad[1]['round'] = 1
        self.assertIn('duplicate_commit',audit_run(cfg,summary,bad))
        bad_summary = {**summary,'total_bytes':1601}
        self.assertIn('payload_formula',audit_run(cfg,bad_summary,events))


if __name__ == '__main__':
    unittest.main()
