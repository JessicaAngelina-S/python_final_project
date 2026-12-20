import pandas as pd
from pathlib import Path

folder = Path(__file__).parent

file = folder / "transaction.csv"

COLUMNS= ["ID", "Date", "Type", "Category", "Amount", "Description"]



def initializefile():
    if not file.exists():
        df = pd.DataFrame(columns= COLUMNS)
        df.to_csv(file,index =False) #stores the columns into the file

# 將舊編號轉換成 T001 格式
def normalize_id(value):
    value = str(value).strip()

    if value.endswith(".0"):
        value = value[:-2]

    if value.startswith("T"):
        return value

    if value.isdigit():
        return f"T{int(value):03d}"

    return value

def load_transactions():
    initializefile()
    try:
        df= pd.read_csv(file, dtype={
            "Description" : "string",
            "Category" : "string"
        }) #read csv and put it into the dataframe
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=COLUMNS)

    except pd.errors.ParserError:
        raise ValueError("Invalid CSV format")

    except PermissionError:
        raise PermissionError("Can not read file")
    if list(df.columns) != COLUMNS:
        raise ValueError("Invalid CSV format")

    
    return df

'''def save_transactions(df):
    try:
        df.to_csv(file, index=False)
        print("資料已儲存至：", file.resolve())
    except PermissionError:
        raise PermissionError("Failed to save file")'''


def save_transactions(df):
    try: 
        df.to_csv(file,index =False)

    except PermissionError:
        raise PermissionError("Failed to save file")

'''def generate_id(df):
    if df.empty:
        return 1
    else:
        return df["ID"].max()+1'''

# 自動產生交易編號
def generate_id(df):
    if df.empty:
        return "T001"

    numbers = []

    for transaction_id in df["ID"]:
        transaction_id = normalize_id(transaction_id)

        if transaction_id.startswith("T") and transaction_id[1:].isdigit():
            numbers.append(int(transaction_id[1:]))

    next_id = max(numbers, default=0) + 1

    return f"T{next_id:03d}"


def add_transactions(date, types, category, amount, description):
    df= load_transactions()
    new_id= generate_id(df)
    new_transaction = {
        "ID" : new_id,
        "Date" : date,
        "Type" : types,
        "Category" : category,
        "Amount" : amount,
        "Description" : description
    }

    new_df = pd.DataFrame([new_transaction])
    # concat = concatenate=  menggabungkan

    df = pd.concat([df, new_df], ignore_index=True)

    save_transactions(df)
    return new_id



def edit_transactions(transaction_id, date, types, category, amount, description):
    df= load_transactions()
    mask = df["ID"] == transaction_id
    if not mask.any():
        return False

    df.loc[mask, "Date"] = date
    df.loc[mask, "Type"] = types
    df.loc[mask, "Category"] = category
    df.loc[mask, "Amount"] = amount
    df.loc[mask, "Description"] = description
    save_transactions(df)
    return True

def delete_transactions(id_):
    df= load_transactions()
    mask = df["ID"] == id_
    if not mask.any():
        return False
    df = df[~mask]

    save_transactions(df)
    return True



def search_transactions(keywords):
    df= load_transactions()

    description_mask= df["Description"].str.contains(keywords, case=False, na=False, regex=False) # cari keyword di kolom description
    # regex reads keywords sebagai string biasa, na membaca data kosong sbg tidak cocok, case=  tidak memperhatikan huruf besar, kecil
    category_mask = df["Category"].str.contains(keywords, case=False, na=False, regex=False)
    
    return df[category_mask | description_mask]







def filter_transactions(start_date= None, end_date = None, months=  None, years= None, category= None, types=None):
    
    df = load_transactions()
    df["Date"] = pd.to_datetime(df["Date"])
    if start_date is not None:
        df = df[df["Date"]>= pd.to_datetime(start_date)]

    if end_date is not None:
        df =df[df["Date"] <= pd.to_datetime(end_date)]

    if months is not None:
        df= df[df["Date"].dt.month == months]

    if years is not None:
        df = df[df["Date"].dt.year ==years]

    if category is not None:
        df =df[df["Category"] == category]

    if types is not None:
        df =df[df["Type"] == types]

    return df


if __name__ == "__main__":





    print("hehe")
    # add_transactions("2026-12-17", "Expense", "Food", 150, "Duck")
    transaction= load_transactions()
    print(transaction)
    print(generate_id(transaction))
    # print(edit_transactions(999, "2026-12-17", "Expense", "Food", 180, "Duck"))
    # print(edit_transactions(2, "2026-12-17", "Expense", "Food", 180, "Duck"))

    # print(load_transactions())


    # print(delete_transactions(2))
    # print(load_transactions())

    # print(search_transactions("chick"))
    # print(search_transactions("FOOD"))
    # print(search_transactions("Duck"))

    # print(filter_transactions(months=12))
    # print(filter_transactions(category="Food"))
    # print(filter_transactions(types="Income"))
    # print(filter_transactions(start_date="2026-12-18"))
    # print(filter_transactions(months=12, category="Food"))

