import numpy as np
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression


# 讀取資料
data = np.loadtxt(
    "Bank_Customer.csv",
    skiprows=1,
    dtype=str,
    delimiter=","
)


# ==========================================
# 資料前處理
# ==========================================

# 1. 去除沒有意義的 customer_id
data = np.delete(data, 0, axis=1)


# 刪除 customer_id 後欄位：
# 0 credit_score
# 1 country
# 2 gender
# 3 age
# 4 tenure
# 5 balance
# 6 products_number
# 7 credit_card
# 8 active_member
# 9 estimated_salary
# 10 churn


# 2. country 轉成數值
data[data[:, 1] == "France", 1] = "0"
data[data[:, 1] == "Germany", 1] = "1"
data[data[:, 1] == "Spain", 1] = "2"


# 3. gender 轉成數值
data[data[:, 2] == "Female", 2] = "0"
data[data[:, 2] == "Male", 2] = "1"


# 全部轉成數值
data = data.astype(float)


# ==========================================
# 分離特徵與答案
# ==========================================

# 最後一欄 churn 為答案
x = data[:, :-1]
y = data[:, -1]


# ==========================================
# 標準化
# ==========================================

scaler = StandardScaler()
x = scaler.fit_transform(x)


# ==========================================
# 儲存處理後 CSV
# ==========================================

pre_data = np.column_stack((x, y))

np.savetxt(
    "Bank_Customer_Preprocessed.csv",
    pre_data,
    delimiter=","
)


# ==========================================
# 切割 Training / Testing data
# ==========================================

x_train, x_test, y_train, y_test = train_test_split(
    x,
    y,
    test_size=0.2,
    random_state=42
)


print("Training data：", x_train.shape)
print("Testing data：", x_test.shape)


# ==========================================
# Logistic Regression
# ==========================================

clf = LogisticRegression()

clf.fit(x_train, y_train)

pred = clf.predict(x_test)


# ==========================================
# 顯示準確率
# ==========================================

print(
    str(
        accuracy_score(pred, y_test) * 100
    )
    + "%"
)