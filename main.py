#建立主視窗
from pathlib import Path
import pandas as pd
import storage
from tkinter import messagebox
import budget
import validators
import tkinter as tk
import analysis
from tkinter import ttk, messagebox
from tkinter import filedialog
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from tkinter import ttk #ttk.Treeview適合用來顯示多筆資料。
folder = Path(__file__).parent
budget_file = folder / "budget.csv"
transaction_file = folder / "transaction.csv"
plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei"]
#font.sans-serif：設定 Matplotlib 使用的中文字體。
#Microsoft JhengHei：微軟正黑體
plt.rcParams["axes.unicode_minus"] = False
#axes.unicode_minus：避免負號顯示異常。
root = tk.Tk() #這裡的 root 是我們建立的主視窗物件。
root.title("個人消費記賬與分析工具")
root.geometry("1200x750")
#把主視窗分爲左右兩個區域
#左側選單
sidebar = tk.Frame(root,width=220,bg="#243247") #在 root 主視窗裡建立一個 Frame，並將它命名為 sidebar
#右側內容
content = tk.Frame(root,bg="#F1F3F6")#第一個參數root就是其父容器
sidebar.pack(side="left", fill="y")
# pack幫元件安排位置 side="left"靠左排列 fill="y"沿垂直方向填滿
sidebar.pack_propagate(False)#不要讓 Frame 因為內部元件的大小而自動改變尺寸。
content.pack(side="right", fill="both", expand=True)
#fill="both" 水平和垂直都填滿 expand=True允許元件擴展，使用剩餘空間
#左側選單加入文字
title = tk.Label(sidebar, text="PERSONAL FINANCE",fg="white",font=("Arial", 12, "bold"),bg="#243247") #tk.Label()：建立文字元件。
title.pack(padx=20, pady=12) #padx水平 pady垂直
#建立選單按鈕
pages = {"Dashboard": tk.Frame(content, bg="#F1F3F6"), #顯示儀表板 【1】
    "Transactions": tk.Frame(content, bg="#F1F3F6"), #顯示交易管理 【2】
    "Budget Management": tk.Frame(content, bg="#F1F3F6"), #顯示預算管理 【4】
    "Analytics&Reports": tk.Frame(content, bg="#F1F3F6")} #顯示資料分析 【3】
def switch_page(page_name):#只顯示想要的界面 隱藏其他界面
    for frame in pages.values(): #pages.values() 取得五個頁面
        frame.pack_forget()
    pages[page_name].pack(fill="both", expand=True)
switch_page("Dashboard")
for page in pages: #利用迴圈裡建立按鈕
    btn = tk.Button(sidebar, text=page,bg="#243247",fg="white",
                    command=lambda name=page: switch_page(name))
    #lambda 匿名函數,如果寫command=switch_page("Transactions") 這樣程式在建立按鈕時就會立即執行函數，而不是等到點擊。
    #command=lambda: switch_page("Transactions")：點擊時才執行帶參數的函數。
    btn.pack()#讓按鈕顯示出來。

#建立dashboard_page界面
dashboard_page = pages["Dashboard"]
title=tk.Label(dashboard_page,text=("財務總覽"),font=("Arial", 24, "bold"),bg="#F1F3F6",fg="black")
title.pack(side="left")
summary_frame = tk.Frame(dashboard_page, bg="#F1F3F6")
summary_frame.pack(fill="x", padx=30, pady=20)
income_card = tk.Frame(summary_frame,bg="#E8F1FA",width=280,height=130)
income_card.pack_propagate(False)
income_card.pack(side="left", padx=10)
income_title = tk.Label(
    income_card,
    text="總收入",
    bg="#E8F1FA"
)
def get_transaction_data():
    if transaction_file.exists():
        return pd.read_csv(transaction_file)

    return pd.DataFrame(
        columns=["ID", "Date", "Type", "Category", "Amount", "Description"]
    )
def get_budget_data():
    if budget_file.exists():
        return pd.read_csv(budget_file)

    return pd.DataFrame(
        columns=["Month", "Category", "Budget"]
    )
income_context=tk.Label(income_card,
                        text="NT$0",
                        font=("Arial",20, "bold"),
                        bg="#E8F1FA")
expense_card = tk.Frame(summary_frame,bg="#FCEBE9",width=280,height=130)
expense_card.pack_propagate(False)
expense_card.pack(side="left", padx=10)
expense_title = tk.Label(
    expense_card,
    text="總支出",
    bg="#FCEBE9"
)
expense_context=tk.Label(expense_card,
                        text="NT$ 12,000",
                        font=("Arial",20, "bold"),
                        bg="#FCEBE9")
