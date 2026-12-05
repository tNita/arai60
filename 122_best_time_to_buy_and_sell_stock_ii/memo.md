# 122. Best Time to Buy and Sell Stock II

You are given an integer array prices where prices[i] is the price of a given stock on the ith day.

On each day, you may decide to buy and/or sell the stock. You can only hold at most one share of the stock at any time. However, you can sell and buy the stock multiple times on the same day, ensuring you never hold more than one share of the stock.

Find and return the maximum profit you can achieve.

Constraints

- 1 <= prices.length <= 3 * 10^4
- 0 <= prices[i] <= 10^4

## Step1
- 複数回買うことができる
- 当日に買って当日に売ること、それを複数回繰り返すことは考慮しなくて良い。なぜなら利益の足しにならないから
- 上がっているところすべて取れれば嬉しい
  - やり方1: 前日との差分を用意し、プラスの箇所を全部足す
  - やり方2: 下がってから買う、買って下がる前に売る
- ただ、このやり方だと、売るたびに手数料が取られる設定になったら対応できないなあ。。。
- また、章的にはDPでもできたほうがいいのだろうが、思いつかず。。。

### やり方1

```Python3
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        profit = 0
        for i in range(len(prices) - 1):
            profit += max(0, prices[i+1] - prices[i])
        return profit
```
- ジェネレータでやってみる（今回は入力がリストなので、ジェネレータ利用にしてメモリを節約する必要もないが、前の問題の復習も兼ねて）
```Python3
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        diffs = (prices[i] - prices[i-1] for i in range(1, len(prices)))
        return sum(max(diff, 0) for diff in diffs)
```

### やり方2
```Python3
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        buy_price = None
        def does_hold():
            return buy_price is not None
        max_profit = 0
        for i in range(len(prices) - 1):
            if prices[i + 1] - prices[i] > 0:
                if not does_hold():
                    buy_price = prices[i]
            elif prices[i + 1] - prices[i] < 0:
                if does_hold():
                    max_profit += prices[i] - buy_price
                    buy_price = None
        if does_hold():
            max_profit += prices[len(prices) - 1] - buy_price
        return max_profit
```

## Step2

### AIレビュー

> 読みやすさについては、`prices[i + 1] - prices[i] > 0` は `prices[i + 1] > prices[i]` で十分でしょう。`does_hold()` は何を持つのかが名前から分からないので、関数にするなら `is_holding_stock()` などが候補です。この長さなら `buy_price is not None` を直接書くのも自然だと思います。また、`max_profit` はループ中には「ここまでに確定した利益」を入れているので、`profit` や `total_profit` でもよいでしょう。いずれも正誤の問題ではなく、読む人が変数の意味を復元する手間の話です。
- 確かに

> DPでは「株なし・株あり」それぞれの最大の現金収支を持ちます。
>
> ```python
> class Solution:
>     def maxProfit(self, prices: list[int]) -> int:
>         cash = 0           # 株なしの最大収支
>         hold = -prices[0]  # 株ありの最大収支（購入代金を引く）
>         for i in range(1, len(prices)):
>             price = prices[i]
>             cash, hold = (
>                 max(cash, hold + price),  # 何もしない / 売る
>                 max(hold, cash - price),  # 何もしない / 買う
>             )  # 右辺はどちらも更新前の値
>         return cash
> ```
>
> 売却手数料があるなら、売る側を `hold + price - fee` に変えます。
> ポイントは、**`cash` と `hold` は、別々の売買パターンのベストな収支**ということです。
> - `cash`：その日の終わりに、株を持っていない場合の最大収支
> - `hold`：その日の終わりに、株を1株持っている場合の最大収支。買った代金は引いておく
> たとえば、100円で買った直後の `hold` は `-100` です。そこから150円で売ると、収支は `-100 + 150 = 50` になります。
> 今日の価格を `price` とすると、更新処理は次のように分けて読めます。
- なるほどなあ
  - 0日目の残高を0としたときに、i日目の残高を記録する（プラスなら利益）
- https://github.com/fuga-98/arai60/pull/38
  - 谷で売って山で買うを繰り返す
  - while-else
- https://github.com/hayashi-ay/leetcode/pull/56
  - DPでやる方法。空間計算量はO(N)→O(1)に減らせる
- https://github.com/kazuki-official/leetcode/pull/38
  - 再帰でやる方法
- https://github.com/mamo3gr/arai60/pull/36
  - itertools.pairwiseを使う
  - https://docs.python.org/3/library/itertools.html#itertools.pairwise


### 自分で実装してみる
山・谷

```Python3
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        profit = 0
        for i in range(len(prices)):
            today_price = prices[i]
            yesterday_price = prices[i - 1] if i - 1 > -1 else inf
            tomorrow_price = prices[i + 1] if i + 1 < len(prices) else -inf
            if yesterday_price < today_price and today_price >= tomorrow_price:
                profit += today_price
            elif yesterday_price >= today_price and today_price < tomorrow_price:
                profit -= today_price
        return profit
```

再帰
```Python3
from functools import cache
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        @cache
        def max_profit_from(ith_day, holding):
            if ith_day == len(prices) - 1:
                if holding:
                    return prices[ith_day]
                return 0
            if holding:
                return max(
                    prices[ith_day] + max_profit_from(ith_day + 1, False),
                    max_profit_from(ith_day + 1, True)
                )
            return max(
                -prices[ith_day] + max_profit_from(ith_day + 1, True),
                max_profit_from(ith_day + 1,False)
            )

        return max_profit_from(0, False)
```
## Step3

```Python3
from functools import cache
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        max_profit_holding = -prices[0]
        max_profit_not_holding = 0
        for i in range(1, len(prices)):
            next_max_holding = max(
                max_profit_holding,
                max_profit_not_holding - prices[i]
            )
            next_max_not_holding = max(
                max_profit_not_holding,
                max_profit_holding + prices[i]
            )
            max_profit_holding = next_max_holding
            max_profit_not_holding = next_max_not_holding
        return max_profit_not_holding
```
