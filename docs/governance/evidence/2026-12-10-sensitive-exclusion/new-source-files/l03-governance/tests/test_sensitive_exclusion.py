"""Contract tests only: fake estimators, synthetic records, no fitting or live I/O."""
import copy
import io
import json
import tempfile
import unittest
from contextlib import nullcontext, redirect_stdout
from pathlib import Path
from unittest.mock import patch

import numpy as np
from fastapi.testclient import TestClient
from pydantic import ValidationError

from lab import audit, batch, card, data, decider, form, scorer, train

FIXTURES = Path(__file__).parent / 'fixtures'
LEGACY = json.loads((FIXTURES / 'legacy-audit-record.json').read_text())
FULL = LEGACY['record']['features']


class RecordingEstimator:
    """Deterministic arithmetic probe, not a trained credit model."""
    fits = []

    def __init__(self):
        self.calls = []

    def fit(self, X, y):
        assert X.shape[1] == 17
        self.fits.append((X.copy(), y.copy()))
        return self

    def predict_proba(self, X):
        values = np.asarray(X, dtype=float)
        assert values.ndim == 2 and values.shape[1] == 17
        self.calls.append(values.copy())
        p = np.clip(0.75 - .02 * values[:, data.MODEL_FEATURES.index('duration')]
                    - .00001 * values[:, data.MODEL_FEATURES.index('amount')], .01, .99)
        return np.column_stack((1 - p, p))


class FakeRedis:
    def __init__(self, full):
        self.record = {'features': json.dumps(full), 'submitted_at': '1',
                       'applicant_ref': 'A00000001', 'form_version': '2026.11'}
        self.book = []

    def hgetall(self, key):
        return self.record.copy()

    def hset(self, key, mapping):
        self.record.update(mapping)

    def expire(self, key, seconds):
        pass

    def lpush(self, key, value):
        assert key == 'book'
        self.book.insert(0, value)

    def ltrim(self, key, start, end):
        self.book = self.book[start:end + 1]

    def zadd(self, key, mapping):
        pass

    def lrange(self, key, start, end):
        assert key == 'book'
        return self.book


class FakeHTTP:
    def __init__(self):
        self.calls = []

    def post(self, url, json):
        self.calls.append(copy.deepcopy(json))
        output = scorer.score_batch(scorer.Batch(**json)) if url.endswith('/score_batch') \
            else scorer.score(scorer.Features(**json))

        class Reply:
            def raise_for_status(self):
                return self

            def json(self):
                return output

        return Reply()


class Cursor(list):
    def fetchone(self):
        return self[0] if self else None

    def fetchall(self):
        return list(self)


class AuditFixtureConnection:
    """Read/update adapter for the existing audit API, never a live database."""
    def __init__(self, record, record_hash=None, chain_hash=None):
        self.record = copy.deepcopy(record)
        self.record.update(salt=bytes.fromhex(LEGACY['salt_hex']), erased_at=None)
        rh = record_hash or audit.record_hash(self.record['salt'], record)
        ch = chain_hash or audit.chain_hash(1, record['app_id'], record['recorded_at'], rh, audit.GENESIS)
        self.chain = (1, record['app_id'], record['recorded_at'], rh, audit.GENESIS, ch)
        self.erasure_sql = None

    def transaction(self):
        return nullcontext()

    def execute(self, sql, args=()):
        if sql == 'SELECT * FROM audit_chain ORDER BY seq':
            return Cursor([self.chain])
        if 'FROM decisions WHERE app_id = %s' in sql:
            return Cursor([tuple(self.record[k] for k in audit.HASHED + ('salt', 'erased_at'))])
        if sql.startswith('SELECT seq, record_hash FROM audit_chain'):
            return Cursor([(1, self.chain[3])])
        if sql.startswith('SELECT app_id, recorded_at FROM decisions WHERE applicant_ref'):
            return Cursor([(self.record['app_id'], self.record['recorded_at'])])
        if sql.startswith('UPDATE decisions SET'):
            self.erasure_sql = sql
            for key in ('applicant_ref', 'features', 'reasons', 'letter', 'p_good', 'salt'):
                assert key + ' = NULL' in sql
                self.record[key] = None
            self.record['erased_at'] = args[0]
            return Cursor()
        raise AssertionError('unexpected database operation: ' + sql)


