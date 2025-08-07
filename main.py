import sqlite3
from threading import Thread
import easygui
import numpy as np
import pandas as pd
import sys
from PyQt6.QtCore import pyqtSignal, QThread, Qt
from debug_logging import debug_log
from PyQt6 import QtWidgets, QtCore
from PyQt6.QtWidgets import QVBoxLayout, QWidget, QListWidget, QPushButton, QInputDialog, QDialog
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
from MainWindow import Ui_MainWindow, CheckableComboBox


@debug_log
def get_wallrocktemperature_fields():
    try:
        with sqlite3.connect('database_prototype.db') as conn:
            cursor = conn.cursor()
            fields = []
            for table in ['WallRockTemperature', 'MagmaTemperature']:
                cursor.execute(f"PRAGMA table_info({table})")
                columns = [row[1] for row in cursor.fetchall()]
                for col in columns:
                    cursor.execute(f"SELECT 1 FROM {table} WHERE {col} IS NOT NULL LIMIT 1")
                    if cursor.fetchone():
                        fields.append(f"{table}.{col}")
            return fields
    except sqlite3.Error as e:
        print(f"Database error in get_wallrocktemperature_fields: {e}")
        return []


@debug_log
def get_column_data(table_field):
    try:
        table, field = table_field.split('.')
        pk = 'MagmaTempID' if table == 'MagmaTemperature' else 'WRTempID'
        with sqlite3.connect('database_prototype.db') as conn:
            df = pd.read_sql_query(f"SELECT {field} FROM {table} ORDER BY {pk}", conn)
        return df[field].values
    except Exception as e:
        print(f"Error in get_column_data for {table_field}: {e}")
        return []


class LoadDataWorkerThread(QThread):
    finished = pyqtSignal()
    error = pyqtSignal(str)
    file_path = None

    def run(self):
        try:
            load_data(self.file_path)
            self.finished.emit()
        except Exception as e:
            self.error.emit(f"Error loading data: {e}")


