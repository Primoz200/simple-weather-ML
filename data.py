import numpy as np
import pandas as pd
import matplotlib as matplt
from pathlib import Path

def joinCSV(dataPath='data'):
    dfs = []

    for file in Path(dataPath).glob("*.csv"):
        df = pd.read_csv(file)
        df = df.dropna(how="all")
        dfs.append(df)

    df = pd.concat(dfs, axis=0, ignore_index=True)
    df.to_csv('data.csv', index=False)

joinCSV()
    
