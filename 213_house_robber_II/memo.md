# 213. House Robber II

You are a professional robber planning to rob houses along a street. Each house has a certain amount of money stashed. All houses at this place are arranged in a circle. That means the first house is the neighbor of the last one. Meanwhile, adjacent houses have a security system connected, and it will automatically contact the police if two adjacent houses were broken into on the same night.

Given an integer array nums representing the amount of money of each house, return the maximum amount of money you can rob tonight without alerting the police.

Constraints

- 1 <= nums.length <= 100
- 0 <= nums[i] <= 1000

## Step1

- 前問と似ている
- 家が環状に並んでいるのが前問と違う点
- 愚直なやり方は先頭使うパターンと使わないパターンに場合分けし、それぞれ別のループに分けて処理

```Python3
class Solution:
    def rob(self, nums: list[int]) -> int:
        nums_length = len(nums)
        if nums_length < 2:
            return max(nums)
        # 先頭使わないパターン
        total_without_starting_point = [0] * len(nums)
        total_without_starting_point[1] = nums[1]
        for i in range(2, nums_length):
            total_without_starting_point[i] = max(total_without_starting_point[i-1], total_without_starting_point[i-2] + nums[i])
        
        # 先頭使うパターン
        total_with_starting_point = [0] * len(nums)
        total_with_starting_point[0] = nums[0]
        total_with_starting_point[1] = nums[0]
        for i in range(2, nums_length):
            if i == nums_length - 1:
                total_with_starting_point[i] = total_with_starting_point[i-1]
            else:
                total_with_starting_point[i] = max(total_with_starting_point[i-1], total_with_starting_point[i-2] + nums[i])
        return max(total_without_starting_point[-1], total_with_starting_point[-1])
```

- 一つのループでできないか？→考えたが思いつかないため、一旦終了、step2へ行く

## Step2
### AIレビュー
> - 「一つのループでできないか？」については、二つのDPの状態を同じループ内で更新することはできます。ただ、現状も時間計算量は O(n) です。まずは、二つのループで同じことをしている部分を関数にできないでしょうか。たとえば `rob_linear(start, end)` を「半開区間 `[start, end)` にある家から、隣り合わずに選ぶ最大金額を返す関数」とすれば、1軒の場合を処理したあとに `max(rob_linear(0, nums_length - 1), rob_linear(1, nums_length))` と書けます。対象範囲で末尾を除けば、ループ内の `if i == nums_length - 1` も不要になります。

- 確かに関数にまとめればわかりやすい
- 一つのループにまとめるために解法を大きく変えることと考える前に、今ある解法ベースで処理をコンパクトにすることを考えるべきだった

### コメント集・他の人のコード
- https://github.com/fuga-98/arai60/pull/36
  - `@cache`を自前実装（LRUではなく、サイズ無限大のシンプルなキャッシュ）
- https://github.com/hayashi-ay/leetcode/pull/50
  - 前問と同じように、空間計算量O(1)でとける（先頭を含むとき、含まないときそれぞれで一つ前で盗むとき/盗まないときの最大値を持っておく
- https://github.com/naoto-iwase/leetcode/pull/41
  - https://discord.com/channels/1084280443945353267/1196472827457589338/1427479212331372545
  - len(nums) == 0の場合もケアしてmax関数のdefaultを使う
- https://github.com/mamo3gr/arai60/pull/34
  - > one-passのDPで解けないのは「`nums[0]` を取ったかどうか」を覚えておけないから。
    - なるほど。
  - ` @staticmethod`
    - https://docs.python.org/ja/3/builtins/functions.html#staticmethod
    - > 静的メソッドは暗黙の第一引数を受け取りません。
    - > Python の静的メソッドは、Java や C++ の静的メソッドに似ています


## Step3

```Python3
class Solution:
    def rob(self, nums: list[int]) -> int:
        def rob_partial(begin, end):
            prev_max_with_last = 0
            prev_max_without_last = 0
            for i in range(begin, end):
                current_max_with_last = prev_max_without_last + nums[i]
                current_max_without_last = max(prev_max_with_last, prev_max_without_last)
                prev_max_with_last = current_max_with_last
                prev_max_without_last = current_max_without_last
            return max(prev_max_with_last, prev_max_without_last)

        if len(nums) < 2:
            return max(nums, default=0)
        return max(
            rob_partial(0, len(nums) - 1),
            rob_partial(1, len(nums))
        )
```