balance_card = tk.Frame(summary_frame,bg="#E9F3EC",width=280,height=130)
balance_card.pack_propagate(False)
balance_card.pack(side="left", padx=10)
balance_title = tk.Label(
    balance_card,
    text="目前餘額",
    bg="#E9F3EC"
)
balance_context=tk.Label(balance_card,
                        text="NT$ 18,000",
                        font=("Arial",20, "bold"),
                        bg="#E9F3EC")
income_title.pack(pady=(25, 10))
expense_title.pack(pady=(25, 10))
balance_title.pack(pady=(25, 10))
income_context.pack()
expense_context.pack()
balance_context.pack()

#圖表部分
chart_frame = tk.Frame(dashboard_page, bg="#F1F3F6")
chart_frame.pack(fill="both", expand=True, padx=30, pady=20)
income_chart_frame = tk.Frame(chart_frame, bg="white")
income_chart_frame.pack(side="left", fill="both", expand=True, padx=10)
category_chart_frame = tk.Frame(chart_frame, bg="white")
category_chart_frame.pack(side="left", fill="both", expand=True, padx=10)
#建立收支趨勢長條圖
income_fig=Figure(figsize=(5, 2.5), dpi=100) #figsize：畫布大小，dpi：解析度
income_ax = income_fig.add_subplot(111) #建立好坐標軸才能畫圖
#Matplotlib 長條圖的基本語法：ax.bar(x, height) x：每個長條的名稱。height：每個長條的高度，也就是金額。
income_ax.set_title("每月收支趨勢長條圖")
income_ax.set_ylabel("金額")
income_ax.set_xlabel("月份")
labels = ["收入", "支出"]
values = [30000, 12000]
income_ax.bar(labels, values,color=["#7BAFD4", "#E8958B"])
#基本語法：canvas = FigureCanvasTkAgg(fig, master=frame) fig：要顯示的 Matplotlib 畫布。master：要把圖表放在哪個 Tkinter 容器裡。
canvas = FigureCanvasTkAgg(income_fig, master=income_chart_frame)
canvas.get_tk_widget().pack()
# 建立支出類別圓餅圖
category_fig = Figure(figsize=(5, 2.5), dpi=100)
category_ax = category_fig.add_subplot(111) #將畫布分成 1 行、1 列，並在第 1 個位置建立圖表。
category_ax.set_title("支出類別比例")
categories = ["餐飲", "交通", "購物", "娛樂"]
expenses = [5000, 2000, 3000, 2000]
category_ax.pie(
    expenses,
    labels=categories,
    autopct="%1.1f%%", #autopct：顯示各類別所占的百分比。
    startangle=90 #startangle=90：設定圓餅圖的起始角度。
) 
category_canvas = FigureCanvasTkAgg(
    category_fig,
    master=category_chart_frame
)
category_canvas.get_tk_widget().pack()

#建立“近期交易記錄”部分
recent_frame=tk.Frame(dashboard_page, bg="#F1F3F6")
recent_frame.pack(fill="x", padx=30, pady=10)
recent_title = tk.Label(
    recent_frame,
    text="近期交易紀錄",
    font=("Arial", 16, "bold"),
    bg="#F1F3F6"
)
recent_title.pack(side="left")
columns = ("ID", "Date", "Type","Category","Amount","Description")
transaction_table = ttk.Treeview(
    recent_frame,
    columns=columns,
    show="headings" ,#只顯示欄位標題，不顯示 Treeview 預設的樹狀欄位。
    height=4 #表格預設顯示 4 行資料
)
transaction_table.heading("ID", text="交易編號")
transaction_table.column("ID", width=70)
transaction_table.heading("Date", text="日期")
transaction_table.column("Date", width=110)
transaction_table.heading("Type", text="類型")
transaction_table.column("Type", width=80)
transaction_table.heading("Category", text="類別")
transaction_table.column("Category", width=100)
transaction_table.heading("Amount", text="金額")
transaction_table.column("Amount", width=100)
transaction_table.heading("Description", text="描述")
transaction_table.column("Description", width=250)
transaction_table.pack(fill="both", expand=True, padx=10, pady=10)
#把交易資料插進表格
transaction_table.insert(
    "", #插入根層級，不使用樹狀父項目
    "end", #將資料放在表格最後面
    values=("002", "2026-12-18", "Income", "Salary", 5000, "兼職收入")
)
def update_dashboard():
    pass

