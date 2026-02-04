# %%
import numpy as np
import pandas as pd
import joblib
import pull_weather
# %%

df = pull_weather.main()      

if df.shape[0] == 0:            #if the pull_weather isnt working we check if there is a local file with required data
    try:
        df = pd.read_csv("predict.csv")
    except:
        print("Add the predict.csv with at leas the last week of weather data in the same directory as this file")    
        exit()

df = df.tail(5)
df = df.drop(columns=['station id', ' station name', 'padavine'], errors='ignore')

# %%
#change date into circular data 
df['Date'] = pd.to_datetime(df['Date'], format='mixed')
df['Month'] = df['Date'].dt.month
df['DayOfYear'] = df['Date'].dt.dayofyear

df['month_sin'] = np.sin(2*np.pi * df['Month'] / 12)
df['month_cos'] = np.cos(2*np.pi * df['Month'] / 12)

df['day_sin'] = np.cos(2*np.pi * df['DayOfYear'] / 365)
df['day_cos'] = np.cos(2*np.pi * df['DayOfYear'] / 365)

df = df.drop(columns=['Date', 'Month', 'DayOfYear'])
df['oblačnost [%]'] = df['oblačnost [%]'].fillna(df['oblačnost [%]'].mean())

# %%
#moving cumulative rainfall over a week
df['Weekly rain'] = df['količina padavin [mm]'].rolling(5, min_periods=1).sum()

#preasure difference between last two days
df['tlak diff'] = df['povp. tlak [hPa]'].diff().fillna(0)
df['pressure_trend'] = (df['tlak diff'] < 0).astype(int)
#df['temp diff'] = df['povp. dnevna T [°C]'].diff().fillna(15)
#df['humidity diff'] = df['povp. rel. vla. [%]'].diff().fillna(50)
df['dew'] = (df['povp. dnevna T [°C]'] - ((100-df['povp. rel. vla. [%]'])/5))

df['dež'] = ((df['dež']=="da") | (df['dež']==1)).astype(int)

df = df.iloc[[-1]]  #only last row

#%%
xgb_model = joblib.load('xgb_model.joblib')
rc_model = joblib.load('rc_model.joblib')

treshold = 0.35
df_np = df.to_numpy()
rc_pred = rc_model.predict_proba(df)[:, 1]
xgb_pred = xgb_model.predict_proba(df_np)[:, 1]

probability = (((rc_pred+xgb_pred)/2)*100).round(2)
print(f"Its going to rain with a {probability[0]}% probability")
if(probability >= treshold): 
    print("Grab an umbrella!")