import sqlite3
import pandas as pd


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
    wallrock_filter = run_summary[run_summary['Melts Run Mode'].isin(wr_modes)][['Wallrock Subsystem Mass (grams)']]
    # Create dictionary of selected columns
    columns = [
        'Magma Temperature (°C)',
        'Wallrock Temperature (°C) ',
        'Total Magma Chamber Mass (grams )',
        'Magma Liquid Mass (grams)',
        'Magma: Total Incremental Mass of Crystals (Cumulates) removed as Cumulates (grams)',
        'Magma: Total Cumulative Mass of Crystals (Cumulates) removed as Cumulates (grams)',
        'Magma: Incremental Fluid Phase Mass ',
        'Magma: Cumulative Fluid Phase Mass '
    ]
    filtered_records = filtered_data[columns].to_records(index=False)
    wallrock_mass = wallrock_filter.to_records(index=False)
    # Database insertion
    conn = sqlite3.connect('database_prototype.db')
    cursor = conn.cursor()

    cursor.executemany('''
        INSERT INTO MagmaTemperature 
        (MagmaTemp, WRTemp, TotalMagmaChamberMass, MagmaLiquidMass, MagmaTotalIncrementalMass, 
         MagmaTotalCumulativeMass, MagmaIncrementalFluidPhase, MagmaCumulativeFluidPhase)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', filtered_records)

    cursor.executemany('''
        INSERT INTO WallRockTemperature
        (WRSubMass)
        VALUES (?)
    ''', wallrock_mass)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    main()

