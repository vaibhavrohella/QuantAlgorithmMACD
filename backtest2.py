from backtesting import Backtest, Strategy
from backtesting.test import GOOG
import numpy as np
import pandas as pd
from ta.trend import EMAIndicator, MACD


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


class MACDPATTERN(Strategy):
    stlo = 95  
    tkpr = 105  

    def init(self):
        close_series = pd.Series(self.data.Close)
        self.EMA200 = self.I(lambda c: EMAIndicator(c, window=200).ema_indicator(), close_series)
        self.Hammer = self.I(detect_hammer, self.data.Open, self.data.High, self.data.Low, self.data.Close)
        self.MorningStar = self.I(detect_morning_star, self.data.Open, self.data.High, self.data.Low, self.data.Close)
        self.EveningStar = self.I(detect_evening_star, self.data.Open, self.data.High, self.data.Low, self.data.Close)
        self.ShootingStar = self.I(detect_shooting_star, self.data.Open, self.data.High, self.data.Low, self.data.Close)
        self.MACD = self.I(lambda c: MACD(c, window_slow=26, window_fast=12, window_sign=9).macd(), close_series)
        self.MACDSignal = self.I(lambda c: MACD(c, window_slow=26, window_fast=12, window_sign=9).macd_signal(), close_series)

    def next(self):
        if len(self.data.Close) < 4:  
            return -1
        #the iloc function isn't working
        if (self.EMA200[-1] > self.data.Close[-1] and 
            self.MACD[-1] < self.MACDSignal[-1] and 
            self.data.Close[-2] < self.data.Close[-1] < self.data.Close[0]):
            if (self.Hammer[-2] != 0 or self.MorningStar[-2] != 0 or self.EveningStar[-2] != 0 or self.ShootingStar[-2] != 0):
                self.position.close()
                self.buy(sl=(self.stlo * self.data.Close[-1]) / 100, tp=(self.tkpr * self.data.Close[-1]) / 100)
        elif (self.EMA200[-1] < self.data.Close[-1] and 
              self.MACD[-1] > self.MACDSignal[-1] and 
              self.data.Close[-2] > self.data.Close[-1] > self.data.Close[0]):
            if (self.EveningStar[-2] != 0 or self.ShootingStar[-2] != 0 or self.Hammer[-2] != 0 or self.MorningStar[-2] != 0):
                self.position.close()
                self.sell(sl=(self.tkpr * self.data.Close[-1]) / 100, tp=(self.stlo * self.data.Close[-1]) / 100)

def main():
    bt = Backtest(GOOG, MACDPATTERN, cash=10000)
    stats = bt.run()
    print(stats)
    bt.plot()
    st=bt.optimize(
        stlo=range(90, 99, 1),
        tkpr=range(101, 110, 1),
        maximize='Win Rate [%]'
    )
    print(st)

if __name__ == "__main__":
    main()

#working but not sure how properly