#建立預算進度區域
budget_frame=tk.Frame(dashboard_page, bg="#F1F3F6")
budget_frame.pack(fill="x", padx=30,pady=10)
budget_title = tk.Label(
    budget_frame,
    text="本月預算使用情況",
    font=("Arial", 16, "bold"),
    bg="#F1F3F6"
)
budget_title.pack(anchor="w", pady=10)
budget_progress = ttk.Progressbar(
    budget_frame,
    length=500,
    mode="determinate",
    maximum=100,
    value=0
)
budget_progress.pack(fill="x", padx=30,pady=10)

# 建立 Budget Management 頁面
budget_page = pages["Budget Management"]

budget_info = tk.Label(
    budget_frame,
    text="預算使用：NT$ 0 / NT$ 0 (0%)",
    bg="#F1F3F6",
    font=("Arial", 11)
)
budget_info.pack(anchor="e", padx=30)
#更新dashboard數據
def update_dashboard():

    # 1. 讀取 CSV
    transactions = get_transaction_data()
    budgets = get_budget_data()

    # 2. 計算總收入與總支出
    if not transactions.empty:

        transactions["Amount"] = pd.to_numeric(
            transactions["Amount"],
            errors="coerce"
        ).fillna(0)

        transactions["Type"] = (
            transactions["Type"].astype(str).str.strip().str.lower()
        )

        total_income = transactions.loc[
            transactions["Type"] == "income", "Amount"
        ].sum()

        total_expense = transactions.loc[
            transactions["Type"] == "expense", "Amount"
        ].sum()

    else:
        total_income = 0
        total_expense = 0

    # 3. 計算餘額
    balance = total_income - total_expense

    income_context.config(
        text=f"NT$ {total_income:,.0f}"
    )

    expense_context.config(
        text=f"NT$ {total_expense:,.0f}"
    )

    balance_context.config(
        text=f"NT$ {balance:,.0f}"
    )

    # 4. 計算本月預算使用情況
    current_month = pd.Timestamp.today().strftime("%Y-%m")

    month_budgets = budgets[
        budgets["Month"].astype(str) == current_month
    ].copy()

    if not month_budgets.empty:

        month_budgets["Budget"] = pd.to_numeric(
            month_budgets["Budget"],
            errors="coerce"
        ).fillna(0)

        overall_budget = month_budgets[
            month_budgets["Category"].astype(str).str.lower() == "overall"
        ]

        if not overall_budget.empty:
            total_budget = overall_budget["Budget"].sum()
        else:
            total_budget = month_budgets["Budget"].sum()

    else:
        total_budget = 0

    # 計算本月實際支出
    if not transactions.empty:

        transactions["Date"] = pd.to_datetime(
            transactions["Date"],
            errors="coerce"
        )

        current_expenses = transactions[
            (transactions["Date"].dt.strftime("%Y-%m") == current_month) &
            (transactions["Type"] == "expense")
        ]

        current_expense = current_expenses["Amount"].sum()

    else:
        current_expense = 0

    # 計算預算使用百分比
    if total_budget > 0:
        percentage = current_expense / total_budget * 100
    else:
        percentage = 0

    budget_progress["value"] = min(percentage, 100)

    budget_info.config(
        text=(
            f"預算使用：NT$ {current_expense:,.0f} / "
            f"NT$ {total_budget:,.0f} ({percentage:.1f}%)"
        )
    )

    # 5. 更新近期交易記錄
    for item in transaction_table.get_children():
        transaction_table.delete(item)

    if not transactions.empty:

        recent_transactions = transactions.sort_values(
            by="Date",
            ascending=False
        ).head(5)

        for _, row in recent_transactions.iterrows():

            transaction_table.insert(
                "",
                "end",
                values=(
                    row["ID"],
                    row["Date"].strftime("%Y-%m-%d")
                    if pd.notna(row["Date"]) else "",
                    row["Type"],
                    row["Category"],
                    row["Amount"],
                    row["Description"]
                )
            )
        # 6. 更新每月收支趨勢圖

    if not transactions.empty:

        monthly_data = transactions.dropna(
            subset=["Date"]
        ).copy()

        monthly_data["Month"] = (
            monthly_data["Date"].dt.strftime("%Y-%m")
        )

        monthly_summary = monthly_data.pivot_table(
            index="Month",
            columns="Type",
            values="Amount",
            aggfunc="sum",
            fill_value=0
        )

        monthly_summary = monthly_summary.sort_index().tail(4)

        months = monthly_summary.index.tolist()

        income_values = monthly_summary.get(
            "income",
            pd.Series(0, index=months)
        ).tolist()

        expense_values = monthly_summary.get(
            "expense",
            pd.Series(0, index=months)
        ).tolist()

    else:
        months = []
        income_values = []
        expense_values = []

    income_ax.clear()

    income_ax.set_title("每月收支趨勢")
    income_ax.set_ylabel("金額")
    income_ax.set_xlabel("月份")

    x = range(len(months))

    width = 0.35

    income_ax.bar(
        [i - width / 2 for i in x],
        income_values,
        width,
        label="收入",
        color="#7BAFD4"
    )

    income_ax.bar(
        [i + width / 2 for i in x],
        expense_values,
        width,
        label="支出",
        color="#E8958B"
    )

    income_ax.set_xticks(list(x))
    income_ax.set_xticklabels(months)

    income_ax.legend()

    income_fig.tight_layout()
    canvas.draw()
        # 7. 更新支出類別比例圖

    category_data = transactions[
        transactions["Type"] == "expense"
    ]

    category_summary = category_data.groupby(
        "Category"
    )["Amount"].sum()

    category_ax.clear()

    category_ax.set_title("支出類別比例")

    if not category_summary.empty:

        category_ax.pie(
            category_summary.values,
            labels=category_summary.index,
            autopct="%1.1f%%",
            startangle=90
        )

    category_fig.tight_layout()
    category_canvas.draw()
