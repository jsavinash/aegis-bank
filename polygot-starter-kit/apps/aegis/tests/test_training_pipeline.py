from aegis.ai.metrics import accuracy, classification_metrics, confusion, f1, precision, recall
from aegis.ai.pipeline import Dataset, TrainingPipeline
from aegis.ai.training import TrainExample


def test_confusion_and_metrics() -> None:
    y_true = [1, 1, 0, 0]
    y_pred = [1, 0, 0, 0]
    assert confusion(y_true, y_pred) == (2, 0, 1, 1)
    assert accuracy(y_true, y_pred) == 0.75
    assert precision(y_true, y_pred) == 1.0
    assert recall(y_true, y_pred) == 0.5
    assert f1(y_true, y_pred) == round(2 * 1.0 * 0.5 / 1.5, 4)


def test_dataset_split_deterministic() -> None:
    ds = Dataset(
        examples=[TrainExample(features={"x": float(i)}, label=float(i % 2)) for i in range(10)]
    )
    train_a, test_a = ds.split(0.2)
    train_b, test_b = ds.split(0.2)
    assert len(test_a) == 2
    assert [e.features for e in test_a] == [e.features for e in test_b]


def test_pipeline_trains_evaluates_registers() -> None:
    examples = [
        TrainExample(features={"x": 1.0}, label=1.0),
        TrainExample(features={"x": 0.9}, label=1.0),
        TrainExample(features={"x": 0.0}, label=0.0),
        TrainExample(features={"x": 0.1}, label=0.0),
    ]
    pipeline = TrainingPipeline()
    report = pipeline.run("demo", Dataset(examples))
    assert report.metrics["accuracy"] == 1.0
    assert pipeline.registry.get("demo@1") is not None
    assert pipeline.registry.metrics("demo@1")["accuracy"] == 1.0
    second = pipeline.run("demo", Dataset(examples))
    assert second.version == 2


def test_classification_metrics_empty() -> None:
    assert classification_metrics([], []) == {
        "accuracy": 0.0,
        "precision": 0.0,
        "recall": 0.0,
        "f1": 0.0,
    }
