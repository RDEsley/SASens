import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from datasets import Dataset
from sklearn.model_selection import train_test_split
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    DataCollatorWithPadding,
    Trainer,
    TrainingArguments,
)

from app.model_registry import VERSIONS_DIR, register_version

LABEL_TO_ID = {"negativo": 0, "neutro": 1, "positivo": 2}
ID_TO_LABEL = {value: key for key, value in LABEL_TO_ID.items()}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Retrain sentiment model from exported feedback.")
    parser.add_argument(
        "--dataset-path",
        required=True,
        help="Path to JSONL dataset exported from /training/export.",
    )
    parser.add_argument(
        "--base-model",
        default="cardiffnlp/twitter-xlm-roberta-base-sentiment",
        help="Base model to fine-tune.",
    )
    parser.add_argument("--epochs", type=int, default=2, help="Number of epochs.")
    parser.add_argument("--batch-size", type=int, default=8, help="Train/eval batch size.")
    parser.add_argument("--learning-rate", type=float, default=2e-5, help="Learning rate.")
    return parser.parse_args()


def load_jsonl(path: Path) -> list[dict]:
    samples: list[dict] = []
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            row = json.loads(line)
            label = row.get("label")
            text = row.get("text", "").strip()
            if not text or label not in LABEL_TO_ID:
                continue
            samples.append({"text": text, "label": LABEL_TO_ID[label]})
    return samples


def main() -> None:
    args = parse_args()
    dataset_path = Path(args.dataset_path)
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset nao encontrado: {dataset_path}")

    rows = load_jsonl(dataset_path)
    if len(rows) < 20:
        raise ValueError("Dataset muito pequeno. Colete pelo menos 20 amostras para re-treino.")

    train_rows, eval_rows = train_test_split(rows, test_size=0.2, random_state=42, shuffle=True)
    train_dataset = Dataset.from_list(train_rows)
    eval_dataset = Dataset.from_list(eval_rows)

    tokenizer = AutoTokenizer.from_pretrained(args.base_model)
    model = AutoModelForSequenceClassification.from_pretrained(
        args.base_model,
        num_labels=3,
        label2id=LABEL_TO_ID,
        id2label=ID_TO_LABEL,
    )

    def tokenize_batch(batch: dict) -> dict:
        return tokenizer(batch["text"], truncation=True)

    train_dataset = train_dataset.map(tokenize_batch, batched=True)
    eval_dataset = eval_dataset.map(tokenize_batch, batched=True)

    version = datetime.now(tz=timezone.utc).strftime("v%Y%m%d_%H%M%S")
    output_dir = VERSIONS_DIR / version
    output_dir.mkdir(parents=True, exist_ok=True)

    training_args = TrainingArguments(
        output_dir=str(output_dir / "checkpoints"),
        num_train_epochs=args.epochs,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        learning_rate=args.learning_rate,
        weight_decay=0.01,
        evaluation_strategy="epoch",
        save_strategy="epoch",
        logging_steps=20,
        report_to=[],
        load_best_model_at_end=False,
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=eval_dataset,
        tokenizer=tokenizer,
        data_collator=DataCollatorWithPadding(tokenizer=tokenizer),
    )

    trainer.train()
    eval_metrics = trainer.evaluate()
    trainer.save_model(str(output_dir))
    tokenizer.save_pretrained(str(output_dir))

    register_version(
        version=version,
        path=str(output_dir),
        metrics={
            "base_model": args.base_model,
            "dataset_path": str(dataset_path),
            "train_samples": len(train_rows),
            "eval_samples": len(eval_rows),
            "epochs": args.epochs,
            "learning_rate": args.learning_rate,
            "evaluation": eval_metrics,
        },
    )

    print(f"Modelo treinado e registrado com sucesso: {version}")
    print(f"Diretorio do modelo: {output_dir}")


if __name__ == "__main__":
    main()