update_dashboard()
# 建立輸入區域
budget_input_frame = tk.Frame(budget_page, bg="white")
budget_input_frame.pack(fill="x", padx=30, pady=10)

# 年份
tk.Label(budget_input_frame, text="年份", bg="white").grid(
    row=0, column=0, padx=10, pady=10
)
year_entry = tk.Entry(budget_input_frame, width=15)
year_entry.grid(row=0, column=1, padx=10)

# 月份
tk.Label(budget_input_frame, text="月份", bg="white").grid(
    row=0, column=2, padx=10, pady=10
)
month_entry = tk.Entry(budget_input_frame, width=15)
month_entry.grid(row=0, column=3, padx=10)

# 每月總預算
tk.Label(budget_input_frame, text="每月總預算", bg="white").grid(
    row=1, column=0, padx=10, pady=10
)
total_entry = tk.Entry(budget_input_frame, width=15)
total_entry.grid(row=1, column=1, padx=10)

# 類別
tk.Label(budget_input_frame, text="支出類別", bg="white").grid(
    row=2, column=0, padx=10, pady=10
)
category_entry = tk.Entry(budget_input_frame, width=15)
category_entry.grid(row=2, column=1, padx=10)

# 類別預算
tk.Label(budget_input_frame, text="類別預算", bg="white").grid(
    row=2, column=2, padx=10, pady=10
)
category_amount_entry = tk.Entry(budget_input_frame, width=15)
category_amount_entry.grid(row=2, column=3, padx=10)


# 設定每月總預算
def save_monthly_budget():
    try:
        year = int(year_entry.get())
        month = int(month_entry.get())
        amount = float(total_entry.get())

        budget.setmonthly(year, month, amount)

        messagebox.showinfo("成功", "每月總預算設定成功")

    except ValueError as e:
        messagebox.showerror("錯誤", str(e))

    except PermissionError as e:
        messagebox.showerror("錯誤", str(e))


# 設定類別預算
def save_category_budget():
    try:
        year = int(year_entry.get())
        month = int(month_entry.get())
        period = f"{year}-{month:02d}"

        category = category_entry.get()
        amount = float(category_amount_entry.get())

        budget.set_categorybudget(period, category, amount)

        messagebox.showinfo("成功", "類別預算設定成功")

    except ValueError as e:
        messagebox.showerror("錯誤", str(e))

    except PermissionError as e:
        messagebox.showerror("錯誤", str(e))


# 查詢預算
def show_budget():
    try:
        year = int(year_entry.get())
        month = int(month_entry.get())
        period = f"{year}-{month:02d}"

        # 查詢每月總預算
        total = budget.get_budget(period)

        # 查詢類別預算
        category = category_entry.get()

        category_amount = None
        if category:
            category_amount = budget.get_budget(period, category)

        total_result.config(
            text=f"每月總預算：{total if total is not None else '尚未設定'}"
        )

        category_result.config(
            text=f"類別預算：{category_amount if category_amount is not None else '尚未設定'}"
        )

    except ValueError as e:
        messagebox.showerror("錯誤", str(e))


