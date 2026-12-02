import pandas as pd

def dataframe_to_csv(dataframe):
    return dataframe.to_csv(index=False).encode("utf-8-sig")
