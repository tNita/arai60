# 198. House Robber

You are a professional robber planning to rob houses along a street. Each house has a certain amount of money stashed, the only constraint stopping you from robbing each of them is that adjacent houses have security systems connected and it will automatically contact the police if two adjacent houses were broken into on the same night.

Given an integer array nums representing the amount of money of each house, return the maximum amount of money you can rob tonight without alerting the police.

- 1 <= nums.length <= 100 
- 0 <= nums[i] <= 400

## Step1
- 設問が「エンジニアリング」してないが。。。（世の中を良くするためのものではないが）、それはさておき、解法を考える
- DPでいける
- リストtotalを用意しi軒目に盗みに入るときのこれまでに盗んだ最大を記録する
  - max(total[i - 3], total[i - 2]) + nums[i] という形
  - なお、total[i - 5] <= total[i - 3]、total[i - 4] <= total[i - 2] なのでi - 4より左は考慮しなくて良い
- 再帰でもとける


```Python3
class Solution:
    def rob(self, nums: list[int]) -> int:
        nums_length = len(nums)
        if nums_length == 0:
            return 0
        total = [0] * nums_length
        for i in range(nums_length):
            if i < 2:
                total[i] = nums[i]
            elif i == 2:
                total[i] = total[i -2] + nums[i]
            else:
                total[i] = max(total[i - 2], total[i - 3]) + nums[i]
        return max(total[-1], total[-2]) if nums_length > 1 else total[-1]
```

少し整理する。

```Python3
class Solution:
    def rob(self, nums: list[int]) -> int:
        nums_length = len(nums)
        if nums_length == 0:
            return 0
        total = [0] * nums_length

        def get_max_total(index):
            if index == 0:
                return total[index]
            return max(total[index], total[index - 1])

        for i in range(nums_length):
            if i < 2:
                total[i] = nums[i]
            else:
                total[i] = get_max_total(i - 2) + nums[i]
        return get_max_total(nums_length - 1)
```

再帰でやる

```Python3
from functools import cache
class Solution:
    def rob(self, nums: list[int]) -> int:
        
        @cache
        def get_max(index):
            if index == 0:
                return nums[index]
            elif index == 1:
                return max(nums[0], nums[1])
            else:
                return max(get_max(index - 2) + nums[index], get_max(index - 1))
        return get_max(len(nums) - 1)
```

## Step2
### コメント集・他の人のコード
- https://github.com/Yoshiki-Iwasa/Arai60/pull/50#discussion_r1717915563
  - > 各家の前に、泥棒の手下が一人ずつ立って、前から伝言をもらって、最後のところで求めたい数字を知りたいとします。 
  - > 「伝言」の内容は「ここまで最大いくら取れる、俺の眼の前の家に盗みに入らないとすると最大いくら取れる」の二つだけじゃないですか。
  - 確かにこっちのほうが自然に感じる
  - total[i]はiまでで最大いくら取れるかを表して、 max(total[i-1], total[i - 2] + nums[i])
  - total[i-1]にはnums[i-1]の分が含まれていない場合がある。その場合はnums[i]をたさなくていいのか？→たさなくていい。この場合はtotal[i-2] + nums[i]でカバーされている
- https://github.com/fuga-98/arai60/pull/35
  - 再帰。クラスのメソッドの戻り値をキャッシュする
  - > メンバー関数としての cache だとインスタンスごとに過去の計算結果をすべて覚えていることになるかと思います。
    同じインスタンスを再利用すると、だんだんメモリー使用量が増えていくのは好ましくないのではないでしょうか。
- https://github.com/hayashi-ay/leetcode/pull/48
  - 一つ前と２つ前の最大値だけを記録するやり方
- https://github.com/naoto-iwase/leetcode/pull/40
  - 一つ前、2つ前野最大値だけを記録する場合、最初の要素から or 1つめの要素からループを開始できる
- https://github.com/mamo3gr/arai60/pull/33
  - 一次元配列でも番兵をおけば、番兵を除いた最初の要素からループを開始できる


## Step3
- numsの長さが0の時の分岐は消した。
- コードが短いので、nums長さが0のときはforループが回らずそのまま0が返ることが簡単にわかると思う。
- 他の人にとってはどうだろうか？（分かりづらい、パズルを解いている感じになる？）

```Python3
class Solution:
    def rob(self, nums: list[int]) -> int:
        prev_with_last = 0
        prev_without_last = 0
        for num in nums:
            current_with_last = prev_without_last + num
            current_without_last = max(prev_with_last, prev_without_last)
            prev_with_last = current_with_last
            prev_without_last = current_without_last
        return max(prev_with_last, prev_without_last)
```