@debug_log
def load_data(file_path):
    # file_path = filedialog.askopenfilename(title="Select Excel file", filetypes=[("Excel files", "*.xlsx")])
    all_sheets = pd.read_excel(file_path, sheet_name=None)
    solid_formulas = all_sheets['SolidFormulas']
    run_summary = all_sheets['RunSummary']
    # Shorten column names
    run_summary.columns = run_summary.columns.str.replace(r'\}.*', '}', regex=True)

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
        'Magma: Cumulative Fluid Phase Mass ',
        'Magma Mineral aegirine {1}',
        'Magma aegirine {1}',
        'Magma Mineral aenigmatite {1}',
        'Magma aenigmatite {1}',
        'Magma Mineral alloy - liquid {1}',
        'Magma alloy - liquid {1}',
        'Magma Mineral alloy - liquid {2}',
        'Magma alloy - liquid {2}',
        'Magma Mineral alloy - solid {1}',
        'Magma alloy - solid {1}',
        'Magma Mineral alloy - solid {2}',
        'Magma alloy - solid {2}',
        'Magma Mineral amphibole {1}',
        'Magma amphibole {1}',
        'Magma Mineral amphibole {2}',
        'Magma amphibole {2}',
        'Magma Mineral apatite {1}',
        'Magma apatite {1}',
        'Magma Mineral biotite {1}',
        'Magma biotite {1}',
        'Magma Mineral biotite {2}',
        'Magma biotite {2}',
        'Magma Mineral clinopyroxene {1}',
        'Magma clinopyroxene {1}',
        'Magma Mineral clinopyroxene {2}',
        'Magma clinopyroxene {2}',
        'Magma Mineral clinopyroxene {3}',
        'Magma clinopyroxene {3}',
        'Magma Mineral corundum {1}',
        'Magma corundum {1}',
        'Magma Mineral cristobalite {1}',
        'Magma cristobalite {1}',
        'Magma Mineral cummingtonite {1}',
        'Magma cummingtonite {1}',
        'Magma Mineral cummingtonite {2}',
        'Magma cummingtonite {2}',
        'Magma Mineral fayalite {1}',
        'Magma fayalite {1}',
        'Magma Mineral feldspar {1}',
        'Magma feldspar {1}',
        'Magma Mineral feldspar {2}',
        'Magma feldspar {2}',
        'Magma Mineral garnet {1}',
        'Magma garnet {1}',
        'Magma Mineral garnet {2}',
        'Magma garnet {2}',
        'Magma Mineral hornblende {1}',
        'Magma hornblende {1}',
        'Magma Mineral hornblende {2}',
        'Magma hornblende {2}',
        'Magma Mineral kalsilite {1}',
        'Magma kalsilite {1}',
        'Magma Mineral kalsilite {2}',
        'Magma kalsilite {2}',
        'Magma Mineral leucite {1}',
        'Magma leucite {1}',
        'Magma Mineral leucite {2}',
        'Magma leucite {2}',
        'Magma Mineral melilite {1}',
        'Magma melilite {1}',
        'Magma Mineral melilite {2}',
        'Magma melilite {2}',
        'Magma Mineral muscovite {1}',
        'Magma muscovite {1}',
        'Magma Mineral nepheline {1}',
        'Magma nepheline {1}',
        'Magma Mineral nepheline {2}',
        'Magma nepheline {2}',
        'Magma Mineral olivine {1}',
        'Magma olivine {1}',
        'Magma Mineral olivine {2}',
        'Magma olivine {2}',
        'Magma Mineral ortho - oxide {1}',
        'Magma ortho - oxide {1}',
        'Magma Mineral ortho - oxide {2}',
        'Magma ortho - oxide {2}',
        'Magma Mineral orthopyroxene {1}',
        'Magma orthopyroxene {1}',
        'Magma Mineral orthopyroxene {2}',
        'Magma orthopyroxene {2}',
        'Magma Mineral orthopyroxene {3}',
        'Magma orthopyroxene {3}',
        'Magma Mineral perovskite {1}',
        'Magma perovskite {1}',
        'Magma Mineral quartz {1}',
        'Magma quartz {1}',
        'Magma Mineral rhm - oxide {1}',
        'Magma rhm - oxide {1}',
        'Magma Mineral rhm - oxide {2}',
        'Magma rhm - oxide {2}',
        'Magma Mineral rutile {1}',
        'Magma rutile {1}',
        'Magma Mineral sphene {1}',
        'Magma sphene {1}',
        'Magma Mineral spinel {1}',
        'Magma spinel {1}',
        'Magma Mineral spinel {2}',
        'Magma spinel {2}',
        'Magma Mineral tridymite {1}',
        'Magma tridymite {1}',
        'Magma Mineral whitlockite {1}',
        'Magma whitlockite {1}',
        'Magma Mineral sillimanite {1}',
        'Magma sillimanite {1}',
        'Magma Mineral calcite {1}',
        'Magma calcite {1}',
        'Magma Mineral aragonite {1}',
        'Magma aragonite {1}',
        'Magma Mineral magnesite {1}',
        'Magma magnesite {1}',
        'Magma Mineral siderite {1}',
        'Magma siderite {1}',
        'Magma Mineral dolomite {1}',
        'Magma dolomite {1}',
        'Magma Mineral spurrite {1}',
        'Magma spurrite {1}',
        'Magma Mineral tilleyite {1}',
        'Magma tilleyite {1}',
        'Magma Mineral diamond {1}',
        'Magma diamond {1}',
        'Magma Mineral graphite {1}',
        'Magma graphite {1}',
        'Magma Melt SiO2 (wt. %)',
        'Magma Melt TiO2 (wt. %)',
        'Magma Melt Al2O3 (wt. %)',
        'Magma Melt Fe2O3 (wt. %)',
        'Magma Melt Cr2O3 (wt. %)',
        'Magma Melt FeO (wt. %)',
        'Magma Melt MnO (wt. %)',
        'Magma Melt MgO (wt. %)',
        'Magma Melt NiO (wt. %)',
        'Magma Melt CoO (wt. %)',
        'Magma Melt  CaO (wt. %)',
        'Magma Melt Na2O (wt. %)',
        'Magma Melt K2O (wt. %)',
        'Magma Melt P2O5 (wt. %)',
        'Magma Melt H2O (wt. %)',
        'Magma Melt CO2 (wt. %)',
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

    magma_db_columns = [
        "MagmaTemp",
        "WRTemp",
        "TotalMagmaChamberMass",
        "MagmaLiquidMass",
        "MagmaTotalIncrementalMass",
        "MagmaTotalCumulativeMass",
        "MagmaIncrementalFluidPhase",
        "MagmaCumulativeFluidPhase",
        "MagmaMineralAegirine1",
        "MagmaAegirine1",
        "MagmaMineralAenigmate1",
        "MagmaAenigmate1",
        "MagmaMineralAlloyLiquid1",
        "MagmaAlloyLiquid1",
        "MagmaMineralAlloyLiquid2",
        "MagmaAlloyLiquid2",
        "MagmaMineralAlloySolid1",
        "MagmaAlloySolid1",
        "MagmaMineralAlloySolid2",
        "MagmaAlloySolid2",
        "MagmaMineralAmphibole1",
        "MagmaAmphibole1",
        "MagmaMineralAmphibole2",
        "MagmaAmphibole2",
        "MagmaMineralApatite1",
        "MagmaApatite1",
        "MagmaMineralBiotite1",
        "MagmaBiotite1",
        "MagmaMineralBiotite2",
        "MagmaBiotite2",
        "MagmaMineralClinopyroxene1",
        "MagmaClinopyroxene1",
        "MagmaMineralClinopyroxene2",
        "MagmaClinopyroxene2",
        "MagmaMineralClinopyroxene3",
        "MagmaClinopyroxene3",
        "MagmaMineralCorundum1",
        "MagmaCorundum1",
        "MagmaMineralCristobalite1",
        "MagmaCristobalite1",
        "MagmaMineralCummingtonite1",
        "MagmaCummingtonite1",
        "MagmaMineralCummingtonite2",
        "MagmaCummingtonite2",
        "MagmaMineralFayalite1",
        "MagmaFayalite1",
        "MagmaMineralFeldspar1",
        "MagmaFeldspar1",
        "MagmaMineralFeldspar2",
        "MagmaFeldspar2",
        "MagmaMineralGarnet1",
        "MagmaGarnet1",
        "MagmaMineralGarnet2",
        "MagmaGarnet2",
        "MagmaMineralHornblende1",
        "MagmaHornblende1",
        "MagmaMineralHornblende2",
        "MagmaHornBlende2",
        "MagmaMineralKalsilite1",
        "MagmaKalsilite1",
        "MagmaMineralKalsilite2",
        "MagmaKalsilite2",
        "MagmaMineralLeucite1",
        "MagmaLeucite1",
        "MagmaMineralLeucite2",
        "MagmaLeucite2",
        "MagmaMineralMelilite1",
        "MagmaMelilite1",
        "MagmaMineralMelilite2",
        "MagmaMelilite2",
        "MagmaMineralMuscovite1",
        "MagmaMuscovite1",
        "MagmaMineralNepheline1",
        "MagmaNepheline1",
        "MagmaMineralNepheline2",
        "MagmaNepheline2",
        "MagmaMineralOlivine1",
        "MagmaOlivine1",
        "MagmaMineralOlivine2",
        "MagmaOlivine2",
        "MagmaMineralOrthoOxide1",
        "MagmaOrthoOxide1",
        "MagmaMineralOrthoOxide2",
        "MagmaOrthoOxide2",
        "MagmaMineralOrthopyroxene1",
        "MagmaOrthopyroxene1",
        "MagmaMineralOrthopyroxene2",
        "MagmaOrthopyroxene2",
        "MagmaMineralOrthopyroxene3",
        "MagmaOrthopyroxene3",
        "MagmaMineralPerovskite1",
        "MagmaPerovskjte1",
        "MagmaMineralQuartz1",
        "MagmaQuartz1",
        "MagmaMineralRhmOxide1",
        "MagmaRhmOxide1",
        "MagmaMineralRhmOxide2",
        "MagmaRhmOxide2",
        "MagmaMineralRutile1",
        "MagmaRutile1",
        "MagmaMineralSphene1",
        "MagmaSphene1",
        "MagmaMineralSpinel1",
        "MagmaSpinel1",
        "MagmaMineralSpinel2",
        "MagmaSpinel2",
        "MagmaMineralTridymite1",
        "MagmaTridymite1",
        "MagmaMineralWhitlockite1",
        "MagmaWhitlockite1",
        "MagmaMineralSillimanite1",
        "MagmaSillimanite1",
        "MagmaMineralCalcite1",
        "MagmaCalcite1",
        "MagmaMineralAragonite1",
        "MagmaAragonite1",
        "MagmaMineralMagnesite1",
        "MagmaMagnesite1",
        "MagmaMineralSiderite1",
        "MagmaSiderite1",
        "MagmaMineralDolomite1",
        "MagmaDolomite1",
        "MagmaMineralSpurrite1",
        "MagmaSpurrite1",
        "MagmaMineralTilleyite1",
        "MagmaTilleyite1",
        "MagmaMineralDiamond1",
        "MagmaDiamond1",
        "MagmaMineralGraphite1",
        "MagmaGraphite1",
        'SiO2',
        'TiO2',
        'Al2O3',
        'Fe2O3',
        'Cr2O3',
        'FeO',
        'MnO',
        'MgO',
        'NiO',
        'CoO',
        'CaO',
        'Na2O',
        'K2O',
        'P2O5',
        'H2O',
        'CO2',
    ]

    wallrock_db_columns = [
        'WRTemp', 'WRSubMass', 'WRSubResLiqMass', 'WRSubSolMass', 'WRSubResFluidMass',
        'IncWRLiqAddToMagma', 'CumWRLiqAddToMagma', 'WRMassFractofH2O'
    ]

    # Filter columns to those present in the DataFrame
    magma_columns_present = [col for col in magma_columns if col in run_summary.columns]
    wallrock_columns_present = [col for col in wallrock_columns if col in run_summary.columns]

    # Map DataFrame columns to DB columns in order
    magma_column_map = dict(zip(magma_columns, magma_db_columns))
    magma_db_columns_present = [magma_column_map[col] for col in magma_columns_present]

    wallrock_column_map = dict(zip(wallrock_columns, wallrock_db_columns))
    wallrock_db_columns_present = [wallrock_column_map[col] for col in wallrock_columns_present]

    filtered_records = filtered_data[magma_columns_present].to_records(index=False)
    wallrock_filtered = wallrock_filter[wallrock_columns_present].to_records(index=False)

    # Database insertion
    conn = sqlite3.connect('database_prototype.db')
    cursor = conn.cursor()
    # Empty the tables
    cursor.execute('DELETE FROM WallRockTemperature')
    cursor.execute('DELETE FROM MagmaTemperature')

    sql = f'''
        INSERT INTO MagmaTemperature
        ({", ".join(magma_db_columns_present)})
        VALUES ({", ".join(["?"] * len(magma_db_columns_present))})
    '''

    cursor.executemany(sql, filtered_records)

    sql2 = f'''
        INSERT INTO WallRockTemperature
        ({", ".join(wallrock_db_columns_present)})
        VALUES ({", ".join(["?"] * len(wallrock_db_columns_present))})
    '''

    cursor.executemany(sql2, wallrock_filtered)

    cursor.execute('''
                   UPDATE WallRockTemperature
                   SET MagmaTempID = (SELECT MagmaTempID
                                      FROM MagmaTemperature
                                      WHERE MagmaTemperature.WRTemp = WallRockTemperature.WRTemp
                       LIMIT 1
                       )
                   WHERE WRTemp IS NOT NULL
                   ''')

    cursor.execute('''
                   UPDATE MagmaTemperature
                   SET FeOT = (SELECT FeO + 0.8998 * Fe2O3
                               FROM MagmaTemperature)
                   ''')

    cursor.execute('''
                   UPDATE MagmaTemperature
                   SET Fe2O3T = (SELECT Fe2O3 + 1.111 * FeO
                                 FROM MagmaTemperature)
                   ''')

    cursor.execute('''
                   UPDATE MagmaTemperature
                   SET Mghashtag = (SELECT (MgO / 40.30) / (MgO / 40.30 + FeO / 71.85) * 100
                                    FROM MagmaTemperature)
                   ''')

    cursor.execute('''
                   UPDATE MagmaTemperature
                   SET TotalAlkalis = (SELECT Na2O + K2O
                                       FROM MagmaTemperature)
                   ''')

    cursor.execute('''
                   UPDATE MagmaTemperature
                   SET ANK = (SELECT (Al2O3 / 101.961) / (Na2O / 61.979 + K2O / 94.195)
                              FROM MagmaTemperature)
                   ''')

    cursor.execute('''
                   UPDATE MagmaTemperature
                   SET ACNK = (SELECT (Al2O3 / 101.961) / (CaO / 56.079 + Na2O / 61.979 + K2O / 94.195)
                               FROM MagmaTemperature)
                   ''')

    cursor.execute('''
                   UPDATE WallRockTemperature
                   SET MagmaTemp = (SELECT MagmaTemp
                                    FROM MagmaTemperature
                                    WHERE MagmaTemperature.MagmaTempID = WallRockTemperature.MagmaTempID
                       )
                   WHERE MagmaTempID IS NOT NULL
                   ''')

    conn.commit()
    conn.close()