class SensitiveExclusionTests(unittest.TestCase):
    def test_collection_contract_matches_pinned_baseline_exactly(self):
        expected = json.loads((FIXTURES / 'baseline-form-schema.json').read_text())
        self.assertEqual(form.Application.model_json_schema(), expected)
        self.assertEqual(len(data.FEATURES), 20)
        self.assertEqual(len(data.MODEL_FEATURES), 17)
        self.assertEqual(set(data.FEATURES) - set(data.MODEL_FEATURES),
                         {'age', 'personal_status_sex', 'foreign_worker'})
        answers = data.to_answers(FULL)
        valid = {'applicant_ref': 'A00000001', 'form_version': '2026.11', 'answers': answers}
        self.assertEqual(form.to_codes(form.Application(**valid).answers.model_dump()), FULL)
        for field in data.AUDIT_ONLY_FEATURES:
            missing = copy.deepcopy(valid)
            del missing['answers'][field]
            with self.subTest(field=field), self.assertRaises(ValidationError):
                form.Application(**missing)
        invalid = copy.deepcopy(valid)
        invalid['answers']['age'] = 17
        with self.assertRaises(ValidationError):
            form.Application(**invalid)

    def test_scorer_http_requires_exact_model_fields(self):
        inputs = data.model_inputs(FULL)
        probe = RecordingEstimator()
        with patch.object(scorer, '_model', return_value=('gbm', probe)), TestClient(scorer.app) as client:
            self.assertEqual(client.post('/score', json={'features': inputs}).status_code, 200)
            self.assertEqual(client.post('/score_batch', json={'rows': [inputs]}).status_code, 200)
            for field in data.AUDIT_ONLY_FEATURES:
                extra = dict(inputs, **{field: FULL[field]})
                self.assertEqual(client.post('/score', json={'features': extra}).status_code, 422)
                self.assertEqual(client.post('/score_batch', json={'rows': [extra]}).status_code, 422)
            self.assertEqual(client.post('/score', json={'features': inputs, 'audit_only': {}}).status_code, 422)
            self.assertEqual(client.post('/score_batch', json={'rows': [inputs], 'audit_only': {}}).status_code, 422)
            missing = dict(inputs)
            del missing['amount']
            self.assertEqual(client.post('/score', json={'features': missing}).status_code, 422)
        self.assertEqual(len(probe.calls), 2)

    def test_both_model_paths_invariant_to_audit_values_and_retain_them(self):
        for name, level in (('gbm', 1), ('scorecard', 3)):
            original = dict(FULL, duration=4, amount=250)
            changed = dict(original, age=99, personal_status_sex=4, foreign_worker=2)
            snapshots = []
            for full in (original, changed):
                redis, http, captured = FakeRedis(full), FakeHTTP(), []
                probes = {'gbm': RecordingEstimator(), 'scorecard': RecordingEstimator()}
                metadata = {k: {'version': v} for k, v in train.VERSIONS.items()}
                with patch.object(decider, 'REDIS', redis), \
                     patch.object(decider, 'degradation_level', return_value=level), \
                     patch.object(decider, 'fault_on', return_value=False), \
                     patch.object(scorer, 'degradation_level', return_value=level), \
                     patch.object(scorer, 'fault_on', return_value=False), \
                     patch.object(scorer, 'MODELS', probes), patch.object(scorer, 'CARD', metadata), \
                     patch.object(audit, 'append', side_effect=lambda conn, row: captured.append(copy.deepcopy(row))):
                    decider.process(None, http, 'synthetic-application')
                self.assertEqual(redis.record['status'], 'decided')
                self.assertEqual(redis.record['model_version'], train.VERSIONS[name])
                self.assertEqual(set(http.calls[0]['features']), set(data.MODEL_FEATURES))
                self.assertEqual(json.loads(redis.book[0]), data.model_inputs(full))
                self.assertEqual(captured[0]['features']['format'], data.AUDIT_FEATURE_FORMAT)
                self.assertEqual(captured[0]['features']['audit_only'],
                                 {f: full[f] for f in data.AUDIT_ONLY_FEATURES})
                snapshots.append((http.calls, redis.record['p_good'], redis.record['decision'],
                                  redis.record['letter'], captured[0]))
            with self.subTest(model=name):
                self.assertEqual(snapshots[0][:4], snapshots[1][:4])
                self.assertNotEqual(snapshots[0][4]['features']['audit_only'],
                                    snapshots[1][4]['features']['audit_only'])

    def test_both_assessment_paths_use_only_model_reasons_with_positive_control(self):
        for name, level in (('gbm', 1), ('scorecard', 3)):
            probe = RecordingEstimator()
            row = data.model_inputs(dict(FULL, duration=60, amount=18000))
            values = [row[f] for f in data.MODEL_FEATURES]
            with patch.object(scorer, 'degradation_level', return_value=level), \
                 patch.object(scorer, 'fault_on', return_value=False), \
                 patch.object(scorer, 'MODELS', {name: probe}), \
                 patch.object(scorer, 'CARD', {name: {'version': train.VERSIONS[name]}}):
                result = scorer.score(scorer.Features(features=row))
            probability, reasons = result['p_good'], result['reasons']
            self.assertEqual(result['model_version'], train.VERSIONS[name])
            self.assertTrue(reasons, name)
            self.assertTrue(all(reason.split(':')[0] not in
                                {data.QUESTIONS[f] for f in data.AUDIT_ONLY_FEATURES} for reason in reasons))
            changed = data.model_inputs(dict(FULL, duration=4, amount=250))
            improved, _, _ = scorer.assess(probe, [changed[f] for f in data.MODEL_FEATURES])
            self.assertGreater(improved, probability)
            with self.assertRaises(ValueError):
                scorer.assess(probe, [FULL[f] for f in data.FEATURES])

    def test_batch_validates_book_before_sending(self):
        redis, http = FakeRedis(FULL), FakeHTTP()
        redis.book = [json.dumps(data.model_inputs(FULL))]
        with patch.object(batch, 'REDIS', redis), patch.object(batch, 'fault_on', return_value=False), \
             patch.object(scorer, '_model', return_value=('gbm', RecordingEstimator())):
            batch.run_once(http)
            self.assertEqual(set(http.calls[0]['rows'][0]), set(data.MODEL_FEATURES))
            http.calls.clear()
            redis.book = [json.dumps(FULL)]
            with self.assertRaises(ValueError):
                batch.run_once(http)
            self.assertEqual(http.calls, [])

    def test_training_and_cards_select_17_columns_without_fitting_models(self):
        RecordingEstimator.fits.clear()
        with tempfile.TemporaryDirectory() as directory:
            location = Path(directory)
            with patch.object(train, 'MODELS_DIR', location), \
                 patch.object(train, 'make_models', side_effect=lambda: (RecordingEstimator(), RecordingEstimator())), \
                 patch.object(train.joblib, 'dump'), \
                 patch.object(train, 'train_test_split', wraps=train.train_test_split) as split, \
                 redirect_stdout(io.StringIO()):
                train.main()
            self.assertEqual(split.call_args.kwargs['test_size'], .2)
            self.assertEqual(split.call_args.kwargs['random_state'], 7)
            self.assertIn('stratify', split.call_args.kwargs)
            metadata = json.loads((location / 'models.json').read_text())
            for name in ('gbm', 'scorecard'):
                self.assertEqual(metadata[name]['model_features'], data.MODEL_FEATURES)
                self.assertEqual(metadata[name]['audit_only_features'], list(data.AUDIT_ONLY_FEATURES))
                self.assertNotEqual(metadata[name]['version'], name + '-2026.11.0')
                self.assertEqual(metadata[name]['train_rows'], 800)
                self.assertEqual(metadata[name]['test_rows'], 200)
            self.assertEqual([x.shape for x, _ in RecordingEstimator.fits], [(800, 17), (800, 17)])
            for name in ('gbm', 'scorecard'):
                RecordingEstimator.fits.clear()
                output = io.StringIO()
                with patch.object(card, 'MODELS_DIR', location), \
                     patch.object(card, 'clone', side_effect=lambda model: RecordingEstimator()), \
                     patch.object(card.joblib, 'load', return_value=RecordingEstimator()), \
                     patch.object(card, 'StratifiedKFold', wraps=card.StratifiedKFold) as folds, \
                     redirect_stdout(output):
                    card.main(name)
                folds.assert_called_once_with(n_splits=5, shuffle=True, random_state=7)
                self.assertEqual([x.shape for x, _ in RecordingEstimator.fits], [(800, 17)] * 5)
                self.assertIn('by age', output.getvalue())
                self.assertIn('by personal status and sex', output.getvalue())
                self.assertIn('by foreign worker', output.getvalue())
                self.assertIn('female, single', output.getvalue())
            self.assertEqual((scorer.APPROVE_AT, scorer.DECLINE_BELOW), (.65, .45))

    def test_legacy_flat_audit_hash_chain_and_display_are_unchanged(self):
        salt = bytes.fromhex(LEGACY['salt_hex'])
        self.assertEqual(audit.record_hash(salt, LEGACY['record']), LEGACY['record_hash'])
        conn = AuditFixtureConnection(LEGACY['record'], LEGACY['record_hash'], LEGACY['chain_hash'])
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertTrue(audit.verify(conn, '1:' + LEGACY['chain_hash']))
            audit.show(conn, LEGACY['record']['app_id'])
        self.assertIn('answers', output.getvalue())
        self.assertIn('Age (years)', output.getvalue())
        self.assertIn('matches what was recorded', output.getvalue())

    def test_new_audit_hash_covers_both_groups_and_erasure_clears_both(self):
        record = copy.deepcopy(LEGACY['record'])
        record['features'] = data.audit_features(FULL)
        conn = AuditFixtureConnection(record)
        with redirect_stdout(io.StringIO()):
            self.assertTrue(audit.verify(conn))
        original_hash = conn.chain[3]
        for group, field in (('model_inputs', 'amount'), ('audit_only', 'age')):
            tampered = copy.deepcopy(record)
            tampered['features'][group][field] += 1
            self.assertNotEqual(audit.record_hash(conn.record['salt'], tampered), original_hash)
            broken = AuditFixtureConnection(record)
            broken.record['features'] = tampered['features']
            with redirect_stdout(io.StringIO()):
                self.assertFalse(audit.verify(broken))
        output = io.StringIO()
        with redirect_stdout(output):
            audit.show(conn, record['app_id'])
        self.assertIn('model inputs', output.getvalue())
        self.assertIn('audit only (excluded from scoring)', output.getvalue())
        with patch.object(audit.time, 'time', return_value=2000000000), redirect_stdout(io.StringIO()):
            audit.erase(conn, record['applicant_ref'])
            self.assertTrue(audit.verify(conn))
        self.assertIsNone(conn.record['features'])
        self.assertIsNone(conn.record['salt'])
        self.assertEqual(conn.chain[3], original_hash)


if __name__ == '__main__':
    unittest.main()
