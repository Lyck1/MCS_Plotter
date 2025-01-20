import pandas as pd
import matplotlib.pyplot as plt
from tkinter import Tk, filedialog
import seaborn as sns
from sqlalchemy import create_engine


def main():
    root = Tk()
    root.withdraw()

    file_path = filedialog.askopenfilename(title="Select Excel file", filetypes=[("Excel files", "*.xlsx")])
    df = pd.read_excel(file_path)

    engine = create_engine('sqlite:///your_local_database.db')
    df.to_sql('my_table', engine, if_exists='replace', index=False)

    df = pd.read_sql_table('my_table', con=engine)

    sns.set_style('darkgrid')
    sns.lineplot(data=df)
    plt.show()

if __name__=="__main__":
    main()
