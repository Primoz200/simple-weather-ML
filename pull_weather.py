import requests
import json
import pandas as pd

def get_daily_avgs(data):
    length = len(data)
    days = length//24 if length % 24 == 0 else length//24 + 1
    avgs = []

    for i in range(days):
        avg = sum(data[i*24:(i+1)*24])/24
        avgs.append(round(avg, 2))

    return avgs

def main():
    #letalisce jozeta pucnika ljubljana
    LON = 14.4784
    LAT = 46.2114
    cols = ['povp. dnevna T [°C]', 'oblačnost [%]', 'povp. rel. vla. [%]', 'povp. tlak [hPa]', 'količina padavin [mm]', 'dež']

    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={LAT}&longitude={LON}"
        f"&daily=temperature_2m_mean,rain_sum,weather_code"
        f"&hourly=surface_pressure,cloud_cover,relative_humidity_2m"
        f"&past_days=5"
        f"&forecast_days=1"
        f"&timezone=auto"
    )

    response = requests.get(url)
    data = response.json()

    df = pd.DataFrame(columns=cols)

    df['Date'] = data["daily"]["time"]
    rain_codes = {61, 63, 65, 80, 81, 82, 95, 96, 99}            #WMO standard
    df['dež'] = [1 if x in rain_codes else 0 for x in data["daily"]["weather_code"]]
    df['povp. dnevna T [°C]'] = data["daily"]["temperature_2m_mean"]
    df['količina padavin [mm]'] = data["daily"]["rain_sum"]

    hourly = data["hourly"]
    df['oblačnost [%]'] = get_daily_avgs(hourly["cloud_cover"])
    df['povp. rel. vla. [%]'] = get_daily_avgs(hourly["relative_humidity_2m"])
    df['povp. tlak [hPa]'] = get_daily_avgs(hourly["surface_pressure"])

    return df



if __name__ == "__main__":
    main()