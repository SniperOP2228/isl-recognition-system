"""
Lightweight Test Runner for Core Pipeline Verification
Runs test cases without requiring third-party testing frameworks.
"""

import sys
import os
import traceback

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from tests.test_pipeline import (
    TestNormalization,
    TestDeepLearningModels,
    TestTemporalSmootherAndEdgeCases,
    TestRealTimePredictorEdgeCases
)
from tests.test_backend_api import TestBackendAPI

def run_suite():
    print("=" * 65)
    print("RUNNING ISL RECOGNITION AUTOMATED TEST SUITE")
    print("=" * 65)
    
    test_classes = [
        TestNormalization,
        TestDeepLearningModels,
        TestTemporalSmootherAndEdgeCases,
        TestRealTimePredictorEdgeCases,
        TestBackendAPI
    ]
    
    passed = 0
    failed = 0
    
    for cls in test_classes:
        instance = cls()
        test_methods = [m for m in dir(instance) if m.startswith("test_")]
        print(f"\n[CLASS] {cls.__name__} ({len(test_methods)} tests):")
        
        for m_name in test_methods:
            method = getattr(instance, m_name)
            doc = method.__doc__ or m_name
            try:
                method()
                print(f"  [PASS] {m_name:<40} : {doc.strip()}")
                passed += 1
            except Exception as e:
                print(f"  [FAIL] {m_name:<40} : {doc.strip()}")
                traceback.print_exc()
                failed += 1

    print("\n" + "=" * 65)
    print(f"TEST RESULTS: {passed} PASSED | {failed} FAILED | TOTAL: {passed + failed}")
    print("=" * 65)
    return 0 if failed == 0 else 1

if __name__ == "__main__":
    sys.exit(run_suite())
