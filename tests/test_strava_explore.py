"""Testes locais simulados; nenhuma chamada Strava ou leitura de credenciais reais."""
import hashlib
import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest.mock import Mock, patch

from src.ingest.strava_explore import build_plan, run, exclusive_lock


class ExploreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.grid = self.root/'grid.json'
        self.grid.write_text(json.dumps({'features':[{'properties':{'id':'c1'},
            'geometry':{'type':'Polygon','coordinates':[[[-46.65,-23.56],[-46.64,-23.56],
                [-46.64,-23.55],[-46.65,-23.55],[-46.65,-23.56]]]}}]}))
        self.known = self.root/'known.csv'
        self.known.write_text('id\n1\n')
        self.checkpoint = self.root/'checkpoint.sqlite'
        self.output = self.root/'output'
        self.credentials = Mock(return_value={'access_token':'test-only','expires_at':10**12})
        self.renew = Mock(return_value=True)

    def response(self, status=200, segments=None, headers=None):
        body = {'segments':segments if segments is not None else []}
        raw = json.dumps(body).encode()
        r = Mock(status_code=status,content=raw,headers=headers or {},url='https://www.strava.com/api/v3/segments/explore?bounds=test')
        r.json.return_value = body
        return r

    def execute(self, responses=(), **kwargs):
        session = Mock(headers={})
        session.get.side_effect = responses
        with patch('src.ingest.strava_explore.requests.Session') as factory:
            factory.return_value.__enter__.return_value = session
            result = run(self.grid,self.known,self.checkpoint,self.output,self.credentials,self.renew,**kwargs)
        return result,session

    def test_plan_and_offline_do_not_load_credentials(self):
        self.assertEqual(build_plan(self.grid)[0][2],'-23.5600000000,-46.6500000000,-23.5500000000,-46.6400000000')
        status,session = self.execute(offline=True)
        self.assertEqual(status['consultas_planejadas'],2)
        session.get.assert_not_called()
        self.credentials.assert_not_called()

    def test_resume_empty_results_and_deduplication(self):
        status,_ = self.execute([self.response(segments=[{'id':1},{'id':2}])],max_requests=1)
        self.assertEqual(status['concluidas'],1)
        status,session = self.execute([self.response(segments=[{'id':2},{'id':3}])])
        self.assertEqual((status['concluidas'],status['ids_unicos'],status['novos_ids']),(2,3,2))
        self.assertEqual(session.get.call_count,1)
        status,session = self.execute([])
        session.get.assert_not_called()
        self.assertEqual(status['pendentes'],0)

    def test_empty_is_completed_but_403_is_pending(self):
        status,_ = self.execute([self.response(),self.response(status=403)])
        self.assertEqual(status['concluidas'],1)
        status,_ = self.execute([self.response()])
        self.assertEqual(status['concluidas'],2)

    def test_quota_persists_raw_and_prevents_new_calls(self):
        response = self.response(headers={'X-ReadRateLimit-Limit':'100,1000','X-ReadRateLimit-Usage':'100,1000'})
        self.execute([response])
        with closing(sqlite3.connect(self.checkpoint)) as db:
            body,sha,deadline = db.execute('SELECT body,sha256,resume_after FROM responses').fetchone()
            self.assertEqual(hashlib.sha256(body).hexdigest(),sha)
            self.assertTrue(deadline)
        _,session = self.execute([])
        session.get.assert_not_called()

    def test_401_retry_and_malformed_response_remain_pending(self):
        bad = self.response()
        bad.json.return_value = {'message':'invalid'}
        status,session = self.execute([self.response(401),bad])
        self.renew.assert_called_once()
        self.assertEqual(session.get.call_count,2)
        self.assertEqual(status['concluidas'],0)
        with closing(sqlite3.connect(self.checkpoint)) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM responses').fetchone()[0],2)

    def test_changed_input_and_lock_are_rejected(self):
        self.execute(offline=True)
        self.known.write_text('id\n9\n')
        with self.assertRaises(ValueError):
            self.execute(offline=True)
        with exclusive_lock(self.root/'test.lock'):
            with self.assertRaises(RuntimeError):
                with exclusive_lock(self.root/'test.lock'):
                    pass

    def test_request_limit_avoids_unused_refresh_after_401(self):
        status, session = self.execute([self.response(401)],max_requests=1)
        self.assertEqual(session.get.call_count,1)
        self.renew.assert_not_called()
        self.assertEqual(status['concluidas'],0)


if __name__ == '__main__':
    unittest.main()