# 操作按鈕
button_frame = tk.Frame(budget_page, bg="#F1F3F6")
button_frame.pack(padx=30, pady=15)

tk.Button(
    button_frame,
    text="設定每月總預算",
    command=save_monthly_budget
).pack(side="left", padx=10)

tk.Button(
    button_frame,
    text="設定類別預算",
    command=save_category_budget
).pack(side="left", padx=10)

tk.Button(
    button_frame,
    text="查詢預算",
    command=show_budget
).pack(side="left", padx=10)


# 預算查詢結果
result_frame = tk.Frame(budget_page, bg="white")
result_frame.pack(fill="x", padx=30, pady=15)

total_result = tk.Label(
    result_frame,
    text="每月總預算：",
    font=("Arial", 14),
    bg="white"
)
total_result.pack(anchor="w", padx=20, pady=10)

category_result = tk.Label(
    result_frame,
    text="類別預算：",
    font=("Arial", 14),
    bg="white"
)
category_result.pack(anchor="w", padx=20, pady=10)

# ==========================================
# Transactions 交易管理界面
# ==========================================

transaction_page = pages["Transactions"]

# 頁面標題
transaction_title = tk.Label(
    transaction_page,
    text="交易管理",
    font=("Arial", 24, "bold"),
    bg="#F1F3F6"
)
transaction_title.pack(anchor="w", padx=30, pady=15)


# ==========================================
# 交易輸入區域
# ==========================================

transaction_input = tk.Frame(
    transaction_page,
    bg="white"
)
transaction_input.pack(fill="x", padx=30, pady=10)


# 交易編號
tk.Label(
    transaction_input,
    text="交易編號",
    bg="white"
).grid(row=0, column=0, padx=10, pady=8)

id_entry = tk.Entry(transaction_input, width=15)
id_entry.grid(row=0, column=1, padx=10)
id_entry.config(state="readonly")


# 日期
tk.Label(
    transaction_input,
    text="日期 (YYYY-MM-DD)",
    bg="white"
).grid(row=0, column=2, padx=10, pady=8)

date_entry = tk.Entry(transaction_input, width=15)
date_entry.grid(row=0, column=3, padx=10)


# 類型
tk.Label(
    transaction_input,
    text="類型 (income/expense)",
    bg="white"
).grid(row=1, column=0, padx=10, pady=8)

type_entry = tk.Entry(transaction_input, width=15)
type_entry.grid(row=1, column=1, padx=10)


# 類別
tk.Label(
    transaction_input,
    text="類別(餐飲, 交通, 購物, 住房, 娛樂, 其他)",
    bg="white"
).grid(row=1, column=2, padx=10, pady=8)

category_entry = tk.Entry(transaction_input, width=15)
category_entry.grid(row=1, column=3, padx=10)


# 金額
tk.Label(
    transaction_input,
    text="金額",
    bg="white"
).grid(row=2, column=0, padx=10, pady=8)

amount_entry = tk.Entry(transaction_input, width=15)
amount_entry.grid(row=2, column=1, padx=10)


# 描述
tk.Label(
    transaction_input,
    text="描述",
    bg="white"
).grid(row=2, column=2, padx=10, pady=8)

description_entry = tk.Entry(transaction_input, width=15)
description_entry.grid(row=2, column=3, padx=10)


# ==========================================
# 清空輸入欄位
# ==========================================

def clear_transaction_inputs():

    id_entry.config(state="normal")
    id_entry.delete(0, tk.END)
    id_entry.config(state="readonly")

    for entry in (
        date_entry,
        type_entry,
        category_entry,
        amount_entry,
        description_entry
    ):
        entry.delete(0, tk.END)


# ==========================================
# 驗證交易資料
# ==========================================

