import json
import os
import random
import shutil
from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone


class InstanceManager:
    """Create, store, list, and delete Totor's Launcher instances."""

    FISH_NAMES = [
        "Clownfish",
        "Pufferfish",
        "Salmon",
        "Trout",
        "Goldfish",
        "Betta",
        "Guppy",
        "Angelfish",
        "Lionfish",
        "Blue Tang",
        "Swordfish",
        "Catfish",
        "Seahorse",
        "Mackerel",
        "Sardine",
        "Koi",
        "Sturgeon",
        "Barracuda",
        "Moonfish",
        "Zebrafish",
    ]

    def __init__(self):
        # Store launcher data in the current user's Documents folder.
        self.data_directory = Path.home() / "Documents" / "Totor's Launcher"
        self.instances_directory = self.data_directory / "instances"
        self.index_file = self.data_directory / "instances.json"

        self.instances_directory.mkdir(parents=True, exist_ok=True)

        # Preserve data from the earlier AppData location, if present.
        self._migrate_old_data()

        if not self.index_file.exists():
            self._save_instances([])

    def _migrate_old_data(self):
        """Copy the old AppData database and instance folders to Documents."""
        appdata = os.getenv("APPDATA")
        if not appdata:
            return

        old_directory = Path(appdata) / "Totor's Launcher"
        old_index = old_directory / "instances.json"
        old_instances_directory = old_directory / "instances"

        # Do not overwrite an existing Documents database.
        if self.index_file.exists() or not old_index.is_file():
            return

        try:
            with old_index.open("r", encoding="utf-8") as file:
                instances = json.load(file)
        except (json.JSONDecodeError, OSError) as error:
            raise RuntimeError(f"Could not read the previous instance database: {error}") from error

        if not isinstance(instances, list):
            raise ValueError("The previous instance database must contain a list.")

        for instance in instances:
            if not isinstance(instance, dict):
                continue

            instance_id = instance.get("id")
            if not instance_id:
                continue

            old_instance_folder = old_instances_directory / str(instance_id)
            new_instance_folder = self.instances_directory / str(instance_id)

            if old_instance_folder.is_dir() and not new_instance_folder.exists():
                shutil.copytree(old_instance_folder, new_instance_folder)

            # Update the saved path to the new Documents location.
            instance["game_directory"] = str(new_instance_folder / "game")

        self._save_instances(instances)
        print("Previous launcher data migrated to Documents!")

    def _load_instances(self):
        """Read and validate the instance index."""
        try:
            with self.index_file.open("r", encoding="utf-8") as file:
                instances = json.load(file)
        except json.JSONDecodeError as error:
            raise RuntimeError(
                f"The instance database contains invalid JSON: {error}"
            ) from error
        except OSError as error:
            raise RuntimeError(f"Could not read the instance database: {error}") from error

        if not isinstance(instances, list):
            raise ValueError("The instance database must contain a list.")

        if not all(isinstance(instance, dict) for instance in instances):
            raise ValueError("The instance database contains an invalid entry.")

        return instances

    def _save_instances(self, instances):
        """Write the instance index safely using a temporary file."""
        self.data_directory.mkdir(parents=True, exist_ok=True)
        temporary_file = self.index_file.with_suffix(".json.tmp")

        with temporary_file.open("w", encoding="utf-8") as file:
            json.dump(instances, file, indent=4, ensure_ascii=False)

        temporary_file.replace(self.index_file)

    def get_instances(self):
        """Return registered instances whose game directories still exist.

        If a user manually removes an instance's game folder, that entry is
        removed from the database the next time instances are loaded.
        """
        instances = self._load_instances()
        valid_instances = []

        for instance in instances:
            game_directory_value = instance.get("game_directory")
            if not game_directory_value:
                print(f"Removing instance with no game directory: {instance.get('name', 'Unknown')}")
                continue

            game_directory = Path(game_directory_value)
            if game_directory.is_dir():
                valid_instances.append(instance)
                continue

            print(f"Removing missing instance: {instance.get('name', 'Unknown')}")

            instance_id = instance.get("id")
            if instance_id:
                instance_folder = self.instances_directory / str(instance_id)
                # Only remove a folder directly inside our instances directory.
                if instance_folder.resolve().parent == self.instances_directory.resolve():
                    if instance_folder.is_dir():
                        shutil.rmtree(instance_folder)
                    elif instance_folder.is_file():
                        instance_folder.unlink()

        if len(valid_instances) != len(instances):
            self._save_instances(valid_instances)

        return valid_instances

    def delete_instance(self, instance_id):
        """Delete an instance folder and remove its database entry."""
        instances = self._load_instances()
        instance = next(
            (item for item in instances if item.get("id") == instance_id),
            None,
        )

        if instance is None:
            raise ValueError("Instance not found.")

        instance_folder = self.instances_directory / str(instance_id)

        # Refuse to delete anything outside the instances directory.
        if instance_folder.resolve().parent != self.instances_directory.resolve():
            raise ValueError("Invalid instance directory.")

        if instance_folder.is_dir():
            shutil.rmtree(instance_folder)
        elif instance_folder.exists():
            instance_folder.unlink()

        remaining_instances = [
            item for item in instances if item.get("id") != instance_id
        ]
        self._save_instances(remaining_instances)
        return True

    def generate_fish_name(self, instances):
        """Generate an unused random fish name."""
        used_names = {
            instance.get("name", "").casefold()
            for instance in instances
        }

        fish_name = random.choice(self.FISH_NAMES)
        name = fish_name
        number = 2

        while name.casefold() in used_names:
            name = f"{fish_name} {number}"
            number += 1

        return name

    def create_instance(self, name=None):
        """Create a new empty instance with a random fish name by default."""
        instances = self._load_instances()

        if name is None:
            name = self.generate_fish_name(instances)
        else:
            name = name.strip()
            if not name:
                raise ValueError("Instance name cannot be empty.")

        for instance in instances:
            if instance.get("name", "").casefold() == name.casefold():
                raise ValueError("An instance with this name already exists.")

        instance_id = uuid4().hex[:8]
        instance_directory = self.instances_directory / instance_id
        game_directory = instance_directory / "game"

        game_directory.mkdir(parents=True, exist_ok=False)

        new_instance = {
            "id": instance_id,
            "name": name,
            "minecraft_version": None,
            "loader": "Vanilla",
            "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "game_directory": str(game_directory),
        }

        instances.append(new_instance)

        try:
            self._save_instances(instances)
        except Exception:
            # Avoid leaving an orphaned directory if saving the index fails.
            if instance_directory.is_dir():
                shutil.rmtree(instance_directory)
            raise

        return new_instance