class PlotCanvas(FigureCanvas):
    def __init__(self, parent=None):
        fig = Figure(figsize=(8, 4))
        self.ax = fig.add_subplot(111)
        super().__init__(fig)
        self.setParent(parent)

    @debug_log
    def plot(self, y_data, y_label, x_data, x_label):
        self.ax.clear()
        max_len = max(len(x_data), len(y_data))
        if len(x_data) < max_len:
            x_data = np.concatenate([x_data, np.full(max_len - len(x_data), np.nan)])
        if len(y_data) < max_len:
            y_data = np.concatenate([y_data, np.full(max_len - len(y_data), np.nan)])
        self.ax.plot(x_data, y_data, marker='o')
        self.ax.set_xlabel(x_label)
        self.ax.set_ylabel(y_label)
        self.ax.set_title(f'{y_label} vs {x_label}')
        self.draw()

    def flip_x_axis(self):
        self.ax.invert_xaxis()
        self.draw()

    def flip_y_axis(self):
        self.ax.invert_yaxis()
        self.draw()


class MainWindow(QtWidgets.QMainWindow, Ui_MainWindow):
    def __init__(self, *args, obj=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.setupUi(self)
        self.fields = get_wallrocktemperature_fields()
        self.plot_canvas = PlotCanvas(self)
        toolbar = NavigationToolbar(self.plot_canvas, self)

        # Field list
        self.field_list = QListWidget()
        self.field_list.addItems(self.fields)

        self.choose_file_btn = QtWidgets.QPushButton("Choose File")
        self.choose_file_btn.clicked.connect(self.choose_file_button_clicked)

        # Add/Remove plot buttons
        self.add_plot_btn = QPushButton("Add Plot")
        self.remove_plot_btn = QPushButton("Remove Plot")
        self.add_plot_btn.clicked.connect(self.add_plot)
        self.remove_plot_btn.clicked.connect(self.remove_plot)

        # Flip x/y axis
        self.flip_x_axis_btn = QPushButton("Flip X"
                                           "-Axis")
        self.flip_y_axis_btn = QPushButton("Flip Y-Axis")
        self.flip_x_axis_btn.clicked.connect(self.plot_canvas.flip_x_axis)
        self.flip_y_axis_btn.clicked.connect(self.plot_canvas.flip_y_axis)

        # Layout
        top_layout = QVBoxLayout()
        bottom_layout = QVBoxLayout()
        main_layout = QVBoxLayout()
        top_layout.setDirection(QVBoxLayout.Direction.LeftToRight)
        #top_layout.addWidget(self.field_list)
        top_layout.addWidget(self.choose_file_btn)
        top_layout.addWidget(self.add_plot_btn)
        top_layout.addWidget(self.remove_plot_btn)
        top_layout.addWidget(self.flip_x_axis_btn)
        top_layout.addWidget(self.flip_y_axis_btn)
        top_layout.addSpacing(5)
        bottom_layout.addWidget(self.plot_canvas)
        bottom_layout.addWidget(toolbar)
        main_layout.addLayout(top_layout)
        main_layout.addLayout(bottom_layout)
        main_layout.addSpacing(5)
        main_layout.setDirection(QVBoxLayout.Direction.TopToBottom)
        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        self.plots = []

    def add_plot(self):
        # Select x and y fields
        x_field, ok1 = QInputDialog.getItem(self, "Select X Field", "X Field:", self.fields, 0, False)
        if not ok1:
            return
        y_field, ok2 = QInputDialog.getItem(self, "Select Y Field", "Y Field:", self.fields, 0, False)
        if not ok2:
            return
        x_data = get_column_data(x_field)
        y_data = get_column_data(y_field)
        plot_line, = self.plot_canvas.ax.plot(x_data, y_data, marker='o', label=f"{y_field} vs {x_field}")
        self.plots.append(plot_line)
        self.plot_canvas.ax.set_xlabel(x_field)
        self.plot_canvas.ax.set_ylabel(y_field)
        self.plot_canvas.ax.legend()
        self.plot_canvas.draw()

    def remove_plot(self):
        if self.plots:
            plot_line = self.plots.pop()
            plot_line.remove()
            self.plot_canvas.ax.legend()
            self.plot_canvas.draw()

    def choose_file_button_clicked(self):
        file_path = easygui.fileopenbox(title="Select Excel file", filetypes=["*.xlsx"])
        if file_path:
            try:
                self.progress_dialog = QtWidgets.QProgressDialog("Loading data...", None, 0, 0, self)
                self.progress_dialog.setWindowTitle("Please Wait")
                self.progress_dialog.setLayout(QtWidgets.QVBoxLayout())
                self.progress_dialog.setWindowModality(Qt.WindowModality.ApplicationModal)
                self.progress_dialog.setCancelButton(None)
                self.progress_dialog.show()

                self.worker = LoadDataWorkerThread()
                self.worker.file_path = file_path
                self.worker.error.connect(self.on_worker_error)
                self.worker.finished.connect(self.on_data_loaded)
                self.worker.start()


            except Exception as e:
                print(f"Error loading file: {e}")

    def on_worker_error(self, msg):
        if self.progress_dialog:
            self.progress_dialog.close()
        print(f"Error: {msg}")

    def on_data_loaded(self):
        if self.progress_dialog:
            self.progress_dialog.close()
        self.fields = get_wallrocktemperature_fields()
        self.field_list.clear()
        self.field_list.addItems(self.fields)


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

    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    app.exec()


if __name__ == "__main__":
    main()
