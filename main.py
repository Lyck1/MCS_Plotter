import sqlite3

import easygui
import pandas as pd
import sys


from PyQt6 import QtWidgets
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from MainWindow import Ui_MainWindow


def get_wallrocktemperature_fields():
    conn = sqlite3.connect('database_prototype.db')
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(WallRockTemperature)")
    WR_fields = [f"WallRockTemperature.{row[1]}" for row in cursor.fetchall()]
    cursor.execute("PRAGMA table_info(MagmaTemperature)")
    magma_fields = [f"MagmaTemperature.{row[1]}" for row in cursor.fetchall()]
    conn.close()
    return WR_fields + magma_fields


def get_column_data(table_field):
    table, field = table_field.split('.')
    conn = sqlite3.connect('database_prototype.db')
    df = pd.read_sql_query(f"SELECT {field} FROM {table}", conn)
    conn.close()
    return df[field].values


class PlotCanvas(FigureCanvas):
    def __init__(self, parent=None):
        fig = Figure(figsize=(8, 4))
        self.ax = fig.add_subplot(111)
        super().__init__(fig)
        self.setParent(parent)

    def plot(self, y_data, y_label):
        self.ax.clear()
        self.ax.plot(range(len(y_data)), y_data, marker='o')
        self.ax.set_xlabel('Index')
        self.ax.set_ylabel(y_label)
        self.ax.set_title(f'{y_label} vs Index')
        self.draw()


# class ImageDialog(QDialog):
#     def __init__(self):
#         super(ImageDialog, self).__init__()
#
#         # Set up the user interface from Designer.
#         self.ui = Ui_ImageDialog()
#         self.ui.setupUi(self)
#
#         # Make some local modifications.
#         self.ui.colorDepthCombo.addItem("2 colors (1 bit per pixel)")
#
#         # Connect up the buttons.
#         self.ui.okButton.clicked.connect(self.accept)
#         self.ui.cancelButton.clicked.connect(self.reject)


# class MainWindow(QMainWindow):
#     def __init__(self):
#         super().__init__()
#         self.setWindowTitle("Placeholder")
#         self.setGeometry(100, 100, 1000, 800)
#
#         fields = get_wallrocktemperature_fields()
#         self.combo = QComboBox()
#         self.combo.addItems(fields)
#         self.combo.currentTextChanged.connect(self.update_plot)
#
#         self.plot_canvas = PlotCanvas(self)
#
#         layout = QVBoxLayout()
#         layout.addWidget(self.combo)
#         layout.addWidget(self.plot_canvas)
#
#         container = QWidget()
#         container.setLayout(layout)
#         self.setCentralWidget(container)
#
#         self.update_plot(fields[0])
#
#     def update_plot(self, field):
#         data = get_column_data(field)
#         self.plot_canvas.plot(data, field)
class MainWindow(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self, *args, obj=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)
        self.pushButton.clicked.connect(self.choose_file_button_clicked)

    def choose_file_button_clicked(self):
        file_path = easygui.fileopenbox(title="Select Excel file", filetypes=["*.xlsx"])
        if file_path:
            self.load_data(file_path)

