import sys
from PyQt6 import QtWidgets
from controller import AppController
from models import DataModel
from views import MainWindow, PlotCanvas, MainView



def main():
    app = QtWidgets.QApplication(sys.argv)
    model = DataModel()
    app.setStyleSheet(model.resourcePath('app.qss'))
    model.empty_db()
    plot_canvas = PlotCanvas()
    view = MainView(plot_canvas)
    controller = AppController(model, view)
    window = MainWindow(model, view, controller)
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