def validate_transaction_inputs():

    # 必填欄位
    for value in (
        date_entry.get(),
        type_entry.get(),
        category_entry.get()
    ):
        valid, result = validators.validate_required(value)

        if not valid:
            raise ValueError(result)

    # 日期驗證
    valid, date = validators.validate_date(date_entry.get())

    if not valid:
        raise ValueError(date)

    # 類型驗證
    valid, types = validators.validate_transaction_type(
        type_entry.get().strip()
    )

    if not valid:
        raise ValueError(types)

    # 類別驗證
    valid, category = validators.validate_category(
        category_entry.get().strip()
    )

    if not valid:
        raise ValueError(category)

    # 金額驗證
    valid, amount = validators.validate_amount(
        amount_entry.get()
    )

    if not valid:
        raise ValueError(amount)

    # 描述可以留空
    description = description_entry.get().strip()

    return (
        date.strftime("%Y-%m-%d"),
        types,
        category,
        amount,
        description
    )


# ==========================================
# 交易資料表
# ==========================================

transaction_table_frame = tk.Frame(transaction_page)

transaction_columns = (
    "ID",
    "Date",
    "Type",
    "Category",
    "Amount",
    "Description"
)

transaction_table = ttk.Treeview(
    transaction_table_frame,
    columns=transaction_columns,
    show="headings",
    height=10
)

for column in transaction_columns:

    transaction_table.heading(
        column,
        text=column
    )

    transaction_table.column(
        column,
        width=130,
        anchor="center"
    )

transaction_table.pack(fill="both", expand=True)


# ==========================================
# 載入交易資料
# ==========================================

def refresh_transactions():

    for item in transaction_table.get_children():
        transaction_table.delete(item)

    try:
        df = storage.load_transactions()

        for _, row in df.iterrows():

            transaction_table.insert(
                "",
                "end",
                values=(
                    row["ID"],
                    row["Date"],
                    row["Type"],
                    row["Category"],
                    row["Amount"],
                    row["Description"]
                )
            )

    except (ValueError, PermissionError) as e:
        messagebox.showerror("錯誤", str(e))


# ==========================================
# 新增交易
# ==========================================

def add_transaction():

    try:

        date, types, category, amount, description = (
            validate_transaction_inputs()
        )

        new_id = storage.add_transactions(
            date,
            types,
            category,
            amount,
            description
        )

        refresh_transactions()
        clear_transaction_inputs()

        messagebox.showinfo(
            "成功",
            f"新增交易成功！交易編號：{new_id}"
        )

    except (ValueError, PermissionError) as e:

        messagebox.showerror("錯誤", str(e))


# ==========================================
# 選取交易資料
# ==========================================

def select_transaction(event):

    selected = transaction_table.selection()

    if not selected:
        return

    values = transaction_table.item(
        selected[0],
        "values"
    )

    id_entry.config(state="normal")
    id_entry.delete(0, tk.END)
    id_entry.insert(0, values[0])
    id_entry.config(state="readonly")

    for entry, value in zip(
        (
            date_entry,
            type_entry,
            category_entry,
            amount_entry,
            description_entry
        ),
        values[1:]
    ):

        entry.delete(0, tk.END)
        entry.insert(0, value)


transaction_table.bind(
    "<<TreeviewSelect>>",
    select_transaction
)


# ==========================================
# 修改交易
# ==========================================

def update_transaction():

    try:

        transaction_id = id_entry.get()

        valid, result = validators.validate_transaction_id(
            transaction_id
        )

        if not valid:
            raise ValueError(result)

        date, types, category, amount, description = (
            validate_transaction_inputs()
        )

        result = storage.edit_transactions(
            transaction_id,
            date,
            types,
            category,
            amount,
            description
        )

        if result:

            refresh_transactions()
            clear_transaction_inputs()

            messagebox.showinfo(
                "成功",
                "交易修改成功！"
            )

        else:

            messagebox.showwarning(
                "提示",
                "找不到該交易編號"
            )

    except (ValueError, PermissionError) as e:

        messagebox.showerror("錯誤", str(e))


# ==========================================
# 刪除交易
# ==========================================

def remove_transaction():

    try:

        transaction_id = id_entry.get()

        valid, result = validators.validate_transaction_id(
            transaction_id
        )

        if not valid:
            raise ValueError(result)

        if not messagebox.askyesno(
            "確認刪除",
            f"確定刪除交易 {transaction_id} 嗎？"
        ):
            return

        result = storage.delete_transactions(
            transaction_id
        )

        if result:

            refresh_transactions()
            clear_transaction_inputs()

            messagebox.showinfo(
                "成功",
                "交易刪除成功！"
            )

        else:

            messagebox.showwarning(
                "提示",
                "找不到該交易編號"
            )

    except (ValueError, PermissionError) as e:

        messagebox.showerror("錯誤", str(e))


