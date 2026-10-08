# Student Performance Dataset → Logistic Regression Workflow

## Cleaning Process

### Step 1: Import Libraries

```python
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from sklearn.linear_model import LogisticRegression
```

---

### Step 2: Load Dataset

```python
df = pd.read_csv('student_performance_dataset.csv')
```

---

### Step 3: Explore Dataset

```python
df.head()
df.info()
df.describe()
df.shape
```

---

### Step 4: Check Missing Values

```python
df.isnull().sum()
```

---

### Step 5: Check Duplicate Rows

```python
df.duplicated().sum()
```

---

### Step 6: Remove Duplicates

```python
df.drop_duplicates(inplace=True)
```

---

### Step 7: Handle Missing Values (Numerical)

```python
numerical_columns=[...]
num_imputer=SimpleImputer(strategy="median")
df[numerical_columns]=num_imputer.fit_transform(df[numerical_columns])
```

---

### Step 8: Handle Missing Values (Categorical)

```python
categorical_columns=[...]
cat_imputer=SimpleImputer(strategy="most_frequent")
df[categorical_columns]=cat_imputer.fit_transform(df[categorical_columns])
```

---

### Step 9: Encode Binary Columns

```python
binary_columns=["Internet_Access","Extracurricular_Activities","Tutoring"]

for c in binary_columns:
    df[c]=df[c].map({"Yes":1,"No":0})
```

---

### Step 10: One-Hot Encode Nominal Columns

```python
df = pd.get_dummies(df, columns=['Gender','School_Type'], drop_first=True)
```

---

### Step 11: Ordinal Encode Columns

```python
education={"High School":0,"Diploma":1,"Bachelor":2,"Master":3,"Doctorate":4}
income={"Low":0,"Middle":1,"High":2}

df["Parental_Education"]=df["Parental_Education"].map(education)
df["Family_Income_Level"]=df["Family_Income_Level"].map(income)
```

---

### Step 12: Encode Target Variable

```python
label=LabelEncoder()

df["Performance_Category"]=label.fit_transform(df["Performance_Category"])

dict(zip(label.classes_,label.transform(label.classes_)))
```

---

### Step 13: Remove Student_ID

```python
df.drop('Student_ID',axis=1,inplace=True)
```

---

### Step 14: Define X and y

```python
X=df.drop('Performance_Category',axis=1)
y=df['Performance_Category']
```

---

### Step 15: Scale Numerical Features

```python
columns_to_scale=[...]

scaler=StandardScaler()

X[columns_to_scale]=scaler.fit_transform(X[columns_to_scale])
```

---

### Step 16: Train-Test Split

```python
X_train,X_test,y_train,y_test=train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)
```

---

### Step 17: Train Logistic Regression

```python
model=LogisticRegression(max_iter=1000)

model.fit(X_train,y_train)
```

---

### Step 18: Prediction

```python
y_pred=model.predict(X_test)
```

---

### Step 19: Evaluate Model

```python
print(accuracy_score(y_test,y_pred))
print(confusion_matrix(y_test,y_pred))
print(classification_report(y_test,y_pred))
```

---

## Workflow Summary

```text
Student Performance Dataset
          ↓
    Explore Dataset
          ↓
   Check Missing Values
          ↓
    Remove Duplicates
          ↓
 Handle Missing Values
          ↓
     Encode Features
          ↓
    Encode Target
          ↓
    Remove Student_ID
          ↓
      Define X & y
          ↓
    Scale Features
          ↓
    Train-Test Split
          ↓
 Logistic Regression
          ↓
      Prediction
          ↓
     Model Evaluation
```