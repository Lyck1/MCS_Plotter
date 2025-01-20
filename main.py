import pandas as pd
import matplotlib.pyplot as plt
from tkinter import Tk, filedialog
import seaborn as sns
from sqlalchemy import create_engine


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