# ==========================================
# 搜尋交易
# ==========================================

def search_transaction():

    try:

        keyword = search_entry.get().strip()

        df = storage.search_transactions(keyword)

        display_transactions(df)

    except (ValueError, PermissionError) as e:

        messagebox.showerror("錯誤", str(e))


# ==========================================
# 顯示搜尋及篩選結果
# ==========================================

def display_transactions(df):

    for item in transaction_table.get_children():
        transaction_table.delete(item)

    for _, row in df.iterrows():

        transaction_table.insert(
            "",
            "end",
            values=(
                row["ID"],
                pd.to_datetime(row["Date"]).strftime("%Y-%m-%d"),
                row["Type"],
                row["Category"],
                row["Amount"],
                row["Description"]
            )
        )


# ==========================================
# 日期篩選
# ==========================================

def filter_transaction():

    try:

        start_date = start_date_entry.get().strip() or None
        end_date = end_date_entry.get().strip() or None

        # 驗證開始日期
        if start_date is not None:

            valid, result = validators.validate_date(start_date)

            if not valid:
                raise ValueError(result)

        # 驗證結束日期
        if end_date is not None:

            valid, result = validators.validate_date(end_date)

            if not valid:
                raise ValueError(result)

        # 確認日期順序
        if start_date and end_date:

            if start_date > end_date:
                raise ValueError("開始日期不能晚於結束日期")

        df = storage.filter_transactions(
            start_date=start_date,
            end_date=end_date
        )

        display_transactions(df)

    except (ValueError, PermissionError) as e:

        messagebox.showerror("錯誤", str(e))


# ==========================================
# 操作按鈕
# ==========================================

transaction_button_frame = tk.Frame(
    transaction_page,
    bg="#F1F3F6"
)

transaction_button_frame.pack(pady=8)

tk.Button(
    transaction_button_frame,
    text="新增交易",
    command=add_transaction
).pack(side="left", padx=8)

tk.Button(
    transaction_button_frame,
    text="修改交易",
    command=update_transaction
).pack(side="left", padx=8)

tk.Button(
    transaction_button_frame,
    text="刪除交易",
    command=remove_transaction
).pack(side="left", padx=8)

tk.Button(
    transaction_button_frame,
    text="清空欄位",
    command=clear_transaction_inputs
).pack(side="left", padx=8)

tk.Button(
    transaction_button_frame,
    text="重新載入",
    command=refresh_transactions
).pack(side="left", padx=8)


# ==========================================
# 搜尋區域
# ==========================================

search_frame = tk.Frame(
    transaction_page,
    bg="#F1F3F6"
)

search_frame.pack(pady=5)

tk.Label(
    search_frame,
    text="搜尋關鍵字：",
    bg="#F1F3F6"
).pack(side="left", padx=5)

search_entry = tk.Entry(
    search_frame,
    width=20
)

search_entry.pack(side="left", padx=5)

tk.Button(
    search_frame,
    text="搜尋",
    command=search_transaction
).pack(side="left", padx=5)


# ==========================================
# 日期篩選區域
# ==========================================

filter_frame = tk.Frame(
    transaction_page,
    bg="#F1F3F6"
)

filter_frame.pack(pady=5)

tk.Label(
    filter_frame,
    text="開始日期：",
    bg="#F1F3F6"
).pack(side="left", padx=5)

start_date_entry = tk.Entry(
    filter_frame,
    width=15
)

start_date_entry.pack(side="left", padx=5)

tk.Label(
    filter_frame,
    text="結束日期：",
    bg="#F1F3F6"
).pack(side="left", padx=5)

end_date_entry = tk.Entry(
    filter_frame,
    width=15
)

end_date_entry.pack(side="left", padx=5)

tk.Button(
    filter_frame,
    text="篩選",
    command=filter_transaction
).pack(side="left", padx=5)



# 初次載入資料表
transaction_table_frame.pack(
    fill="both",
    expand=True,
    padx=30,
    pady=10
)

refresh_transactions()