def main():
    column_headers = ['Unnamed: 0', 'Melts Run Mode', 'Magma Chamber Process',
                      'Magma Temperature (°C)', 'Wallrock Temperature (°C) ',
                      'Recharge Magma Temperature (°C) (T of recharge magma when recharge event occurs)',
                      'Total Magma Chamber Mass (grams )', 'Magma Liquid Mass (grams)',
                      'Magma: Total Incremental Mass of Crystals (Cumulates) removed as Cumulates (grams)',
                      'Magma: Total Cumulative Mass of Crystals (Cumulates) removed as Cumulates (grams)',
                      'Magma: Incremental Fluid Phase Mass ',
                      'Magma: Cumulative Fluid Phase Mass ',
                      'Magma: Mass Fraction of H2O in Incremental Fluid Phase',
                      'Total Recharge Magma Mass Added to Magma (grams)',
                      'Recharge Liquid Mass (grams)',
                      'Recharge Magma Total Mass of Crystals  (grams)',
                      'Total Recharge Magma Fluid Phase Mass (grams)',
                      'Recharge: Mass Fraction of H2O in Incremental Fluid Phase',
                      'Wallrock Subsystem Mass (grams)',
                      'Wallrock Subsystem Residual Liquid Mass ',
                      'Wallrock Subsystem Solid (Crystal) Mass ',
                      'Wallrock Subsystem Residual Fluid Mass ',
                      'Incremental WR Liquid Added to Magma (grams)',
                      'Cumulative WR LIquid Added to Magma (grams)',
                      'Wallrock: Mass Fraction of H2O in Incremental Fluid Phase',
                      'Magma Mineral olivine {1} : Incremental Mass (grams) Removed in this Temperature Step',
                      'Magma olivine {1} : Total Mass (grams) Removed across all Temperature Steps',
                      'Magma Mineral clinopyroxene {1} : Incremental Mass (grams) Removed in this Temperature Step',
                      'Magma clinopyroxene {1} : Total Mass (grams) Removed across all Temperature Steps',
                      'Magma Mineral feldspar {1} : Incremental Mass (grams) Removed in this Temperature Step',
                      'Magma feldspar {1} : Total Mass (grams) Removed across all Temperature Steps',
                      'Magma Mineral spinel {1} : Incremental Mass (grams) Removed in this Temperature Step',
                      'Magma spinel {1} : Total Mass (grams) Removed across all Temperature Steps',
                      'Magma Mineral orthopyroxene {1} : Incremental Mass (grams) Removed in this Temperature Step',
                      'Magma orthopyroxene {1} : Total Mass (grams) Removed across all Temperature Steps',
                      'Magma Mineral rhm-oxide {1} : Incremental Mass (grams) Removed in this Temperature Step',
                      'Magma rhm-oxide {1} : Total Mass (grams) Removed across all Temperature Steps',
                      'Recharge Magma olivine {1} : Mass (grams) Present when Recharge Magma Added to Magma ',
                      'Recharge Magma clinopyroxene {1} : Mass (grams) Present when Recharge Magma Added to Magma ',
                      'Recharge Magma feldspar {1} : Mass (grams) Present when Recharge Magma Added to Magma ',
                      'Wallrock Mineral Mass (grams):  orthopyroxene {1} ',
                      'Wallrock Mineral Mass (grams):  biotite {1} ',
                      'Wallrock Mineral Mass (grams):  feldspar {1} ',
                      'Wallrock Mineral Mass (grams):  feldspar {2} ',
                      'Wallrock Mineral Mass (grams):  quartz {1} ',
                      'Wallrock Mineral Mass (grams):  spinel {1} ',
                      'Wallrock Mineral Mass (grams):  rhm-oxide {1} ',
                      'Wallrock Mineral Mass (grams):  apatite {1} ',
                      'Magma Melt SiO2 (wt. %)', 'Magma Melt TiO2 (wt. %)',
                      'Magma Melt Al2O3 (wt. %)', 'Magma Melt Fe2O3 (wt. %)',
                      'Magma Melt Cr2O3 (wt. %)', 'Magma Melt FeO (wt. %)',
                      'Magma Melt MnO (wt. %)', 'Magma Melt MgO (wt. %)',
                      'Magma Melt NiO (wt. %)', 'Magma Melt CoO (wt. %)',
                      'Magma Melt  CaO (wt. %)', 'Magma Melt Na2O (wt. %)',
                      'Magma Melt K2O (wt. %)', 'Magma Melt P2O5 (wt. %)',
                      'Magma Melt H2O (wt. %)', 'Magma Melt CO2 (wt. %)',
                      'Recharge Magma Melt SiO2 (wt. %)', 'Recharge Magma Melt TiO2 (wt. %)',
                      'Recharge Magma Melt Al2O3 (wt. %)',
                      'Recharge  Magma Melt Fe2O3 (wt. %)',
                      'Recharge Magma Melt Cr2O3 (wt. %)', 'Recharge Magma Melt FeO (wt. %)',
                      'Recharge Magma Melt MnO (wt. %)', 'Recharge Magma Melt MgO (wt. %)',
                      'Recharge  Magma Melt NiO (wt. %)', 'Recharge Magma Melt CoO (wt. %)',
                      'Recharge Magma Melt  CaO (wt. %)', 'Recharge  Magma Melt Na2O (wt. %)',
                      'Recharge Magma Melt K2O (wt. %)', 'Recharge Magma Melt P2O5 (wt. %)',
                      'Recharge  Magma Melt H2O (wt. %)', 'Recharge  Magma Melt CO2 (wt. %)',
                      'Mass Fraction Oxygen in Recharge Magma', 'Wallrock Melt SiO2 (wt. %)',
                      'Wallrock Melt TiO2 (wt. %)', 'Wallrock Melt Al2O3 (wt. %)',
                      'Wallrock Melt Fe2O3 (wt. %)', 'Wallrock  Melt Cr2O3 (wt. %)',
                      'Wallrock  Melt FeO (wt. %)', 'Wallrock  Melt MnO (wt. %)',
                      'Wallrock  Melt MgO (wt. %)', 'Wallrock  Melt NiO (wt. %)',
                      'Wallrock Melt CoO (wt. %)', 'Wallrock  Melt  CaO (wt. %)',
                      'Wallrock Melt Na2O (wt. %)', 'Wallrock Melt K2O (wt. %)',
                      'Wallrock Melt P2O5 (wt. %)', 'Wallrock  Melt H2O (wt. %)',
                      'Wallrock  Melt CO2 (wt. %)']

    #file_path = filedialog.askopenfilename(title="Select Excel file", filetypes=[("Excel files", "*.xlsx")])
    all_sheets = pd.read_excel(
        'C:/Users/Lucas/OneDrive - Åbo Akademi O365/Magister/MCS-R2AFC_output_PhaseEQ&Traces_example.XLSX',
        sheet_name=None)
    solid_formulas = all_sheets['SolidFormulas']
    run_summary = all_sheets['RunSummary']

    # Filter once
    modes = ['MagmaEquilibrateB', 'MagmaEquilibrateC', 'MagmaIsoTFractionateB']
    wr_modes = ['WallrockChangeBulk']
    filtered_data = run_summary[run_summary['Melts Run Mode'].isin(modes)]
    wallrock_filter = run_summary[run_summary['Melts Run Mode'].isin(wr_modes)]
    # Create dictionary of selected columns
    magma_columns = [
        'Magma Temperature (°C)',
        'Wallrock Temperature (°C) ',
        'Total Magma Chamber Mass (grams )',
        'Magma Liquid Mass (grams)',
        'Magma: Total Incremental Mass of Crystals (Cumulates) removed as Cumulates (grams)',
        'Magma: Total Cumulative Mass of Crystals (Cumulates) removed as Cumulates (grams)',
        'Magma: Incremental Fluid Phase Mass ',
        'Magma: Cumulative Fluid Phase Mass '
    ]
    wallrock_columns = [
        'Wallrock Temperature (°C) ',
        'Wallrock Subsystem Mass (grams)',
        'Wallrock Subsystem Residual Liquid Mass ',
        'Wallrock Subsystem Solid (Crystal) Mass ',
        'Wallrock Subsystem Residual Fluid Mass ',
        'Incremental WR Liquid Added to Magma (grams)',
        'Cumulative WR LIquid Added to Magma (grams)',
        'Wallrock: Mass Fraction of H2O in Incremental Fluid Phase',
    ]
    filtered_records = filtered_data[magma_columns].to_records(index=False)
    wallrock_filtered = wallrock_filter[wallrock_columns].to_records(index=False)
    # Database insertion
    conn = sqlite3.connect('database_prototype.db')
    cursor = conn.cursor()
    # Empty the tables
    cursor.execute('DELETE FROM WallRockTemperature')
    cursor.execute('DELETE FROM MagmaTemperature')

    cursor.executemany('''
        INSERT INTO MagmaTemperature 
        (MagmaTemp, WRTemp, TotalMagmaChamberMass, MagmaLiquidMass, MagmaTotalIncrementalMass, 
         MagmaTotalCumulativeMass, MagmaIncrementalFluidPhase, MagmaCumulativeFluidPhase)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', filtered_records)

    cursor.executemany('''
        INSERT INTO WallRockTemperature
        (WRTemp, WRSubMass, WRSubResLiqMass, WRSubSolMass, IncWRLiqAddToMagma, CumWRLiqAddToMagma, WRMassFractofH2O, MagmaTempID)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', wallrock_filtered)

    cursor.execute('''
        UPDATE WallRockTemperature
        SET MagmaTempID = (
            SELECT MagmaTempID 
            FROM MagmaTemperature
            WHERE MagmaTemperature.WRTemp = WallRockTemperature.WRTemp
            LIMIT 1
        )
        WHERE WRTemp IS NOT NULL
    ''')

    conn.commit()
    conn.close()


    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    app.exec()


if __name__ == "__main__":
    main()
