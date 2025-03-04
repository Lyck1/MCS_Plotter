import sqlite3

import pandas as pd
from tkinter import Tk, filedialog



def main():
    root = Tk()
    root.withdraw()

    #file_path = filedialog.askopenfilename(title="Select Excel file", filetypes=[("Excel files", "*.xlsx")])
    all_sheets = pd.read_excel('C:/Users/Lucas/OneDrive - Åbo Akademi O365/Magister/MCS-R2AFC_output_PhaseEQ&Traces_example.XLSX', sheet_name=None)
    solid_formulas = all_sheets['SolidFormulas']
    run_summary = all_sheets['RunSummary']

    filtered_data = run_summary[run_summary['Melts Run Mode'] == 'MagmaEquilibrateB'][['Magma Temperature (°C)']]
    print(filtered_data)
    #Connect to database
    conn = sqlite3.connect('database_prototype.db')
    cursor = conn.cursor()




if __name__=="__main__":
    main()
