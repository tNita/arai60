# 121. Best Time to Buy and Sell Stock

You are given an array prices where prices[i] is the price of a given stock on the ith day.

You want to maximize your profit by choosing a single day to buy one stock and choosing a different day in the future to sell that stock.

Return the maximum profit you can achieve from this transaction. If you cannot achieve any profit, return 0.

Constraints:

- 1 <= prices.length <= 10^5
- 0 <= prices[i] <= 10^4


## Step1
- シンプルにやるなら最大-最小
  - O(N)であり、ネイティブコードが動くので比較的早い
  - 実務だったらこれでいい気がする
Wrong Answer
```Python3
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        profit = max(prices, default=0) - min(prices, default=0)
        return max(profit, 0)
```
- 題意を読み違えた
- 買う日は売る日より前
- i日目に売るときの最大値を記録していく
- 最低値を更新したら買い直す
```Python3
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        if not prices:
            return 0
        buy_price = prices[0]
        profits = [0] * len(prices)
        for i in range(1, len(prices)):
            if buy_price > prices[i]:
               buy_price = prices[i]
            else:
                profits[i] = prices[i] - buy_price
        return max(profits)
```

- 1次元リスト（profits）は利用しなくても良い

```Python3
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        if not prices:
            return 0
        buy_price = prices[0]
        max_profit = 0
        for i in range(1, len(prices)):
            if buy_price > prices[i]:
               buy_price = prices[i]
            else:
                max_profit = max(max_profit, prices[i] - buy_price)
        return max_profit
```

## Step2

- https://discord.com/channels/1084280443945353267/1206101582861697046/1219181674038820945
  - > prices が空の場合は、何を返すことが想定されているでしょうか。
  - 今回はpricesがない→株を買うことができない→利益なし→0を返すと考えた
  - ユースケース：世界中の上場会社それぞれの株に対して、直近10日間の最大利益を計算→その中には上場廃止した株とかも含まれている可能性があるが、そのせいですべての株の計算が止まってしまうのは困る→ログを出して0やN/Aに相当する値を返すのが良さそう
    - 今回は戻り値の形がintなので0を返す
    - 利益がないときと株を買えないときの区別がつかないのが難点。。。

- https://discord.com/channels/1084280443945353267/1233603535862628432/1290661484057329685
  - 関数型っぽい感覚
```Haskell
prices = [2,4,6,1,3,5]
minPrices = scanl min (prices!!0) prices
profit = zipWith (-) prices minPrices
maxProfit = foldl max 0 profit
```
- https://github.com/irohafternoon/LeetCode/pull/40#discussion_r2084763958
  - > prices[i] を取ってくる、引き算、max, min で回りますね。
    x86 では、LEA で取ってきて、SUB で引き算。max, min については CMOVcc という命令があって、CMP で比較した後のフラグで代入の有無を決められます。分岐予測もできそうです。
    - LEA：実効アドレスを計算し、その結果をレジスタに格納する命令
      - LEAはアドレス自体をレジスタに登録、MOVはメモリの該当アドレスのデータをレジスタに登録
    - `a = max(a, b)`は アセンブリでは`CMP   eax, ebx`と`CMOVL eax, ebx`で表現できる
      - → 分岐予測がそもそも不要になる
      - もしCMOVLがなければ下のようにジャンプが必要
```asm
  CMP eax, ebx
  JGE end
  MOV eax, ebx
end:
```
- https://github.com/hayashi-ay/leetcode/pull/52
  - 逆順でループを回し、最大価格 - 現在価格で利益を算出
- https://github.com/naoto-iwase/leetcode/pull/42
  - ジェネレータ使って、遅延評価（scanl min、zipWith(-)、fold max）
    - 価格のデータ量が膨大な場合は有利
      - 今回は入力がリストなので、ジェネレータにしたところであまり効果はない（リストのメモリ使用量が支配的）
      - ただ、入力がジェネレータであり、入力のデータ量が大量の場合は、遅延評価すると大量のデータのリストを一気に処理するよりは省メモリになる
- https://github.com/kazuki-official/leetcode/pull/37
  - 再帰で実装（再帰で呼び出す関数名は最大利益をかえすというより、day日以降の最大のキャッシュフローを返す感じ）

### 練習のため、自分で実装してみる
#### 遅延評価実装
- naoto-iwaseさんの実装をベースに自分でも実装してみる
- ジェネレータを使って嬉しいときは入力もジェネレータであるときだと思うので、引数ジェネレータの関数を作った
遅延評価（バグあり）
```Python3
from collections.abc import Generator
from itertools import accumulate

class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        # 一応、引数ジェネレータにしてみる
        def max_profit(prices_day_by_day: Generator[int, None, None]) -> int:
            min_prices = accumulate(prices_day_by_day, func=min)
            profits = (price - min_price for price, min_price in zip(prices_day_by_day, min_prices))
            return max(profits)
        
        return max_profit((price for p in prices))
```
- accumulateとzipともに同じジェネレータprices_day_by_dayを使ってしまっているのが問題
- 1回のmaxの評価でprices_day_by_dayは２つ分進んでしまう
- この問題を解消するにはジェネレータを複製すれば良い。
  - deepcopyの利用はNG
  - https://stackoverflow.com/questions/21315207/deep-copying-a-generator-in-python
  - https://docs.python.org/ja/3/library/itertools.html#itertools.tee
  - teeを使える
  - teeでは、複数の`_tee`で一つのiteratorとiteratorを進めた結果（link）を共有する
```Python3
class _tee:
    def __init__(self, iterable):
        it = iter(iterable)
        if isinstance(it, _tee):
            self.iterator = it.iterator
            self.link = it.link
        else:
            self.iterator = it
            self.link = [None, None]

    def __iter__(self):
        return self

    def __next__(self):
        link = self.link
        if link[1] is None:
            link[0] = next(self.iterator)
            link[1] = [None, None]
        value, self.link = link
        return value
```
- 結局リストの要素に対応するデータがlinkに乗るので、省メモリにはならないかなと思った。が、違いそう。。。（by AI指摘）
- linkに乗るのは、最も進んでないiteratorから最も進んだiteratorの間のデータのみ
  - `[1, [2, None]]`のとき、すべてのiteratorを一つ前に進めたら、外側の配列はどこからも参照されなくなるので解放される
- 今回は2つのジェネレータ（iterator）が同時に進むので、リストで全データ一気に処理するよりは省メモリになる
```Python3
from collections.abc import Generator
from itertools import accumulate

class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        
        def max_profit(prices_day_by_day: Generator[int, None, None]) -> int:
            prices_day_by_day, prices_day_by_day_copied = tee(prices_day_by_day)
            min_prices = accumulate(prices_day_by_day_copied, func=min)
            return max(
                (price - min_price for price, min_price in zip(prices_day_by_day, min_prices))
            )     
        return max_profit((p for p in prices))
```
## Step3

```Python3
class Solution:
    def maxProfit(self, prices: list[int]) -> int:
        if not prices:
            return 0
        min_price = prices[0]
        max_profit = 0
        for i in range(1, len(prices)):
            if prices[i] < min_price:
                min_price = prices[i]
            else:
                max_profit = max(max_profit, prices[i] - min_price)
        return max_profit
```