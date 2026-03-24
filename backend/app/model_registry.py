import json
from datetime import datetime, timezone
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BACKEND_DIR / "models"
VERSIONS_DIR = MODELS_DIR / "versions"
REGISTRY_PATH = MODELS_DIR / "registry.json"


def _default_registry() -> dict:
    return {"active_version": None, "versions": []}


def load_registry() -> dict:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    VERSIONS_DIR.mkdir(parents=True, exist_ok=True)
    if not REGISTRY_PATH.exists():
        save_registry(_default_registry())
    with REGISTRY_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def save_registry(registry: dict) -> None:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    with REGISTRY_PATH.open("w", encoding="utf-8") as file:
        json.dump(registry, file, ensure_ascii=False, indent=2)


def register_version(version: str, path: str, metrics: dict) -> dict:
    registry = load_registry()
    existing = next(
        (item for item in registry["versions"] if item.get("version") == version),
        None,
    )
    payload = {
        "version": version,
        "path": path,
        "metrics": metrics,
        "created_at": datetime.now(tz=timezone.utc).isoformat(),
    }

    if existing:
        existing.update(payload)
    else:
        registry["versions"].append(payload)

    if registry["active_version"] is None:
        registry["active_version"] = version

    save_registry(registry)
    return registry


def activate_version(version: str) -> dict:
    registry = load_registry()
    versions = registry.get("versions", [])
    if not any(item.get("version") == version for item in versions):
        raise ValueError("Versao de modelo nao encontrada.")

    registry["active_version"] = version
    save_registry(registry)
    return registry


def list_versions_with_state() -> dict:
    registry = load_registry()
    active = registry.get("active_version")
    versions = [
        {**item, "is_active": item.get("version") == active}
        for item in registry.get("versions", [])
    ]
    return {"active_version": active, "versions": versions}


def get_active_model_path() -> str | None:
    registry = load_registry()
    active = registry.get("active_version")
    if not active:
        return None
    for item in registry.get("versions", []):
        if item.get("version") == active:
            return item.get("path")
    return None
