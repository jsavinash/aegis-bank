from aegis.ai.drift import ChampionChallenger, Contender, DriftDetector
from aegis.ai.training import LogisticModel, TrainExample


def _model(positive: bool) -> LogisticModel:
    model = LogisticModel()
    model.fit(
        [
            TrainExample(features={"x": 1.0}, label=1.0 if positive else 0.0),
            TrainExample(features={"x": 0.0}, label=0.0 if positive else 1.0),
        ]
    )
    return model


def test_drift_detects_shift() -> None:
    detector = DriftDetector()
    detector.fit([{"x": 0.0}, {"x": 0.1}])
    assert detector.drift([{"x": 0.0}, {"x": 0.1}]) < 0.05
    assert detector.drift([{"x": 1.0}, {"x": 1.0}]) > 0.5


def test_champion_challenger_shadow_and_promote() -> None:
    cc = ChampionChallenger(
        champion=Contender("champ", _model(True)),
        challengers=[Contender("chal", _model(False))],
    )
    scores = cc.shadow({"x": 1.0})
    assert set(scores) == {"champ", "chal"}
    cc.promote("chal")
    assert cc.champion.name == "chal"
    assert any(c.name == "champ" for c in cc.challengers)
