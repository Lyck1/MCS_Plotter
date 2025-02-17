import pandas as pd
from tkinter import Tk, filedialog



def main():
    root = Tk()
    root.withdraw()

    file_path = filedialog.askopenfilename(title="Select Excel file", filetypes=[("Excel files", "*.xlsx")])
    all_sheets = pd.read_excel(file_path, engine='openpyxl', sheet_name=None)
    choose_sheet = all_sheets['SolidFormulas']
    other_sheet = all_sheets['RunSummary']
    print(choose_sheet)
    print(other_sheet)

if __name__=="__main__":
    main()
