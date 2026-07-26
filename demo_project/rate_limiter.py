import threading
import time

class TokenBucketRateLimiter:
    """
    Thread-sicherer Rate Limiter basierend auf dem Token-Bucket-Algorithmus.
    
    :param rate: Auffüll-Rate (Tokens pro Sekunde). Muss > 0 sein.
    :param capacity: Maximale Token-Kapazität des Eimers. Muss > 0 sein.
    """
    def __init__(self, rate: float, capacity: float):
        if rate <= 0:
            raise ValueError("Rate muss strikt positiv sein (> 0).")
        if capacity <= 0:
            raise ValueError("Kapazität muss strikt positiv sein (> 0).")

        self.rate = float(rate)
        self.capacity = float(capacity)
        self.tokens = float(capacity)
        self.last_checked = time.monotonic()
        self.lock = threading.Lock()

    def allow_request(self, tokens: float = 1.0) -> bool:
        """
        Prüft, ob genügend Tokens verfügbar sind, und zieht diese gegebenenfalls ab.
        
        :param tokens: Anzahl der benötigten Tokens. Muss > 0 sein.
        :return: True, wenn die Anfrage erlaubt wird, sonst False.
        """
        if tokens <= 0:
            raise ValueError("Anzahl anzufordernder Tokens muss > 0 sein.")

        with self.lock:
            self._refill_tokens()
            if self.tokens >= tokens:
                self.tokens -= tokens
                return True
            return False

    def get_tokens(self) -> float:
        """Gibt den aktuellen Stand der verfügbaren Tokens zurück."""
        with self.lock:
            self._refill_tokens()
            return self.tokens

    def _refill_tokens(self):
        """Aktualisiert die Tokens basierend auf der seit dem letzten Check vergangenen Zeit."""
        now = time.monotonic()
        time_passed = now - self.last_checked
        self.tokens = min(self.tokens + time_passed * self.rate, self.capacity)
        self.last_checked = now

