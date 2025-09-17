import sqlite3
import sys
import os
import pandas as pd
from PyQt6.QtCore import QThread, pyqtSignal


class DataModel:

    def __init__(self):
        self.data = None
        self.file_count = 1

    def load_data(self, file_path):
        try:
            self.data = pd.read_excel(file_path, sheet_name='RunSummary')

            self.load_mcs_data(file_path)
        except Exception as e:
            print(f'Not a valid MCS file: {e}, trying user data file')
            try:
                # Load all sheets as DataFrames
                excel_sheets = pd.read_excel(file_path, sheet_name=None)
                for sheet_name, df in excel_sheets.items():
                    # Only call if required columns are present
                    if any(col in df.columns for col in ["SiO2", "TiO2", "Al2O3", "FeOtot", "MnO", "MgO", "CaO", "Na2O", "K2O", "P2O5", ]):  # basic heuristic
                        self.load_user_data(df)
            except Exception as e:
                print(f'Not a valid user data file: {e}')
            return

    def load_user_data(self, df):
        user_data_columns = [
            "FileNR",
            "SiO2",
            "TiO2",
            "Al2O3",
            "FeOtot",
            "MnO",
            "MgO",
            "CaO",
            "Na2O",
            "K2O",
            "P2O5",
        ]

        df = self.set_user_file_count(df)

        present_columns = [col for col in user_data_columns if col in df.columns]

        if not present_columns:
            print("No valid user data columns found in provided sheet.")
            return None

        filtered_records = df[present_columns].to_records(index=False)
        conn = sqlite3.connect(self.resourcePath('database.db'))
        cursor = conn.cursor()
        sql = f'''
            INSERT INTO UserData
            ({", ".join(present_columns)})
                            VALUES ({", ".join(["?"] * len(present_columns))})
            '''

        cursor.executemany(sql, filtered_records)
        conn.commit()
        conn.close()
        return filtered_records

    def load_mcs_data(self, file_path):
        run_summary_sheet = pd.read_excel(file_path, sheet_name='RunSummary')

        # Remove unwanted characters from column names
        run_summary_sheet.columns = run_summary_sheet.columns.str.replace(r'\}.*', '}', regex=True)

        # Filter to only take data from wanted melts modes
        modes = ['MagmaEquilibrateB', 'MagmaEquilibrateC', 'MagmaIsoTFractionateB']
        wr_modes = ['WallrockChangeBulk']
        filtered_data = run_summary_sheet[run_summary_sheet['Melts Run Mode'].isin(modes)].copy()
        wallrock_filter = run_summary_sheet[run_summary_sheet['Melts Run Mode'].isin(wr_modes)].copy()

        # Add file number
        filtered_data, wallrock_filter = self.set_file_count(filtered_data, wallrock_filter)

        magma_columns = [
            'FileNR',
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
            'FileNR',
            'Wallrock Temperature (°C) ',
            'Wallrock Subsystem Mass (grams)',
            'Wallrock Subsystem Residual Liquid Mass ',
            'Wallrock Subsystem Solid (Crystal) Mass ',
            'Wallrock Subsystem Residual Fluid Mass ',
            'Incremental WR Liquid Added to Magma (grams)',
            'Cumulative WR LIquid Added to Magma (grams)',
            'Wallrock: Mass Fraction of H2O in Incremental Fluid Phase',
            'Wallrock Mineral Mass (grams):  aegirine {1}',
            'Wallrock Mineral Mass (grams):  aenigmate {1}',
            'Wallrock Mineral Mass (grams):  alloyliquid {1}',
            'Wallrock Mineral Mass (grams):  alloyliquid {2}',
            'Wallrock Mineral Mass (grams):  alloysolid {1}',
            'Wallrock Mineral Mass (grams):  alloysolid {2}',
            'Wallrock Mineral Mass (grams):  amphibole {1}',
            'Wallrock Mineral Mass (grams):  amphibole {2}',
            'Wallrock Mineral Mass (grams):  apatite {1}',
            'Wallrock Mineral Mass (grams):  biotite {1}',
            'Wallrock Mineral Mass (grams):  biotite {2}',
            'Wallrock Mineral Mass (grams):  clinopyroxene {1}',
            'Wallrock Mineral Mass (grams):  clinopyroxene {2}',
            'Wallrock Mineral Mass (grams):  clinopyroxene {3}',
            'Wallrock Mineral Mass (grams):  corundum {1}',
            'Wallrock Mineral Mass (grams):  cristobalite {1}',
            'Wallrock Mineral Mass (grams):  cummingtonite {1}',
            'Wallrock Mineral Mass (grams):  cummingtonite {2}',
            'Wallrock Mineral Mass (grams):  fayalite {1}',
            'Wallrock Mineral Mass (grams):  feldspar {1}',
            'Wallrock Mineral Mass (grams):  feldspar {2}',
            'Wallrock Mineral Mass (grams):  garnet {1}',
            'Wallrock Mineral Mass (grams):  garnet {2}',
            'Wallrock Mineral Mass (grams):  hornblende {1}',
            'Wallrock Mineral Mass (grams):  hornBlende {2}',
            'Wallrock Mineral Mass (grams):  kalsilite {1}',
            'Wallrock Mineral Mass (grams):  kalsilite {2}',
            'Wallrock Mineral Mass (grams):  leucite {1}',
            'Wallrock Mineral Mass (grams):  leucite {2}',
            'Wallrock Mineral Mass (grams):  melilite {1}',
            'Wallrock Mineral Mass (grams):  melilite {2}',
            'Wallrock Mineral Mass (grams):  muscovite {1}',
            'Wallrock Mineral Mass (grams):  nepheline {1}',
            'Wallrock Mineral Mass (grams):  nepheline {2}',
            'Wallrock Mineral Mass (grams):  olivine {1}',
            'Wallrock Mineral Mass (grams):  olivine {2}',
            'Wallrock Mineral Mass (grams):  orthooxide {1}',
            'Wallrock Mineral Mass (grams):  orthooxide {2}',
            'Wallrock Mineral Mass (grams):  orthopyroxene {1}',
            'Wallrock Mineral Mass (grams):  orthopyroxene {2}',
            'Wallrock Mineral Mass (grams):  orthopyroxene {3}',
            'Wallrock Mineral Mass (grams):  perovskite {1}',
            'Wallrock Mineral Mass (grams):  quartz {1}',
            'Wallrock Mineral Mass (grams):  rhmoxide {1}',
            'Wallrock Mineral Mass (grams):  rhmoxide {2}',
            'Wallrock Mineral Mass (grams):  rutile {1}',
            'Wallrock Mineral Mass (grams):  sphene {1}',
            'Wallrock Mineral Mass (grams):  spinel {1}',
            'Wallrock Mineral Mass (grams):  spinel {2}',
            'Wallrock Mineral Mass (grams):  tridymite {1}',
            'Wallrock Mineral Mass (grams):  whitlockite {1}',
            'Wallrock Mineral Mass (grams):  sillimanite {1}',
            'Wallrock Mineral Mass (grams):  calcite {1}',
            'Wallrock Mineral Mass (grams):  aragonite {1}',
            'Wallrock Mineral Mass (grams):  magnesite {1}',
            'Wallrock Mineral Mass (grams):  siderite {1}',
            'Wallrock Mineral Mass (grams):  dolomite {1}',
            'Wallrock Mineral Mass (grams):  spurrite {1}',
            'Wallrock Mineral Mass (grams):  tilleyite {1}',
            'Wallrock Mineral Mass (grams):  diamond {1}',
            'Wallrock Mineral Mass (grams):  graphite {1}',

        ]

        magma_db_columns = [
            "FileNR",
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
            'FileNR',
            'WRTemp',
            'WRSubMass',
            'WRSubResLiqMass',
            'WRSubSolMass',
            'WRSubResFluidMass',
            'IncWRLiqAddToMagma',
            'CumWRLiqAddToMagma',
            'WRMassFractofH2O',
            'WRAegirine1',
            'WRAenigmate1',
            'WRAlloyLiquid1',
            'WRAlloyLiquid2',
            'WRAlloySolid1',
            'WRAlloySolid2',
            'WRAmphibole1',
            'WRAmphibole2',
            'WRApatite1',
            'WRBiotite1',
            'WRBiotite2',
            'WRClinopyroxene1',
            'WRClinopyroxene2',
            'WRClinopyroxene3',
            'WRCorundum1',
            'WRCristobalite1',
            'WRCummingtonite1',
            'WRCummingtonite2',
            'WRFayalite1',
            'WRFeldspar1',
            'WRFeldspar2',
            'WRGarnet1',
            'WRGarnet2',
            'WRHornblende1',
            'WRHornBlende2',
            'WRKalsilite1',
            'WRKalsilite2',
            'WRLeucite1',
            'WRLeucite2',
            'WRMelilite1',
            'WRMelilite2',
            'WRMuscovite1',
            'WRNepheline1',
            'WRNepheline2',
            'WROlivine1',
            'WROlivine2',
            'WROrthoOxide1',
            'WROrthoOxide2',
            'WROrthopyroxene1',
            'WROrthopyroxene2',
            'WROrthopyroxene3',
            'WRPerovskite1',
            'WRQuartz1',
            'WRRhmOxide1',
            'WRRhmOxide2',
            'WRRutile1',
            'WRSphene1',
            'WRSpinel1',
            'WRSpinel2',
            'WRTridymite1',
            'WRWhitlockite1',
            'WRSillimanite1',
            'WRCalcite1',
            'WRAragonite1',
            'WRMagnesite1',
            'WRSiderite1',
            'WRDolomite1',
            'WRSpurrite1',
            'WRTilleyite1',
            'WRDiamond1',
            'WRGraphite1',
        ]

        # Filter to only include present columns
        magma_columns_present = [col for col in magma_columns if col in filtered_data.columns]
        wallrock_columns_present = [col for col in wallrock_columns if col in wallrock_filter.columns]

        magma_column_map = dict(zip(magma_columns, magma_db_columns))
        magma_db_columns_present = [magma_column_map[col] for col in magma_columns_present]

        wallrock_column_map = dict(zip(wallrock_columns, wallrock_db_columns))
        wallrock_db_columns_present = [wallrock_column_map[col] for col in wallrock_columns_present]

        filtered_records = filtered_data[magma_columns_present].to_records(index=False)
        wallrock_filtered = wallrock_filter[wallrock_columns_present].to_records(index=False)


        conn = sqlite3.connect(self.resourcePath('database.db'))
        cursor = conn.cursor()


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
                                          LIMIT 1)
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
                                        WHERE MagmaTemperature.MagmaTempID = WallRockTemperature.MagmaTempID)
                       WHERE MagmaTempID IS NOT NULL
                       ''')

        conn.commit()
        conn.close()

    def get_fields(self, current_file):
        try:
            with sqlite3.connect(self.resourcePath('database.db')) as conn:
                cursor = conn.cursor()
                fields = []
                for table in ['WallRockTemperature', 'MagmaTemperature', 'UserData']:
                    cursor.execute(f"PRAGMA table_info({table})")
                    columns = [row[1] for row in cursor.fetchall()][2:]
                    for col in columns:
                        cursor.execute(f"SELECT 1 FROM {table} WHERE FileNR = ? AND {col} IS NOT NULL LIMIT 1"
                                       , (current_file,))
                        if cursor.fetchone():
                            fields.append(f"{table}.{col}")
                return fields
        except sqlite3.Error as e:
            print(f"Database error in get_fields: {e}")
            return []

    def get_column_data(self, table_field, current_file):
        try:
            table, field = table_field.split('.')
            if table == 'MagmaTemperature' or table == 'WallRockTemperature':
                pk = 'MagmaTempID' if table == 'MagmaTemperature' else 'WRTempID'
                query = f"SELECT {field} FROM {table} WHERE FileNR = ? ORDER BY {pk}"
            elif table == 'UserData':
                query = f"SELECT {field} FROM {table} WHERE FileNR = ?"
            with sqlite3.connect(self.resourcePath('database.db')) as conn:
                df = pd.read_sql_query(query, conn, params=(current_file,))
            return df[field].values
        except Exception as e:
            print(f"Error in get_column_data for {table_field}: {e}")
            return []

    def get_column_userdata(self, table_field):
        try:
            table, field = table_field.split('.')
            query = f"SELECT {field} FROM {table}"
            with sqlite3.connect(self.resourcePath('database.db')) as conn:
                df = pd.read_sql_query(query, conn)
            return df[field].values
        except Exception as e:
            print(f"Error in get_column_data for {table_field}: {e}")
            return []

    def set_file_count(self, magma_filtered, wallrock_filtered):
        last_file_nr = self.get_FileNR()
        if last_file_nr is None:
            self.file_count = 1
        else:
            self.file_count = last_file_nr + 1
        magma_filtered['FileNR'] = str(self.file_count)
        wallrock_filtered['FileNR'] = str(self.file_count)
        return magma_filtered, wallrock_filtered

    def set_user_file_count(self, user_data):
        last_file_nr = self.get_FileNR()
        if last_file_nr is None:
            self.file_count = 1
        else:
            self.file_count = last_file_nr + 1
        user_data['FileNR'] = str(self.file_count)
        return user_data


    def empty_db(self):
        conn = sqlite3.connect(self.resourcePath('database.db'))
        cursor = conn.cursor()
        cursor.execute('''DELETE FROM MagmaTemperature''')
        cursor.execute('''DELETE FROM WallRockTemperature''')
        cursor.execute('''DELETE FROM UserData''')
        conn.commit()
        conn.close()

    def get_FileNR(self):
        conn = sqlite3.connect(self.resourcePath('database.db'))
        cursor = conn.cursor()
        cursor.execute('''SELECT MAX(FileNR) FROM MagmaTemperature''')
        magma_filenr_max = cursor.fetchone()[0]

        cursor.execute('''SELECT MAX(FileNR) FROM UserData''')
        user_filenr_max = cursor.fetchone()[0]

        conn.close()


        if magma_filenr_max is not None and user_filenr_max is not None:
            return max(int(magma_filenr_max), int(user_filenr_max))
        elif magma_filenr_max is not None:
            return int(magma_filenr_max)
        elif user_filenr_max is not None:
            return int(user_filenr_max)
        else:
            return None

    def resourcePath(self,relativePath):
        try:
            basePath = sys._MEIPASS
        except Exception:
            basePath = os.path.abspath(".")

        return str(os.path.join(basePath, relativePath))

class LoadDataWorkerThread(QThread):
    finished = pyqtSignal(object)
    error = pyqtSignal(str)

    def __init__(self, file_path):
        super().__init__()
        self.model = DataModel()
        self.file_path = file_path

    def run(self):
        try:
            self.model.load_data(self.file_path)
            self.finished.emit(self.model.get_fields(DataModel.get_FileNR(self.model)))
        except Exception as e:
            self.error.emit(f"Error: {e}")
