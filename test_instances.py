
from launcher.instance_manager import InstanceManager


# Start the instance manager
manager = InstanceManager()

print("Totor's Launcher Instance Manager")
print("----------------------------------")

print("\nStorage location:")
print(manager.data_directory)

# Ask before creating a new instance
answer = input(
    "\nCreate a new random fish instance? (y/n): "
)

if answer.strip().lower() == "y":

    instance = manager.create_instance()

    print("\nSuccessfully created instance!")
    print("Name:", instance["name"])
    print("ID:", instance["id"])
    print("Game directory:", instance["game_directory"])

else:

    print("\nNo instance created.")

# Display all instances
print("\nRegistered instances:")

instances = manager.get_instances()

for instance in instances:

    print(
        f'{instance["name"]} | '
        f'{instance["loader"]} | '
        f'{instance["minecraft_version"]}'
    )

print("\nTotal instances:", len(instances))
