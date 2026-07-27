import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import joblib
from sklearn.metrics import accuracy_score

data = pd.read_csv("heart.csv")
X=data.drop("target",axis=1)
y=data["target"]

X_train,X_test,y_train,y_test=train_test_split(X,y, test_size=0.2,random_state=42)
model=RandomForestClassifier(random_state=42)
model.fit(X_train,y_train)
predictions=model.predict(X_test)
accuracy=accuracy_score(y_test,predictions)
print("Accuracy:",accuracy)
joblib.dump(model,"model/heart_model.pkl")
print("model saved successfully")