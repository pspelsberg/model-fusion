import unittest
from demo_project.rate_limiter import TokenBucketRateLimiter
import time
import threading

class TestTokenBucketRateLimiter(unittest.TestCase):
    def setUp(self):
        self.rate_limiter = TokenBucketRateLimiter(rate=1.0, capacity=5.0)

    def test_initial_capacity(self):
        self.assertAlmostEqual(self.rate_limiter.get_tokens(), 5.0, delta=0.25)

    def test_allow_request_success(self):
        self.assertTrue(self.rate_limiter.allow_request(3.0))
        self.assertAlmostEqual(self.rate_limiter.get_tokens(), 2.0, delta=0.25)

    def test_rate_limit_exceeded(self):
        self.assertTrue(self.rate_limiter.allow_request(5.0))
        self.assertFalse(self.rate_limiter.allow_request(1.0))
        self.assertAlmostEqual(self.rate_limiter.get_tokens(), 0.0, delta=0.25)

    def test_token_refill(self):
        self.rate_limiter.allow_request(5.0)
        time.sleep(1.5)
        self.rate_limiter.allow_request(1.0)
        self.assertAlmostEqual(self.rate_limiter.get_tokens(), 0.5, delta=0.25)

    def test_invalid_parameters(self):
        """Testet, dass ungültige Initialisierungs- und Anfragedaten ValueErrors auslösen."""
        with self.assertRaises(ValueError):
            TokenBucketRateLimiter(rate=0.0, capacity=5.0)
        with self.assertRaises(ValueError):
            TokenBucketRateLimiter(rate=1.0, capacity=-2.0)
        with self.assertRaises(ValueError):
            self.rate_limiter.allow_request(0.0)
        with self.assertRaises(ValueError):
            self.rate_limiter.allow_request(-1.5)

    def test_thread_safety(self):
        def consume_tokens():
            for _ in range(10):
                self.rate_limiter.allow_request(0.5)

        threads = [threading.Thread(target=consume_tokens) for _ in range(5)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        self.assertGreaterEqual(self.rate_limiter.get_tokens(), 0.0)

if __name__ == '__main__':
    unittest.main()

