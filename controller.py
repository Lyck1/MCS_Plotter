import numpy as np
from PyQt6.QtWidgets import QFileDialog, QMessageBox, QInputDialog
from models import LoadDataWorkerThread


class AppController:
    def __init__(self, model, view):
        self.model = model
        self.view = view
        self.worker = None  # For async data loading

    def choose_file(self, parent_widget):
        file_path, _ = QFileDialog.getOpenFileName(
            parent_widget,
            "Open Data File",
            "",
            "Excel Files (*.xlsx *.xls)"
        )
        if file_path:
            try:
                # For large files, you might use threading here.
                self._current_file_path = file_path
                self.load_data_async(file_path)

            except Exception as e:
                QMessageBox.warning(parent_widget, "Error", str(e))

    def load_data_async(self, file_path):
        """Asynchronously load data from a file, using a worker thread."""
        self.worker = LoadDataWorkerThread(file_path)
        self.worker.finished.connect(self._on_data_loaded)
        self.worker.error.connect(self._on_worker_error)
        self.view.show_progress()
        self.worker.start()

    def _on_data_loaded(self):
        self.view.close_progress()
        file_path = self._current_file_path
        file_nr = self.model.get_FileNR()
        if file_path is not None:
            self.view.update_fields(file_path, file_nr)
        main_window = self.view.parent()
        main_window.fields = self.model.get_fields()
        self.view.show_message("Data loaded successfully!")

    def _on_worker_error(self, error_message):
        self.view.close_progress()
        self.view.show_message(f"{error_message}")

    def add_plot(self, x_field, y_field):
        file_to_plot = self.view.get_current_item()
        if file_to_plot is not None:
            x_data = self.model.get_column_data(x_field, file_to_plot)
            y_data = self.model.get_column_data(y_field, file_to_plot)
        else:
            x_data = self.model.get_column_userdata(x_field)
            y_data = self.model.get_column_userdata(y_field)
        max_len = max(len(x_data), len(y_data))
        if len(x_data) < max_len:
            x_data = np.concatenate([x_data, np.full(max_len - len(x_data), np.nan)])
        if len(y_data) < max_len:
            y_data = np.concatenate([y_data, np.full(max_len - len(y_data), np.nan)])
        plot_line = self.view.plot_canvas.ax.scatter(x_data, y_data, marker='o', label=f"{y_field} vs {x_field}")
        self.view.plots.append(plot_line)
        self.view.plot_canvas.ax.set_xlabel(x_field.split('.')[-1])
        self.view.plot_canvas.ax.set_ylabel(y_field.split('.')[-1])
        self.view.plot_canvas.ax.legend()
        self.view.plot_canvas.ax.yaxis.grid(True)
        self.view.plot_canvas.draw()

    def clear_plot(self):
        self.view.clear_plot()

    def flip_x_axis(self):
        self.view.flip_x_axis()

    def flip_y_axis(self):
        self.view.flip_y_axis()

    def on_dialog_action(self, message, parent_widget):
        QMessageBox.information(parent_widget, "Info", message)
