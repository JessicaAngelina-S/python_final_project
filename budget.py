import pandas as pd
from pathlib import Path
from storage import load_transactions

folder= Path(__file__).parent
file= folder/ "budget.csv"
COLUMN = ["Month", "Category", "Budget"]

def initialize_file():
    if not file.exists():
        df = pd.DataFrame(columns= COLUMN)
        df.to_csv(file, index=False)


def load_budget():
    initialize_file()
    try:
        df= pd.read_csv(file, dtype={
                    "Category" : "string",
                    "Month" : "string"
                })

    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=COLUMN)

    except pd.errors.ParserError:
        raise ValueError("Invalid CSV format")

    except PermissionError:
        raise PermissionError("Can not read file")
    if list(df.columns) != COLUMN:
        raise ValueError("Invalid CSV format") #memmeriksa struktur column
    return df

def save_budget(df):
    try:
        df.to_csv(file, index= False)
    except PermissionError:
         raise PermissionError("Failed to save")


def setmonthly(year, month, amount):
    if not isinstance(year,int) or not 1000<=year <=9999:
        raise ValueError("Invalid year")
    if not isinstance(month,int) or not 1<= month <=12:
            raise ValueError("Invalid month")
    if not isinstance(amount,(int, float)) or amount<=0:
            raise ValueError("Invalid budget amount")
    
    period= f"{year}-{month:02d}"

    df= load_budget()
    mask = (df["Month"] == period)&(df["Category"] == "Overall")

    if mask.any():
         df.loc[mask, "Budget"]=amount

    else:
        new_budget =pd.DataFrame([{
             "Month" : period,
             "Category" : "Overall",
             "Budget" : amount
        }])

        df= pd.concat([df, new_budget], ignore_index=True)
    save_budget(df)

def set_categorybudget(month, category, amount):
    df= load_budget()
    amount=float(amount)
    if amount<=0:
        raise ValueError("Budget must be greater than 0")
    mask= (df["Month"]==month)& (df["Category"]==category)
    if mask.any():
        df.loc[mask,"Budget"] =amount

    else:
        new_budget={
            "Month":month,
            "Category": category,
            "Budget": amount
        }

        new_df =pd.DataFrame([new_budget])
        df= pd.concat([df, new_df], ignore_index=True)
    save_budget(df)
    return True


def get_budget(month, category = "Overall"):
    df=load_budget()

    mask=  (df["Month"]==month) & (df["Category"] == category)

    if not mask.any():
        return None
    return float(df.loc[mask, "Budget"].iloc[0])

def calculate_spending(month, category = "Overall"):
    df =load_transactions()
    df["Date"] = pd.to_datetime(df["Date"])
    df =df[df["Date"].dt.strftime("%Y-%m") == month]
    df= df[df["Type"].str.strip().str.lower()== "expense"]

    if category!= "Overall": 
        df= df[df["Category"]== category]

    return float (df["Amount"].sum())

def calculate_remaining(month, category = "Overall"):
    budget = get_budget(month, category)

    if budget is None:
        return None
    spending = calculate_spending(month, category)

    remaining=  budget - spending
    return remaining


def calculate_usage(month, category= "Overall"):
    budget = get_budget(month, category)
    if budget is None or budget <=0:
        return None

    spending = calculate_spending(month, category)

    usage = spending/budget *100
    return round(usage, 2)

def budget_warning(usage):
    if usage is None:
        return "No budget set"

    if usage> 100:
        return "Over budget"
    elif usage == 100:
        return "Budget reached"

    elif usage >=80:
        return "Warning"
    else:
        return "Safe"



if __name__ == "__main__":
    print("hehe")

    month = "2026-12"
    category = "Food"

    print("Budget:", get_budget(month, category))
    print("Spending:", calculate_spending(month, category))
    print("Remaining:", calculate_remaining(month, category))

    usage = calculate_usage(month, category)

    print("Usage:", usage)
    print("Status:", budget_warning(usage))

    print(budget_warning(50))
    print(budget_warning(80))
    print(budget_warning(100))
    print(budget_warning(120))