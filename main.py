# i will make a reversal indicator 
# this will give you the probablity of reversal using candlestick patterns and current state of indicators
# here both 1 and -1 are present so it is working
# yup working for the code
import yfinance as yf
import numpy as np
import pandas as pd
import datetime
from datetime import timedelta
from ta.trend import EMAIndicator, MACD

#first we will make a function to fetchdata
startdate=datetime.datetime(2022,7,1)
enddate=datetime.datetime(2024,1,1)

def detect_hammer(open_, high, low, close):
    result = np.zeros(len(open_), dtype=int)
    for i in range(len(open_)):
        body = abs(close[i] - open_[i])
        lower_shadow = min(open_[i], close[i]) - low[i]
        upper_shadow = high[i] - max(open_[i], close[i])
        if body > 0 and lower_shadow >= 2 * body and upper_shadow <= body:
            result[i] = 1
    return result


def detect_shooting_star(open_, high, low, close):
    result = np.zeros(len(open_), dtype=int)
    for i in range(len(open_)):
        body = abs(close[i] - open_[i])
        lower_shadow = min(open_[i], close[i]) - low[i]
        upper_shadow = high[i] - max(open_[i], close[i])
        if body > 0 and upper_shadow >= 2 * body and lower_shadow <= body:
            result[i] = 1
    return result


def detect_morning_star(open_, high, low, close):
    result = np.zeros(len(open_), dtype=int)
    for i in range(2, len(open_)):
        first_bearish = close[i - 2] < open_[i - 2]
        second_small = abs(close[i - 1] - open_[i - 1]) < abs(close[i - 2] - open_[i - 2])
        third_bullish = close[i] > open_[i]
        closes_above_mid = close[i] > (open_[i - 2] + close[i - 2]) / 2
        if first_bearish and second_small and third_bullish and closes_above_mid:
            result[i] = 1
    return result


def detect_evening_star(open_, high, low, close):
    result = np.zeros(len(open_), dtype=int)
    for i in range(2, len(open_)):
        first_bullish = close[i - 2] > open_[i - 2]
        second_small = abs(close[i - 1] - open_[i - 1]) < abs(close[i - 2] - open_[i - 2])
        third_bearish = close[i] < open_[i]
        closes_below_mid = close[i] < (open_[i - 2] + close[i - 2]) / 2
        if first_bullish and second_small and third_bearish and closes_below_mid:
            result[i] = 1
    return result


class Strategy:
    def __init__(self,ticker,startdate,enddate,capital):
        self.startdate=startdate
        self.enddate=enddate
        self.capital=capital
        self.ticker=ticker
        self.data=None

    def Fetchdata(self):
        # yfinance only allows ~730 days for 1h data and only up to "now"
        end_effective = min(self.enddate, datetime.datetime.utcnow())
        adjusted_start = max(self.startdate, end_effective - timedelta(days=729))
        self.data = yf.download(
            self.ticker,
            start=adjusted_start,
            end=end_effective,
            interval='1d',
            period="730d",
            auto_adjust=False,
            progress=False,
        )
        if self.data is None or self.data.empty:
            return None
        self.data.drop('Adj Close', axis=1, inplace=True, errors='ignore')
        return self.data
    
    #here there will be a function to check the possible reversal candles using the talib and also it will check with the rsi divergence 
    #and also the macd operator and the ema20 and ema50 comparision
    def Functions(self):
        if self.data is None or self.data.empty:
            return None

        close_series = pd.Series(self.data['Close'])
        self.data['EMA200']=EMAIndicator(close_series, window=200).ema_indicator()
        self.data['Hammer']=detect_hammer(self.data['Open'],self.data['High'],self.data['Low'],self.data['Close'])
        self.data['MorningStar']=detect_morning_star(self.data['Open'],self.data['High'],self.data['Low'],self.data['Close'])
        self.data['EveningStar']=detect_evening_star(self.data['Open'],self.data['High'],self.data['Low'],self.data['Close'])
        self.data['ShootingStar']=detect_shooting_star(self.data['Open'],self.data['High'],self.data['Low'],self.data['Close'])
        macd_indicator = MACD(close_series, window_slow=26, window_fast=12, window_sign=9)
        self.data['MACD']=macd_indicator.macd()
        self.data['MACDSignal']=macd_indicator.macd_signal()
        self.data['MACDHistory']=macd_indicator.macd_diff()
        return self.data
    
    def Signal(self):
        if self.data is None or self.data.empty:
            return None

        self.data['Signal']=0
        for i in range(len(self.data)):
            if(self.data['Close'].iloc[i]>self.data['EMA200'].iloc[i] and self.data['MACD'].iloc[i]<self.data['MACDSignal'].iloc[i]):
                if(self.data['Hammer'].iloc[i-3]!=0 or self.data['MorningStar'].iloc[i-3]!=0) and (self.data['Close'].iloc[i-3]<self.data['Close'].iloc[i-2] or self.data['Close'].iloc[i-2]<self.data['Close'].iloc[i-1] or self.data['Close'].iloc[i-1]<self.data['Close'].iloc[i]):
                    self.data['Signal'].iloc[i]=1
                else:
                    self.data['Signal'].iloc[i]=0
            elif(self.data['Close'].iloc[i]<self.data['EMA200'].iloc[i] and self.data['MACD'].iloc[i]>self.data['MACDSignal'].iloc[i]):
                if(self.data['EveningStar'].iloc[i]!=0 or self.data['ShootingStar'].iloc[i]!=0) and (self.data['Close'].iloc[i-3]>self.data['Close'].iloc[i-2] or self.data['Close'].iloc[i-2]>self.data['Close'].iloc[i-1]  or self.data['Close'].iloc[i-1]>self.data['Close'].iloc[i]):
                    self.data['Signal'].iloc[i]=-1
                else:
                    self.data['Signal'].iloc[i]=0
            else:
                self.data['Signal'].iloc[i]=0
        self.data.to_csv("file.csv")
        return self.data
    
    def ProfitLoss(self):
        if self.data is None or self.data.empty:
            return None

        capital=10000
        profit=0
        quantity=0
        for i in range(len(self.data)):
            if(self.data['Signal'].iloc[i]==1 or self.data['Signal'].iloc[i]==-1):
                quantity=capital/self.data['Close'].iloc[i]
                profit=(self.data['Close'].iloc[i+15]-self.data['Close'].iloc[i])*self.data['Signal'].iloc[i]*quantity
                capital=capital+profit
        print(self.data)
        print(capital)

        #the strategy will be to sell this after 15 candles
stocks=['NVDA','GOOGL','MSFT','META','JPM','RELIANCE.NS']
for stock in stocks:
    strategy=Strategy(stock,startdate,enddate,'10000')
    data = strategy.Fetchdata()
    if data is None or data.empty:
        print(f"Skipping {stock}: no data returned for the requested range.")
        continue
    if strategy.Functions() is None:
        print(f"Skipping {stock}: failed during indicator computation.")
        continue
    strategy.Signal()
    strategy.ProfitLoss()
            