import pandas as pd
from storage import load_transactions
from matplotlib.figure import Figure
from matplotlib import font_manager

def prepare_data():
    df = load_transactions()
    df["Date"] = pd.to_datetime(df["Date"])

    df["Type"] =df["Type"].str.strip().str.lower()
    df["Amount"] =pd.to_numeric(df["Amount"])
    df["Year"] = df["Date"].dt.year
    df["Month"] = df["Date"].dt.month

    return df

def filter_data (year =None, month =None):
    df= prepare_data()
    if year is not None:
        df =df[df["Year"] == year]
    if month is not None:
        df =df[df["Month"] == month]
    return df

def get_summary(year =None, month =None):
    df =filter_data(year, month)

    income =df[df["Type"] == "income"]

    expense =df[df["Type"] =="expense"]#?????????????????????????????

    total_income= income["Amount"].sum()
    total_expense =expense["Amount"].sum()

    balance = total_income -total_expense

    average_expense = expense["Amount"].mean() if not expense.empty else 0
    highest_expense = expense["Amount"].max() if not expense.empty else 0
    lowest_expense = expense["Amount"].min() if not expense.empty else 0

    transaction_count= len(df)

    summary = {
        "Total Income" : total_income,
        "Total Expense" : total_expense,
        "Balance" : balance,
        "Average Expense": average_expense,
        "Highest Expense": highest_expense,
        "Lowest Expense": lowest_expense,
        "Transaction Count" : transaction_count
    }

    return summary

def category_analysis(year=None, month = None):
    df=  filter_data(year, month)
    expense = df[df["Type"] == "expense"]

    totals = expense.groupby("Category")["Amount"].sum()

    totals= totals.sort_values(ascending=False)

    return totals.reset_index()


def monthly_comparison(year =None, month= None):
    df = filter_data(year, month).copy()
    df["Period"] = df["Date"].dt.strftime("%Y-%m")
    df["Income"] = df["Amount"].where(df["Type"] == "income", 0)
    df["Expense"] = df["Amount"].where(df["Type"] == "expense", 0)
    result= df.groupby("Period")[["Income", "Expense"]].sum().reset_index()
    result["Balance"] = result["Income"] - result["Expense"]

    return result


def pie_chart(year =None, month= None):
    data = category_analysis(year, month)
    data= data[data["Amount"]>0]

    fig = Figure(figsize =(6,4), dpi =100)
    ax= fig.add_subplot(111)

    ax.set_title("Expense by Category")

    if data.empty:
        ax.text(0.5,0.5, "No data available", ha ="center")
        ax.set_axis_off()
        return fig

    fonts= {font.name for font in font_manager.fontManager.ttflist}

    choices = [
        "Microsoft JhengHei",
        "Microsoft YaHei",
        "Noto Sans CJK TC",
        "PingFang TC",
        "SimHei"
    ]

    font = next((name for name in choices if name in fonts), "DejaVu Sans")

    colors = [
        "#89CFF0",
        "#FFB6C1",
        "#98D8AA",
        "#FFD580",
        "#C3B1E1",
        "#A3D8D8"
    ]

    ax.pie(
        data["Amount"],
        labels=data["Category"],
        autopct ="%1.1f%%",
        startangle=90,
        colors =colors,
        textprops= {"family" : font}

    )

    fig.tight_layout()

    return fig

def bar_chart(year =None, month =None):
    data=  monthly_comparison(year, month)
    fig = Figure(figsize=(7,4), dpi = 100)
    ax = fig.add_subplot(111)

    ax.set_title("Income vs Expense")

    if data.empty:
        ax.text(0.5,0.5, "No data available",  ha= "center")
        ax.set_axis_off()
        return fig

    x = data.index.to_numpy()

    ax.bar(
        x-0.2,
        data["Income"],
        width = 0.4,
        label = "Income",
        color ="#98D8AA"

    )

    ax.bar(
        x+0.2,
        data["Expense"],
        width=0.4,
        label ="Expense",
        color ="#FF9B9B"

    )
    ax.set_xticks(x)
    ax.set_xticklabels(data["Period"], rotation= 45)
    ax.set_xlabel("Month")
    ax.set_ylabel("Amount (NT$)")
    ax.legend()
    fig.tight_layout()
    return fig

def line_chart(year =None, month =None):
    df = filter_data(year, month).copy()

    expense = df[df["Type"] == "expense"].copy()

    fig = Figure(figsize=(7,4), dpi=100)

    ax =fig.add_subplot(111)

    ax.set_title("Expenses Over Time")


    if expense.empty:
        ax.text(0.5,0.5, "No data available", ha= "center")
        ax.set_axis_off()
        return fig

    if month is not None and year is not None:
        expense["Period"] = expense["Date"].dt.strftime("%Y-%m-%d")
    else: 
        expense["Period"] = expense["Date"].dt.strftime("%Y-%m")

    totals= expense.groupby("Period")["Amount"].sum()
    ax.plot(
        totals.index,
        totals.values,
        marker= "o",
        color = "#6495ED",
        linewidth=2
    )

    ax.set_xlabel("Period")
    ax.set_ylabel("Amount (NT$)")
    ax.set_ylim(bottom=0)
    ax.tick_params(axis="x", rotation =45)
    ax.grid(True, alpha =0.3)
    fig.tight_layout()
    return fig

def export_excel(filename, year= None, month =None):
    df= filter_data(year, month)

    summary = get_summary(year, month)

    category = category_analysis(year, month)

    monthly= monthly_comparison(year,month)

    summary_df = pd.DataFrame(
        summary.items(),
        columns= ["Metric", "Value"]

    )

    try:
        with pd.ExcelWriter(filename, engine="openpyxl") as writer:
            summary_df.to_excel(
                writer,
                sheet_name="Summary",
                index=False

            )

            df.to_excel(
                writer,
                sheet_name="Transactions",
                index= False
            )

            category.to_excel(
                writer, 
                sheet_name= "Categories",
                index= False

            )

            monthly.to_excel(
                writer,
                sheet_name ="Monthly Comparison",
                index =False
            )

            for sheet in writer.sheets.values():
                sheet.freeze_panes = "A2"
                sheet.auto_filter.ref = sheet.dimensions
                for column in sheet.columns:
                    column_letter =column[0].column_letter

                    sheet.column_dimensions[column_letter].width = 22
                    for cell in column:
                        if cell.data_type == "f":
                            cell.data_type = "s"
        return True
    except PermissionError:
        raise PermissionError("Cannot save Excel file. Please close the file first.")


if __name__ == "__main__":
    print("hehe")

    print(prepare_data())

    print(filter_data(2026, 12))

    summary = get_summary(2026, 12)

    for key, value in summary.items():
        print(key, ":", value)

    print(category_analysis(2026, 12))

    print(monthly_comparison(2026))

    pie_chart(2026, 12).savefig("category.png")

    bar_chart(2026).savefig("comparison.png")

    line_chart(2026, 12).savefig("trend.png")

    print(export_excel("report.xlsx", 2026, 12))
