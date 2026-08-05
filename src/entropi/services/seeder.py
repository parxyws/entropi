import json
from pathlib import Path
from sqlalchemy import insert, select

from entropi.databases.session import SessionLocal, init_db
from entropi.databases.models import Category, EntropyKeyword, Field, FieldKeyword, MLConfig

_DEFAULT_DATA_DIR = Path("data")


def seeder(data_dir: Path | str | None = None) -> None:
    loc = Path(data_dir) if data_dir else _DEFAULT_DATA_DIR
    init_db()

    session = SessionLocal()
    try:
        _seed_fields(session, loc)
        _seed_category(session)
        _seed_entropy(session, loc)
        _seed_model_config(session, loc)

    except Exception as e:
        session.rollback()
    finally:
        session.close()


def _seed_fields(session, data_dir: Path) -> None:
    field_loc = data_dir / "fields.json"
    if not field_loc.exists():
        raise FileNotFoundError(f"{field_loc} does not exist")

    with open(field_loc) as f:
        data = json.load(f)

    # scalars return column values directly
    existing_names = {name.lower() for name in session.scalars(select(Field.name)).all()}
    new_field_names = [name.lower() for name in data.keys() if name.lower() not in existing_names]

    if new_field_names:
        session.execute(insert(Field), [{"name": name} for name in new_field_names])
        session.commit()

    field_lookup: dict[str, str] = {f.name: f.id for f in session.query(Field).all()}

    existing_keywords = {(fk.field_id, fk.language, fk.keyword) for fk in session.query(FieldKeyword).all()}

    field_keywords = []
    for field_name, languages in data.items():
        field_id = field_lookup[field_name]
        for lang, keywords in languages.items():
            for keyword in keywords:
                key = (field_id, lang, keyword)
                if key not in existing_keywords:
                    field_keywords.append({"field_id": field_id, "language": lang, "keyword": keyword})

    if field_keywords:
        session.execute(insert(FieldKeyword), field_keywords)
        session.commit()


def _seed_entropy(session, data_dir: Path) -> None:
    entropy_loc = data_dir / "entropy.json"
    if not entropy_loc.exists():
        raise FileNotFoundError(f"{entropy_loc} does not exist")

    with open(entropy_loc) as f:
        data = json.load(f)

    field_lookup: dict[str, str] = {f.name: f.id for f in session.query(Field).all()}
    existing_keywords = {(fk.field_id, fk.language, fk.keyword) for fk in session.query(EntropyKeyword).all()}

    entropy_keywords = []
    for field_name, languages in data.items():
        field_id = field_lookup[field_name]
        for lang, keywords in languages.items():
            for keyword in keywords:
                key = (field_id, lang, keyword)
                if key not in existing_keywords:
                    entropy_keywords.append({"field_id": field_id, "language": lang, "keyword": keyword})

    if entropy_keywords:
        session.execute(insert(EntropyKeyword), entropy_keywords)
        session.commit()


def _seed_category(session) -> None:
    categories = [
        {"name": "research", "description": "Research category"},
        {"name": "community_service", "description": "Community Service category"},
    ]

    existing_names = {c.name.lower() for c in session.scalars(select(Category)).all()}
    new_categories = [
        Category(name=cat["name"], description=cat["description"])
        for cat in categories
        if cat["name"].lower() not in existing_names
    ]

    if new_categories:
        session.add_all(new_categories)
        session.commit()


def _seed_model_config(session, data_dir: Path) -> None:
    config_loc = data_dir / "ml_config.json"
    if not config_loc.exists():
        raise FileNotFoundError(f"{config_loc} does not exist")

    with open(config_loc) as f:
        data = json.load(f)

    thresholds = data.get("thresholds", [])
    if not thresholds:
        return

    existing_keys = set(session.scalars(select(MLConfig.key)).all())
    new_configs = []
    for item in thresholds:
        key = item.get("key")
        if not key or key in existing_keys:
            continue
        val = item.get("value", 0.0)
        desc = item.get("description")
        new_configs.append(MLConfig(key=key, value=float(val), description=desc))

    if new_configs:
        session.add_all(new_configs)
        session.commit()
