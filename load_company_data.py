import os
import re
import pandas as pd

def load_company_data(ticker, data_dir="data"):
    path = os.path.join(data_dir, ticker)
    
    df_income = pd.read_csv(os.path.join(path, "income_statement_mod.csv"))
    df_balance = pd.read_csv(os.path.join(path, "balance_sheet_mod.csv"))
    df_cash = pd.read_csv(os.path.join(path, "cash_flow_mod.csv"))
    df_price = pd.read_csv(os.path.join(data_dir, "prices.csv"))
    df_price = df_price[df_price["ticker"] == ticker]
    
    df = df_income.merge(df_balance, on="tahun").merge(df_cash, on="tahun")
    df = df.merge(df_price[["tahun", "closing_price"]], on="tahun")
        
    # PROFITABILITY
    df["GPM"] = df["Laba Kotor"] / df["Total Pendapatan"]
    df["OPM"] = df["Laba Usaha"] / df["Total Pendapatan"]
    df["NPM"] = df["Laba Bersih Tahun Berjalan"] / df["Total Pendapatan"]
    df["ROA"] = df["Laba Bersih Tahun Berjalan"] / df["Total Aset"]
    df["ROE"] = df["Laba Bersih Tahun Berjalan"] / df["Total Ekuitas"]
    df["EPS"] = df["Laba Bersih Tahun Berjalan"] / df["Saham Beredar"]
    
    # VALUATION
    df["P/E Ratio"] = df["closing_price"] / df["EPS"]
    df["Price to Book Value"] = df["closing_price"] / (df["Total Ekuitas"] / df["Saham Beredar"])
    df["P/S Ratio"] = df["closing_price"] / (df["Total Pendapatan"] / df["Saham Beredar"])
    
    # GROWTH
    df["Revenue Growth"] = df["Total Pendapatan"].pct_change(fill_method=None)
    df["Net Income Growth"] = df["Laba Bersih Tahun Berjalan"].pct_change(fill_method=None)
    df["EPS Growth"] = df["EPS"].pct_change(fill_method=None)
    
    # FINANCIAL HEALTH
    df["DER"] = df["Total Liabilitas"] / df["Total Ekuitas"]
    df["DAR"] = df["Total Liabilitas"] / df["Total Aset"]
    
    # "PER SHARE" METRICS
    df["Book Value per Share"] = (df["Total Ekuitas"] / df["Saham Beredar"])
    df["Sales per Share"] = (df["Total Pendapatan"] / df["Saham Beredar"])
    
    # FINALIZE
    df["tahun_num"] = df["tahun"].apply(lambda x: int(re.search(r'\d{4}', str(x)).group()) if re.search(r'\d{4}', str(x)) else 0)
    df = df.set_index("tahun")
    return df