from rate_limit import LIMIT_PER_WINDOW, check_rate_limit


# Exemple : un faux Redis en mémoire, avec juste ce que le limiteur utilise (pipeline, INCR, EXPIRE)
class FakeRedis:
    def __init__(self) -> None:
        self.counters: dict[str, int] = {}
        self.ttls: dict[str, int] = {}

    def pipeline(self) -> "FakePipeline":
        return FakePipeline(self)


# Exemple : la pipeline note les commandes et les exécute ensemble, comme redis-py
class FakePipeline:
    def __init__(self, redis: FakeRedis) -> None:
        self._redis = redis
        self._commands: list[tuple[str, str, int]] = []

    def incr(self, key: str) -> None:
        self._commands.append(("incr", key, 0))

    def expire(self, key: str, seconds: int) -> None:
        self._commands.append(("expire", key, seconds))

    def execute(self) -> list:
        results = []
        for name, key, seconds in self._commands:
            if name == "incr":
                self._redis.counters[key] = self._redis.counters.get(key, 0) + 1
                results.append(self._redis.counters[key])
            else:
                self._redis.ttls[key] = seconds
                results.append(True)
        return results


# Bien : la 101e requête de la minute est refusée, avec le nombre de secondes avant la minute suivante
def test_the_101st_request_is_refused_with_retry_after():
    redis = FakeRedis()
    answers = [check_rate_limit(redis, "partner-a", now=120.0 + i * 0.1) for i in range(LIMIT_PER_WINDOW)]
    assert all(allowed for allowed, _ in answers)

    allowed, retry_after = check_rate_limit(redis, "partner-a", now=157.0)

    assert allowed is False
    assert retry_after == 23
    assert redis.ttls["ratelimit:partner-a:2"] == 120


# Bien : quatre instances qui partagent le même Redis comptent ensemble, chaque clé d'API a son compteur
def test_instances_share_the_counter_and_keys_are_separate():
    redis = FakeRedis()
    for i in range(LIMIT_PER_WINDOW):
        instance_now = 60.0 + (i % 4)
        assert check_rate_limit(redis, "partner-a", now=instance_now)[0] is True

    assert check_rate_limit(redis, "partner-a", now=65.0)[0] is False
    assert check_rate_limit(redis, "partner-b", now=65.0)[0] is True


# Exemple : la limite de la fenêtre fixe, jusqu'à 200 requêtes acceptées autour du changement de minute
def test_fixed_window_accepts_a_burst_around_the_minute_change():
    redis = FakeRedis()
    before = [check_rate_limit(redis, "partner-a", now=59.5)[0] for _ in range(LIMIT_PER_WINDOW)]
    after = [check_rate_limit(redis, "partner-a", now=60.0)[0] for _ in range(LIMIT_PER_WINDOW)]

    assert sum(before) + sum(after) == 200
