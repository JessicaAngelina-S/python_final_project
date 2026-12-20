#判斷交易類型
def validate_transaction_type(transaction_type):
    types = ["income", "expense"]
    if transaction_type in types:
        return True,transaction_type
    else:
        return False,"交易類型僅限income和expense"

#输入金额验证(注意不负责询问消费者)
def validate_amount(amount):
    try:
        amount=float(amount)
        if amount<=0:
            return False,"金額必須大於零"
        else:
            return True,amount

    except ValueError:
        return False,"請輸入有效的數字"

from datetime import datetime
#输入日期验证
def validate_date(date):
    try:
        date=datetime.strptime(date, "%Y-%m-%d")
        return True,date
    except ValueError:
        return False,"請輸入有效日期，格式為 YYYY-MM-DD"

#輸入類別驗證
categories = ["餐飲", "交通", "購物", "住房", "娛樂", "其他"]
def validate_category(category):
    if category in categories:
        return True,category
    else:
        return False,"僅能輸入'餐飲'、'交通'、'購物'、'住房'、'娛樂'、'其他'六類類型，請輸入正確的類別"

#交易編號驗證
def validate_transaction_id(ID):
    if not ID:
        return False,"不能輸入空ID"
    if ID[0]=="T":
        pass
    else:
        return False,"僅能以T開頭"
    if len(ID)==4:
        pass
    else:
        return False,"交易碼共爲四位"
    if ID[1:].isdigit():
        pass
    else:
        return False,"後三碼只能是數字"
    return True,ID

# 預算金額驗證
def validate_budget(budget):
    result = validate_amount(budget)
    return result

#必填欄位驗證
def validate_required(value):
    if isinstance(value, str):#判斷 value 是否為字串
        value = value.strip()

    if value is None or not value:
        return False,"必填欄位不能為空"
    else:
        return True,value

