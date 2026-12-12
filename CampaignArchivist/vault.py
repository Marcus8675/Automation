from pathlib import Path


class VaultIndexer:

    def __init__(self, campaign_root: Path):
        self.campaign_root = campaign_root

    def build_index(self):

        index = {}

        for md_file in self.campaign_root.rglob("*.md"):
            index[md_file.stem.lower()] = md_file

        return index


class ContextLoader:

    def __init__(self, note_index):
        self.note_index = note_index

    def load_note(self, note_name):

        if not isinstance(note_name, str):

            print(
                f"Invalid note: {note_name}"
            )

            return None

        path = self.note_index.get(
            note_name.lower()
        )

        if not path:

            print(
                f"Missing note: {note_name}"
            )

            return None

        return path.read_text(
            encoding="utf-8"
        )