def build_reports(page):
    bg = "#F1F3F6"
    tk.Label(
        page,
        text="分析與報表",
        bg=bg,
        fg="#243247",
        font=("Microsoft JhengHei", 20, "bold")
    ).pack(anchor="w", padx=24, pady=14)

    controls = tk.Frame(page, bg=bg)
    controls.pack(fill="x", padx=24)

    def selector(title, values, width):
        tk.Label(
            controls,
            text=title,
            bg=bg
        ).pack(side="left")
        box = ttk.Combobox(
            controls,
            values=values,
            state="readonly",
            width=width
        )
        box.current(0)  # Memilih pilihan pertama sebagai default.

        box.pack(side="left", padx=(4, 12))

        return box
    year_box = selector("年份", ["全部"], 7)
    month_box = selector("月份", ["全部"] + list(range(1, 13)), 5)
    chart_box = selector(
        "圖表",
        ["支出類別", "收支比較", "支出趨勢"],
        10
    )

    stats = tk.Frame(page, bg=bg)

    stats.pack(fill="x", padx=20, pady=(16, 6))

    cards = {}


    for key, title, color in [
        ("Total Income", "總收入", "#E8F1FA"),
        ("Total Expense", "總支出", "#FCEBE9"),
        ("Balance", "收支結餘", "#E9F3EC")
    ]:

        card = tk.Frame(stats, bg=color)

        card.pack(
            side="left",
            fill="x",
            expand=True,
            padx=4
        )

        tk.Label(
            card,
            text=title,
            bg=color
        ).pack(pady=(8, 0))

        cards[key] = tk.Label(
            card,
            bg=color,
            fg="#243247",
            font=("Arial", 16, "bold")
        )

        cards[key].pack(pady=(2, 8))

    details = tk.Label(
        page,
        bg=bg,
        fg="#394D66"
    )
    details.pack(pady=6)
    plot = tk.Frame(page, bg="white")

    plot.pack(
        fill="both",
        expand=True,
        padx=24,
        pady=(4, 18)
    )
    def period():
        year = None if year_box.get() == "全部" else int(year_box.get())
        month = None if month_box.get() == "全部" else int(month_box.get())
        return year, month

        
    def refresh(event=None):
        for child in plot.winfo_children():
            child.destroy()

        for card in cards.values():
            card.config(text="—")

        details.config(text="")

        export_button.config(state="disabled")

        try: 
            years = sorted(
            analysis.prepare_data()["Year"].dropna().astype(int).unique(),
            reverse=True
            )

            options = ["全部"] + [str(y) for y in years]
            year_box.config(values=options)

            if year_box.get() not in options:
                year_box.current(0)
            year, month = period()
            result = analysis.get_summary(year, month)

            for key, card in cards.items():

                card.config(
                    text=f"NT$ {result[key]:,.2f}"
                )

            details.config(
                text=(
                    f"交易筆數 {result['Transaction Count']}     "
                    f"平均支出 {result['Average Expense']:,.2f}     "
                    f"最高支出 {result['Highest Expense']:,.2f}     "
                    f"最低支出 {result['Lowest Expense']:,.2f}"
                )
            )  
            pie = (
                analysis.piechart
                if hasattr(analysis, "piechart")
                else analysis.pie_chart
            )
            charts = [
                pie,
                analysis.bar_chart,
                analysis.line_chart
            ]
            fig = charts[chart_box.current()](year, month)
            canvas = FigureCanvasTkAgg(fig, master=plot)
            canvas.get_tk_widget().pack(
            fill="both",
            expand=True
        )

            canvas.draw()
            export_button.config(state="normal")

        except (ValueError, OSError, KeyError, TypeError) as error:

            details.config(text="無法載入資料")

            messagebox.showerror(
                "讀取失敗",
                str(error)
            )

    def export_report():
        year, month = period()
        name = f"report_{year or 'all'}_{month or 'all'}.xlsx"
        filename = filedialog.asksaveasfilename(
            parent=root,
            title="匯出報表",
            initialfile=name,
            defaultextension=".xlsx",
            filetypes=[("Excel", "*.xlsx")]
        )
        if not filename:
            return

        try:
            analysis.export_excel(filename, year, month)

        except (OSError, ValueError, ImportError, KeyError, TypeError) as error:

            messagebox.showerror(
                "匯出失敗",
                str(error)
            )

            return

        messagebox.showinfo(
            "匯出成功",
            filename
        )
    export_button = ttk.Button(
        controls,
        text="匯出 Excel",
        command=export_report,
        state="disabled"
)

    export_button.pack(side="right")
    ttk.Button(
        controls,
        text="重新整理",
        command=refresh
    ).pack(side="right", padx=8)

    for box in (year_box, month_box, chart_box):
        box.bind("<<ComboboxSelected>>", refresh)
    page.bind("<Map>", refresh, add="+")
build_reports(pages["Analytics&Reports"])



root.mainloop() 
