from pathlib import Path
import json


class RegistryManager:
    """Centralized registry management component"""

    def __init__(self):
        self._registries = {}
        self._validate_registries()

    def _validate_registries(self):
        """Validate registry files exist and contain valid JSON"""

        base_path = Path(__file__).parent.parent

        for name, filename in [
            ("alias", "data/alias_registry.json"),
            ("title", "data/title_registry.json"),
            ("suggested", "data/suggested_aliases.json"),
            ("classification", "data/classification_registry.json"),
            ("classification_policy", "data/classification_policy.json"),
            ("confidence_policy", "data/confidence_policy.json"),
            ("classification_review_registry", "data/classification_review_registry.json"),
            ("entity_matching_policy", "data/entity_matching_policy.json")
        ]:
            full_path = base_path / filename

            if not full_path.exists():
                print(
                    f"WARNING: Registry file not found: {filename}"
                )
                self._registries[name] = {}
                continue

            try:
                with open(
                    full_path,
                    "r",
                    encoding="utf-8"
                ) as f:
                    self._registries[name] = json.load(f)

            except Exception as e:
                print(
                    f"WARNING: Failed loading {filename}: {e}"
                )
                self._registries[name] = {}

    def get_registry(self, name):
        return self._registries.get(name, {})


registry_manager = RegistryManager()