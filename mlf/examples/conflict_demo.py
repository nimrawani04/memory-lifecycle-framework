"""Run dynamic-update and conditional-memory scenarios offline."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from mlf import (
    Claim,
    Experience,
    MLFConfig,
    MemoryLifecycleEngine,
    RetrievalQuery,
    StaticFactChecker,
)


def add_repeated(engine, text, claim, count=2, salience=1.0):
    for _ in range(count):
        result = engine.ingest(
            Experience(text, salience, claim, user_id=engine.user_id)
        )
        print(
            f"t={result.time:02d} episodes={len(engine.active_episodes):02d} "
            f"beliefs={len(engine.active_beliefs):02d} conflicts="
            f"{[item.conflict_type.value for item in result.conflicts]} "
            f"confidence={[round(b.confidence, 3) for b in engine.active_beliefs]}"
        )


def main():
    config = MLFConfig(consolidation_interval=1, eta_skeptic=0.40)
    server_8080 = Claim("server", "port", "8080", valid_from=0)
    server_9090 = Claim("server", "port", "9090", valid_from=10)
    morning_tea = Claim("user", "beverage", "tea", conditions=(("time", "morning"),))
    evening_coffee = Claim(
        "user", "beverage", "coffee", conditions=(("time", "evening"),)
    )
    engine = MemoryLifecycleEngine(
        config,
        user_id="demo-user",
        fact_checker=StaticFactChecker(
            supported=[server_8080, server_9090, morning_tea, evening_coffee],
            source="demo-trusted-source",
        ),
    )

    print("Dynamic update: server port 8080 -> 9090")
    add_repeated(
        engine,
        "production server runs on port 8080",
        server_8080,
    )
    add_repeated(
        engine,
        "production server runs on port 9090",
        server_9090,
        count=5,
        salience=0.9,
    )

    print("\nConditional retrieval: morning beverage")
    add_repeated(
        engine,
        "user prefers tea in the morning",
        morning_tea,
    )
    print(engine.retrieve(RetrievalQuery("user beverage", conditions=(("time", "morning"),))))

    print("\nSnapshot")
    print(engine.snapshot())


if __name__ == "__main__":
    main()
