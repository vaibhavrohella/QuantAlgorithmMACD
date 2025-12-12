from backtesting import Backtest, Strategy
from backtesting.test import GOOG
import numpy as np
import pandas as pd
from ta.trend import EMAIndicator, MACD

def detect_hammer(open_, high, low, close):
    """Return 1 when a hammer-like candle is found, else 0."""
    result = np.zeros(len(open_), dtype=int)
    for i in range(len(open_)):
        body = abs(close[i] - open_[i])
        lower_shadow = min(open_[i], close[i]) - low[i]
        upper_shadow = high[i] - max(open_[i], close[i])
        if body > 0 and lower_shadow >= 2 * body and upper_shadow <= body:
            result[i] = 1
    return result


def detect_shooting_star(open_, high, low, close):
    """Return 1 when a shooting-star-like candle is found, else 0."""
    result = np.zeros(len(open_), dtype=int)
    for i in range(len(open_)):
        body = abs(close[i] - open_[i])
        lower_shadow = min(open_[i], close[i]) - low[i]
        upper_shadow = high[i] - max(open_[i], close[i])
        if body > 0 and upper_shadow >= 2 * body and lower_shadow <= body:
            result[i] = 1
    return result


def detect_morning_star(open_, high, low, close):
    """Return 1 on the third candle of a simple Morning Star pattern."""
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
    """Return 1 on the third candle of a simple Evening Star pattern."""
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
        if self.EMA200 > self.data.Close and self.MACD < self.MACDSignal:
            if self.Hammer != 0 or self.MorningStar != 0:
                self.position.close()
                self.buy(sl=(self.stlo * self.data.Close) / 100, tp=(self.tkpr * self.data.Close) / 100)
        elif self.EMA200 < self.data.Close and self.MACD > self.MACDSignal:
            if self.EveningStar != 0 or self.ShootingStar != 0:
                self.position.close()
                self.sell(sl=(self.tkpr * self.data.Close) / 100, tp=(self.stlo * self.data.Close) / 100)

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
