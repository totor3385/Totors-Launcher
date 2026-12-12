import sys
from pathlib import Path

print("Welcome to totor's first Launcher!")
print("I have made this just for fun, so please don't take it too seriously.")

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QStackedWidget,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QMessageBox,
)

from launcher.instance_manager import InstanceManager


class MinecraftLauncher(QMainWindow):

    def __init__(self):
        super().__init__()

        # Connect the graphical interface to the instance database.
        self.instance_manager = InstanceManager()
        self.instances_by_id = {}

        # Main window.
        self.setWindowTitle("Totor's Launcher")
        self.setMinimumSize(1000, 650)

        # Main container.
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # -------------------------
        # SIDEBAR
        # -------------------------

        sidebar = QWidget()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(210)

        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(18, 24, 18, 20)

        brand = QLabel("TOTOR'S LAUNCHER")
        brand.setObjectName("brand")
        sidebar_layout.addWidget(brand)
        sidebar_layout.addSpacing(30)

        self.navigation_buttons = []
        navigation_items = ["Home", "Instances", "Mods", "Accounts", "Settings"]

        for index, name in enumerate(navigation_items):
            button = QPushButton(name)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.clicked.connect(
                lambda checked=False, i=index: self.change_page(i)
            )
            sidebar_layout.addWidget(button)
            self.navigation_buttons.append(button)

        sidebar_layout.addStretch()

        footer = QLabel("PERSONAL EDITION")
        footer.setObjectName("footer")
        sidebar_layout.addWidget(footer)

        # -------------------------
        # MAIN CONTENT
        # -------------------------

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(35, 30, 35, 30)

        self.page_title = QLabel("Home")
        self.page_title.setObjectName("pageTitle")
        content_layout.addWidget(self.page_title)

        self.pages = QStackedWidget()
        self.pages.addWidget(self.create_home_page())
        self.pages.addWidget(self.create_instances_page())
        self.pages.addWidget(
            self.create_placeholder_page(
                "Mod management will be implemented later."
            )
        )
        self.pages.addWidget(
            self.create_placeholder_page(
                "Microsoft account management will be implemented later."
            )
        )
        self.pages.addWidget(
            self.create_placeholder_page(
                "Launcher settings will be implemented later."
            )
        )

        content_layout.addWidget(self.pages)
        main_layout.addWidget(sidebar)
        main_layout.addWidget(content)

        # -------------------------
        # APPLICATION STYLING
        # -------------------------

        self.setStyleSheet("""
            QMainWindow {
                background-color: #20232a;
            }

            QWidget {
                color: #eeeeee;
                font-family: "Segoe UI";
            }

            QWidget#sidebar {
                background-color: #17191f;
            }

            QLabel#brand {
                color: #739cce;
                font-size: 19px;
                font-weight: bold;
            }

            QLabel#pageTitle {
                font-size: 28px;
                font-weight: bold;
            }

            QLabel#description {
                color: #aaaaaa;
                font-size: 14px;
            }

            QLabel#welcome {
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#footer {
                color: #777777;
                font-size: 10px;
            }

            QLabel#instanceDetails {
                color: #aaaaaa;
                font-size: 13px;
                padding: 10px;
                background-color: #252a33;
                border-radius: 6px;
            }

            QPushButton#navButton {
                text-align: left;
                background-color: transparent;
                color: #b8bdc7;
                border: none;
                border-radius: 6px;
                padding: 12px;
                font-size: 14px;
            }

            QPushButton#navButton:hover {
                background-color: #292d35;
            }

            QPushButton#navButton:checked {
                background-color: #303e50;
                color: #739cce;
            }

            QPushButton#launchButton,
            QPushButton#createButton {
                background-color: #739cce;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
                padding: 11px;
            }

            QPushButton#launchButton:hover,
            QPushButton#createButton:hover {
                background-color: #88add9;
            }

            QTableWidget {
                background-color: #252a33;
                alternate-background-color: #292f39;
                border: 1px solid #343b46;
                border-radius: 6px;
                gridline-color: transparent;
                outline: none;
                selection-background-color: #35465c;
                selection-color: white;
            }

            QHeaderView::section {
                background-color: #17191f;
                color: #aaaaaa;
                border: none;
                padding: 10px;
                font-weight: bold;
            }

            QPushButton#playButton {
                background-color: #739cce;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 7px 12px;
            }

            QPushButton#playButton:hover {
                background-color: #88add9;
            }

            QPushButton#deleteButton {
                background-color: #814b50;
                color: white;
                border: none;
                border-radius: 5px;
                padding: 7px 12px;
            }

            QPushButton#deleteButton:hover {
                background-color: #a45b62;
            }
        """)

        # Start on Home.
        self.change_page(0)

    # -------------------------
    # HOME PAGE
    # -------------------------

    def create_home_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        description = QLabel(
            "Welcome to your personal Minecraft launcher."
        )
        description.setObjectName("description")

        welcome = QLabel("Ready for an adventure?")
        welcome.setObjectName("welcome")

        self.home_status = QLabel("Ready to play.")
        self.home_status.setObjectName("description")

        layout.addWidget(description)
        layout.addStretch()
        layout.addWidget(welcome)

        launch_button = QPushButton("Start Minecraft")
        launch_button.setObjectName("launchButton")
        launch_button.setMinimumHeight(48)
        launch_button.clicked.connect(self.launch_clicked)

        layout.addWidget(launch_button)
        layout.addWidget(self.home_status)
        layout.addStretch()
        return page

    # -------------------------
    # INSTANCES PAGE
    # -------------------------

    def create_instances_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)

        description = QLabel(
            "Manage your independent Minecraft installations."
        )
        description.setObjectName("description")
        layout.addWidget(description)

        self.create_button = QPushButton("+ Create random fish instance")
        self.create_button.setObjectName("createButton")
        self.create_button.clicked.connect(self.create_random_instance)
        layout.addWidget(self.create_button)

        # Each row represents one instance. The last column contains Play/Delete.
        self.instance_table = QTableWidget(0, 4)
        self.instance_table.setHorizontalHeaderLabels(
            ["Instance", "Minecraft", "Loader", "Actions"]
        )
        self.instance_table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )
        self.instance_table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )
        self.instance_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.instance_table.verticalHeader().setVisible(False)
        self.instance_table.verticalHeader().setDefaultSectionSize(54)
        self.instance_table.setShowGrid(False)
        self.instance_table.setAlternatingRowColors(True)

        header = self.instance_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)

        self.instance_table.itemSelectionChanged.connect(
            self.show_instance_details
        )
        layout.addWidget(self.instance_table)

        self.instance_details = QLabel(
            "Select an instance to view its information."
        )
        self.instance_details.setObjectName("instanceDetails")
        self.instance_details.setWordWrap(True)
        layout.addWidget(self.instance_details)

        self.instance_status = QLabel("Loading instances...")
        self.instance_status.setObjectName("description")
        layout.addWidget(self.instance_status)

        self.refresh_instances()
        return page

    # -------------------------
    # PLACEHOLDER PAGES
    # -------------------------

    def create_placeholder_page(self, message):
        page = QWidget()
        layout = QVBoxLayout(page)

        description = QLabel(message)
        description.setObjectName("description")
        layout.addWidget(description)
        layout.addStretch()
        return page

    # -------------------------
    # INSTANCE FUNCTIONS
    # -------------------------

    def refresh_instances(self, select_id=None):
        """Reload instances from the database and rebuild the table."""

        # Preserve the selected instance unless a new one was requested.
        selected_id = select_id
        if selected_id is None and hasattr(self, "instance_table"):
            current_row = self.instance_table.currentRow()
            if current_row >= 0:
                current_item = self.instance_table.item(current_row, 0)
                if current_item is not None:
                    selected_id = current_item.data(Qt.ItemDataRole.UserRole)

        try:
            instances = self.instance_manager.get_instances()

            # Also check the folders here, so manually deleted folders are
            # removed from the database when the Instances page refreshes.
            missing_ids = []
            for instance in instances:
                game_directory = instance.get("game_directory")
                if not game_directory or not Path(game_directory).is_dir():
                    missing_ids.append(instance["id"])

            for instance_id in missing_ids:
                self.instance_manager.delete_instance(instance_id)

            if missing_ids:
                instances = self.instance_manager.get_instances()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Instance loading error",
                f"Could not load your instances.\n\n{error}",
            )
            return

        self.instances_by_id = {}

        # Block signals while rebuilding so selection events do not fire midway.
        self.instance_table.blockSignals(True)
        self.instance_table.setRowCount(0)

        selected_row = None

        for instance in instances:
            instance_id = instance["id"]
            self.instances_by_id[instance_id] = instance

            row = self.instance_table.rowCount()
            self.instance_table.insertRow(row)

            version = instance.get("minecraft_version") or "Not installed"
            loader = instance.get("loader") or "Vanilla"
            name_item = QTableWidgetItem(f'🐟  {instance["name"]}')
            name_item.setData(Qt.ItemDataRole.UserRole, instance_id)
            name_item.setToolTip(instance.get("game_directory", ""))

            self.instance_table.setItem(row, 0, name_item)
            self.instance_table.setItem(row, 1, QTableWidgetItem(version))
            self.instance_table.setItem(row, 2, QTableWidgetItem(loader))

            # Create the Play and Delete buttons for this particular instance.
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(6, 3, 6, 3)
            actions_layout.setSpacing(6)

            play_button = QPushButton("Play")
            play_button.setObjectName("playButton")
            play_button.clicked.connect(
                lambda checked=False, iid=instance_id: self.play_instance(iid)
            )
            actions_layout.addWidget(play_button)

            delete_button = QPushButton("Delete")
            delete_button.setObjectName("deleteButton")
            delete_button.clicked.connect(
                lambda checked=False, iid=instance_id: self.delete_instance(iid)
            )
            actions_layout.addWidget(delete_button)

            self.instance_table.setCellWidget(row, 3, actions_widget)
            self.instance_table.setRowHeight(row, 54)

            if instance_id == selected_id:
                selected_row = row

        self.instance_table.blockSignals(False)

        if selected_row is not None:
            self.instance_table.selectRow(selected_row)
        elif self.instance_table.rowCount() == 0:
            self.instance_details.setText(
                "No instances yet. Create your first fish!"
            )
        else:
            self.instance_details.setText(
                "Select an instance to view its information."
            )

        self.instance_status.setText(
            f"{len(instances)} instance(s) registered."
        )

    def create_random_instance(self):
        """Create a randomly named fish instance."""
        try:
            instance = self.instance_manager.create_instance()
        except Exception as error:
            QMessageBox.warning(
                self,
                "Could not create instance",
                str(error),
            )
            return

        self.refresh_instances(select_id=instance["id"])
        self.instance_status.setText(
            f'{instance["name"]} was created successfully.'
        )

    def show_instance_details(self):
        """Show details for the currently selected table row."""
        selected_rows = self.instance_table.selectionModel().selectedRows()
        if not selected_rows:
            return

        row = selected_rows[0].row()
        name_item = self.instance_table.item(row, 0)
        if name_item is None:
            return

        instance_id = name_item.data(Qt.ItemDataRole.UserRole)
        instance = self.instances_by_id.get(instance_id)
        if instance is None:
            return

        details = (
            f'Name: {instance["name"]}\n'
            f'ID: {instance["id"]}\n'
            f'Minecraft version: {instance.get("minecraft_version") or "Not installed"}\n'
            f'Loader: {instance.get("loader", "Vanilla")}\n'
            f'Created: {instance.get("created_at", "Unknown")}\n'
            f'Game directory: {instance.get("game_directory", "Unknown")}'
        )
        self.instance_details.setText(details)

    def play_instance(self, instance_id):
        """Validate the selected profile before actual launching is implemented."""
        instance = self.instances_by_id.get(instance_id)
        if instance is None:
            return

        if not instance.get("minecraft_version"):
            QMessageBox.information(
                self,
                "Minecraft not installed",
                f'{instance["name"]} does not have a Minecraft version installed yet.\n\n'
                "We'll add version installation and launching next.",
            )
            return

        QMessageBox.information(
            self,
            "Launching not implemented yet",
            f'{instance["name"]} has a Minecraft version assigned, but actual game launching '
            "has not been implemented yet.",
        )

    def delete_instance(self, instance_id):
        """Ask for confirmation, then delete the profile through the backend."""
        instance = self.instances_by_id.get(instance_id)
        if instance is None:
            return

        answer = QMessageBox.question(
            self,
            "Delete instance?",
            f'Are you sure you want to delete "{instance["name"]}"?\n\n'
            "This permanently deletes this instance's folder and database entry.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            self.instance_manager.delete_instance(instance_id)
        except Exception as error:
            QMessageBox.critical(
                self,
                "Could not delete instance",
                f"The instance could not be deleted.\n\n{error}",
            )
            return

        self.refresh_instances()
        self.instance_status.setText(
            f'{instance["name"]} was deleted.'
        )

    # -------------------------
    # NAVIGATION
    # -------------------------

    def change_page(self, index):
        self.pages.setCurrentIndex(index)

        page_names = ["Home", "Instances", "Mods", "Accounts", "Settings"]
        self.page_title.setText(page_names[index])

        for button_index, button in enumerate(self.navigation_buttons):
            button.setChecked(button_index == index)

        # Refresh the instance list each time its page is opened.
        if index == 1:
            self.refresh_instances()

    # -------------------------
    # HOME BUTTON
    # -------------------------

    def launch_clicked(self):
        self.home_status.setText(
            "Minecraft launching will be implemented soon!"
        )


# -------------------------
# START APPLICATION
# -------------------------

app = QApplication(sys.argv)
window = MinecraftLauncher()
window.show()
sys.exit(app.exec())
