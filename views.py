from PyQt6 import QtWidgets
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QPushButton, QLabel, QSizePolicy,
    QInputDialog, QMessageBox,
)
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class MainWindow(QtWidgets.QMainWindow):
    def __init__(self, model, view, controller):
        super().__init__()
        self.setWindowTitle("MCS Plotter")

        self.model = model
        self.view = view
        self.controller = controller

        self.setCentralWidget(self.view)

        # Connect signals to buttons
        self.view.help_button.clicked.connect(self.show_help_message)
        self.view.choose_file_btn.clicked.connect(self.choose_file)
        self.view.add_plot_btn.clicked.connect(self.plot_fields)
        self.view.remove_plot_btn.clicked.connect(self.view.plot_canvas.clear_plot)
        self.view.flip_x_axis_btn.clicked.connect(self.view.plot_canvas.flip_x_axis)
        self.view.flip_y_axis_btn.clicked.connect(self.view.plot_canvas.flip_y_axis)

    def choose_file(self):
        self.controller.choose_file(self)

    def plot_fields(self):
        FileNR = self.view.get_current_item()
        # Take fields for x and y via dialog
        if self.controller.get_FileNR() is None:
            self.view.show_message("Please select a file first!")
            return
        x_field, ok_x = QInputDialog.getItem(self, "Select X Field", "X Axis:", self.controller.get_fields(FileNR), 0, False)
        if not ok_x:
            return
        y_field, ok_y = QInputDialog.getItem(self, "Select Y Field", "Y Axis:", self.model.get_fields(FileNR), 0, False)
        if not ok_y:
            return
        self.controller.add_plot(x_field, y_field)

    def show_help_message(self):
        try:
            with open(self.controller.resourcePath('help.txt'), 'r') as file:
                content = file.read()
                msg_box = QMessageBox()
                msg_box.setWindowTitle("File Content")
                msg_box.setText(content)
                msg_box.exec()
        except Exception as e:
            print(f"Error: {e}")

class MainView(QtWidgets.QMainWindow):
    def __init__(self, plot_canvas, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.progress_dialog = None
        self.setWindowTitle("MCS Plotter")


        self.plot_canvas = plot_canvas
        toolbar = NavigationToolbar(self.plot_canvas, self)


        self.field_list = QListWidget()
        self.field_list_label = QLabel("Select a file to plot:")


        self.help_button = QPushButton("Help")
        self.help_button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.choose_file_btn = QPushButton("Add File")
        self.choose_file_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.add_plot_btn = QPushButton("Add Plot")
        self.add_plot_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.remove_plot_btn = QPushButton("Remove Plot")
        self.remove_plot_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.flip_x_axis_btn = QPushButton("Flip X-Axis")
        self.flip_x_axis_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.flip_y_axis_btn = QPushButton("Flip Y-Axis")
        self.flip_y_axis_btn.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)


        layout = QHBoxLayout()
        left_layout = QVBoxLayout()
        left_up_layout = QHBoxLayout()
        left_middle_layout = QHBoxLayout()
        left_down_layout = QHBoxLayout()
        right_layout = QVBoxLayout()
        main_layout = QHBoxLayout()

        right_layout.addWidget(self.plot_canvas)
        right_layout.addWidget(toolbar)
        left_up_layout.addWidget(self.help_button)
        left_up_layout.addWidget(self.choose_file_btn)
        left_up_layout.addStretch()
        left_up_layout.addWidget(self.field_list_label)
        left_middle_layout.addWidget(self.field_list)
        left_down_layout.addWidget(self.add_plot_btn)
        left_down_layout.addWidget(self.remove_plot_btn)
        left_down_layout.addWidget(self.flip_x_axis_btn)
        left_down_layout.addWidget(self.flip_y_axis_btn)
        left_layout.addLayout(left_up_layout)
        left_layout.addLayout(left_middle_layout)
        left_layout.addLayout(left_down_layout)
        layout.addLayout(left_layout)
        layout.addLayout(right_layout)
        main_layout.addLayout(layout)
        main_layout.addSpacing(5)
        main_layout.setDirection(QVBoxLayout.Direction.TopToBottom)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        self.plots = []

    def update_fields(self, file, file_nr):
        file = file.split('/')[-1]
        entry = {'file': file, 'FileNR': file_nr}
        from PyQt6.QtWidgets import QListWidgetItem
        item = QListWidgetItem(f"{file}")
        item.setData(Qt.ItemDataRole.UserRole, entry)
        self.field_list.addItem(item)

    def show_progress(self):
        self.progress_dialog = QtWidgets.QProgressDialog("Loading data...", None, 0, 0, self)
        self.progress_dialog.setWindowTitle("Please Wait")
        self.progress_dialog.setLayout(QtWidgets.QVBoxLayout())
        self.progress_dialog.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.progress_dialog.setCancelButton(None)
        self.progress_dialog.show()

    def show_message(self, message):
        alert = QtWidgets.QMessageBox
        alert.information(self, "Message", message)

    def close_progress(self):
        self.progress_dialog.close()
        self.progress_dialog = None

    def get_current_item(self):
        item = self.field_list.currentItem()
        item_data = item.data(Qt.ItemDataRole.UserRole)
        file_nr = item_data['FileNR']
        return file_nr


class PlotCanvas(FigureCanvas):
    def __init__(self, parent=None):
        fig = Figure(figsize=(10, 6))
        self.ax = fig.add_subplot(111)
        super().__init__(fig)
        self.plots = []

    def scatter_plot(self, x_data, y_data, x_field, y_field):
        plot_line = self.ax.scatter(x_data, y_data, marker='o', label=f"{y_field} vs {x_field}")
        self.plots.append(plot_line)
        self.ax.set_xlabel(x_field.split('.')[-1])
        self.ax.set_ylabel(y_field.split('.')[-1])
        self.ax.legend()
        self.ax.yaxis.grid(True)
        self.draw()

    def flip_x_axis(self):
        self.ax.invert_xaxis()
        self.draw()

    def flip_y_axis(self):
        self.ax.invert_yaxis()
        self.draw()

    def clear_plot(self):
        self.ax.cla()
        self.draw()

