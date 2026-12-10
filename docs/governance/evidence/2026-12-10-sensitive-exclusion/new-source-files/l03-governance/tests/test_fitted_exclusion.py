"""Post-build checks; explicitly opt in only after the fitting gate clears."""
import copy
import os
import unittest
from unittest.mock import patch

import numpy as np

from lab import audit, data, decider, form, scorer, train
from test_sensitive_exclusion import FakeHTTP, FakeRedis


@unittest.skipUnless(os.environ.get('RUN_FITTED_EXCLUSION_TESTS') == '1',
                     'requires freshly built variant artifacts after the fitting gate')
class FittedExclusionTests(unittest.TestCase):
    def test_artifact_contract_and_full_dataset_invariance_with_positive_control(self):
        rows = data.load_rows()
        X = np.array([[row[f] for f in data.MODEL_FEATURES] for row in rows])
        altered = [dict(row, age=99 if row['age'] != 99 else 18,
                        personal_status_sex=4 if row['personal_status_sex'] != 4 else 1,
                        foreign_worker=2 if row['foreign_worker'] != 2 else 1) for row in rows]
        changed_audit_X = np.array([[row[f] for f in data.MODEL_FEATURES] for row in altered])
        np.testing.assert_array_equal(X, changed_audit_X)
        positive = X.copy()
        duration, amount = (data.MODEL_FEATURES.index(f) for f in ('duration', 'amount'))
        positive[:, duration] = np.where(X[:, duration] < 48, 72, 4)
        positive[:, amount] = np.where(X[:, amount] < 10000, 20000, 250)
        self.assertEqual(X.shape, (1000, 17))
        self.assertFalse(set(data.MODEL_FEATURES) & set(data.AUDIT_ONLY_FEATURES))
        categorical = [i for i, f in enumerate(data.MODEL_FEATURES) if f in data.LABELS]
        numeric = [i for i, f in enumerate(data.MODEL_FEATURES) if f in data.NUMERIC]
        for name, model in scorer.MODELS.items():
            with self.subTest(model=name):
                self.assertEqual(model.n_features_in_, 17)
                self.assertEqual(scorer.CARD[name]['version'], train.VERSIONS[name])
                self.assertNotEqual(scorer.CARD[name]['version'], name + '-2026.11.0')
                self.assertEqual(scorer.CARD[name]['model_features'], data.MODEL_FEATURES)
                self.assertEqual(scorer.CARD[name]['audit_only_features'], list(data.AUDIT_ONLY_FEATURES))
                np.testing.assert_array_equal(model.classes_, [0, 1])
                if name == 'gbm':
                    self.assertEqual(model.categorical_features, categorical)
                else:
                    transforms = model.named_steps['columntransformer'].transformers
                    self.assertEqual(transforms[0][2], categorical)
                    self.assertEqual(transforms[1][2], numeric)
                probabilities = model.predict_proba(X)
                self.assertTrue(np.isfinite(probabilities).all())
                np.testing.assert_array_equal(probabilities, model.predict_proba(changed_audit_X))
                self.assertTrue(np.any(probabilities != model.predict_proba(positive)),
                                'included-input positive control must change a fitted prediction')

    def test_real_models_decider_results_reasons_and_audit_retention(self):
        for name, level in (('gbm', 1), ('scorecard', 3)):
            for row in data.load_rows()[:8]:
                original = {f: row[f] for f in data.FEATURES}
                altered = dict(original, age=99,
                               personal_status_sex=4 if original['personal_status_sex'] != 4 else 1,
                               foreign_worker=2 if original['foreign_worker'] != 2 else 1)
                results = []
                for values in (original, altered):
                    application = form.Application(applicant_ref='A00000001', form_version='2026.11',
                                                   answers=data.to_answers(values))
                    collected = form.to_codes(application.answers.model_dump())
                    redis, http, captured = FakeRedis(collected), FakeHTTP(), []
                    with patch.object(decider, 'REDIS', redis), \
                         patch.object(decider, 'degradation_level', return_value=level), \
                         patch.object(decider, 'fault_on', return_value=False), \
                         patch.object(scorer, 'degradation_level', return_value=level), \
                         patch.object(scorer, 'fault_on', return_value=False), \
                         patch.object(audit, 'append', side_effect=lambda conn, r: captured.append(copy.deepcopy(r))):
                        decider.process(None, http, 'synthetic-fitted-application')
                    self.assertEqual(redis.record['status'], 'decided')
                    self.assertEqual(redis.record['model_version'], train.VERSIONS[name])
                    self.assertEqual(set(http.calls[0]['features']), set(data.MODEL_FEATURES))
                    self.assertEqual(captured[0]['features']['audit_only'],
                                     {f: collected[f] for f in data.AUDIT_ONLY_FEATURES})
                    self.assertTrue(all(reason.split(':')[0] not in
                                        {data.QUESTIONS[f] for f in data.AUDIT_ONLY_FEATURES}
                                        for reason in captured[0]['reasons']))
                    results.append((redis.record['p_good'], redis.record['decision'],
                                    redis.record['letter'], captured[0]['reasons']))
                self.assertEqual(results[0], results[1])


if __name__ == '__main__':
    unittest.main()
