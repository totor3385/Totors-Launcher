
import json
import os
import random
import shutil

from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone


class InstanceManager:

    # Possible automatically generated instance names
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

        # Store launcher data in the user's Documents folder
        self.data_directory = (
            Path.home() / "Documents" / "Totor's Launcher"
        )

        self.instances_directory = (
            self.data_directory / "instances"
        )

        self.index_file = (
            self.data_directory / "instances.json"
        )

        # Create the required directories
        self.instances_directory.mkdir(
            parents=True,
            exist_ok=True
        )

        # Copy existing data from the old AppData location
        self._migrate_old_data()

        # Create an empty database if one doesn't exist
        if not self.index_file.exists():
            self._save_instances([])

    def _migrate_old_data(self):

        # Find the previous AppData location
        appdata = os.getenv("APPDATA")

        if not appdata:
            return

        old_directory = (
            Path(appdata) / "Totor's Launcher"
        )

        old_index = old_directory / "instances.json"
        old_instances = old_directory / "instances"

        # Only migrate if Documents doesn't already have a database
        if self.index_file.exists():
            return

        if not old_index.exists():
            return

        # Read the old instance database
        with open(old_index, "r", encoding="utf-8") as file:
            instances = json.load(file)

        if not isinstance(instances, list):
            raise ValueError("Invalid old instance database.")

        # Copy each instance into the new location
        for instance in instances:

            instance_id = instance.get("id")

            if not instance_id:
                continue

            old_instance = old_instances / instance_id
            new_instance = self.instances_directory / instance_id

            if old_instance.exists() and not new_instance.exists():

                shutil.copytree(
                    old_instance,
                    new_instance
                )

            # Update the saved game directory
            instance["game_directory"] = str(
                new_instance / "game"
            )

        # Save the migrated database
        self._save_instances(instances)

        print("Previous launcher data migrated to Documents!")

    def _load_instances(self):

        # Load the instance database
        with open(self.index_file, "r", encoding="utf-8") as file:

            instances = json.load(file)

        if not isinstance(instances, list):
            raise ValueError("Invalid instance database.")

        return instances

    def _save_instances(self, instances):

        # Save instance information as JSON
        with open(self.index_file, "w", encoding="utf-8") as file:

            json.dump(
                instances,
                file,
                indent=4,
                ensure_ascii=False
            )


def get_instances(self):

    instances = self._load_instances()
    valid_instances = []

    for instance in instances:

        game_directory = instance.get("game_directory")

        # Check whether the actual game folder exists
        if game_directory and Path(game_directory).is_dir():

            valid_instances.append(instance)

        else:

            print(
                f"Removing missing instance: {instance['name']}"
            )

            # Clean up any remaining instance folder
            instance_folder = (
                self.instances_directory / instance["id"]
            )

            if instance_folder.is_dir():
                shutil.rmtree(instance_folder)

    # Update the database if anything was missing
    if len(valid_instances) != len(instances):

        self._save_instances(valid_instances)

    return valid_instances


def delete_instance(self, instance_id):

    instances = self._load_instances()

    # Find the instance we want to delete
    instance = next(
        (
            item for item in instances
            if item["id"] == instance_id
        ),
        None
    )

    if instance is None:
        raise ValueError("Instance not found.")

    # Find its directory
    instance_folder = (
        self.instances_directory / instance_id
    )

    # Make sure the folder is inside our instances directory
    if instance_folder.resolve().parent != self.instances_directory.resolve():
        raise ValueError("Invalid instance directory.")

    # Delete the actual files
    if instance_folder.exists():

        shutil.rmtree(instance_folder)

    # Remove the instance from the database
    instances = [
        item for item in instances
        if item["id"] != instance_id
    ]

    self._save_instances(instances)

    return True


    def generate_fish_name(self, instances):

        # Find names already in use
        used_names = {
            instance["name"].casefold()
            for instance in instances
        }

        # Pick a random fish name
        fish_name = random.choice(self.FISH_NAMES)

        # Make sure the name is unique
        name = fish_name
        number = 2

        while name.casefold() in used_names:

            name = f"{fish_name} {number}"
            number += 1

        return name

    def create_instance(self, name=None):

        # Load existing instances
        instances = self._load_instances()

        # Generate a random fish name if no name was provided
        if name is None:

            name = self.generate_fish_name(instances)

        else:

            name = name.strip()

            if not name:
                raise ValueError("Instance name cannot be empty.")

        # Prevent duplicate names
        for instance in instances:

            if instance["name"].casefold() == name.casefold():

                raise ValueError(
                    "An instance with this name already exists."
                )

        # Generate a unique identifier
        instance_id = uuid4().hex[:8]

        # Create the instance directories
        instance_directory = (
            self.instances_directory / instance_id
        )

        game_directory = instance_directory / "game"

        game_directory.mkdir(
            parents=True,
            exist_ok=False
        )

        # Create the instance information
        new_instance = {
            "id": instance_id,
            "name": name,
            "minecraft_version": None,
            "loader": "Vanilla",
            "created_at": datetime.now(
                timezone.utc
            ).isoformat(timespec="seconds"),
            "game_directory": str(game_directory)
        }

        # Add the instance to our database
        instances.append(new_instance)

        self._save_instances(instances)

        return new_instance
