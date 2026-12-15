# 139. Word Break

Given a string s and a dictionary of strings wordDict, return true if s can be segmented into a space-separated sequence of one or more dictionary words.

Note that the same word in the dictionary may be reused multiple times in the segmentation.

Constraints:

- 1 <= s.length <= 300 
- 1 <= wordDict.length <= 1000 
- 1 <= wordDict[i].length <= 20 
- s and wordDict[i] consist of only lowercase English letters. 
- All the strings of wordDict are unique.

## Step1
- 途中まで単語辞書内の単語で構築できていれば、構築できている部分までの文字数を記録するやり方
  - sを先頭の文字から順に1文字ずつ見ていく
  - 途中まで構築できている部分の次の位置から今見ている文字までの文字列が単語辞書にあるかチェックする。単語辞書にあれば今の文字の位置を記録する
```Python3
class Solution:
    def wordBreak(self, s: str, wordDict: list[str]) -> bool:
        # substring_endsの要素をeleとすると
        # 単語辞書の単語を使ってsの[0, ele)までの文字列を構築できるとする
        substring_ends = [0]
        for char_position in range(len(s)):
            for end in substring_ends:
                substring = s[end: char_position + 1]
                if substring in wordDict:
                    substring_ends.append(char_position + 1)
                    # 複数個候補があっても候補数を数えるわけではないので、substring_endsの後続は見る必要なし
                    break
        return substring_ends[-1] == len(s)
```
- wordDictに対して少なくともsの長さ分（300回）は検索されるので、wordDictはハッシュテーブルにしておいたほうがパフォーマンス面のメリットがありそう
  - このメリットはハッシュテーブルの構築のデメリットを上回ると判断
- leetcode上では6msec→4msecに改善
```Python3
class Solution:
    def wordBreak(self, s: str, wordDict: list[str]) -> bool:
        wordDict = set(wordDict)
        # substring_endsの要素をeleとすると
        # 単語辞書の単語を使ってsの[0, ele)までの文字列を構築できるとする
        substring_ends = [0]
        for char_position in range(len(s)):
            for end in substring_ends:
                substring = s[end: char_position + 1]
                if substring in wordDict:
                    substring_ends.append(char_position + 1)
                    # 複数個候補があっても候補数を数えるわけではないので、substring_endsの後続は見る必要なし
                    break
        return substring_ends[-1] == len(s)
```

- 0~i番目まではwordDictに存在したら、i+1以降をwordDictの単語で構築できるか調べる
- 再帰でできる（深さ優先的な考え方）
```Python3
from functools import cache
class Solution:
    def wordBreak(self, s: str, wordDict: list[str]) -> bool:
        wordDict = set(wordDict)
        word_length_max = 0
        for word in wordDict:
            word_length_max = max(word_length_max, len(word))

        @cache
        def can_construct(substring: str):
            if len(substring) == 0:
                return True
            for i in range(min(len(substring), word_length_max)):
                if substring[:i + 1] in wordDict and can_construct(substring[i + 1:]):
                    return True
            return False
        return can_construct(s)
```
- 再帰の処理をループで書いてみる
```Python3
class Solution:
    def wordBreak(self, s: str, wordDict: list[str]) -> bool:
        wordDict = set(wordDict)
        word_length_max = 0
        for word in wordDict:
            word_length_max = max(word_length_max, len(word))
        # construct_substring[i]が1ならば、s[0:i+1]をwordDictの単語で構築できる
        construct_substring = [False] * len(s)
        # 部分文字列とその部分文字列が始まるs上の位置をスタックに積む
        substrings = [(s, 0)]
        while substrings:
            substring, start_index = substrings.pop()
            for i in range(min(len(substring), word_length_max)):
                if construct_substring[start_index + i]:
                    continue
                if substring[:i + 1] in wordDict:
                    construct_substring[start_index + i] = True
                    substrings.append((substring[i + 1:], start_index + i + 1))
        return construct_substring[-1]
```

## Step2
### AIレビュー

> - **切り出す範囲を `s[start:end]` と書くと読みやすくなります。** 元の `end` は、切り出す範囲の始まりなので `start` と呼びます。外側のループは1から始め、終わりを `end` と呼びます。例えば、`"leetcode"` の `"code"` は `s[4:8]` です。
>  ```python
>  substring_ends = [0]
>  for end in range(1, len(s) + 1):
>      for start in substring_ends:
>          if s[start:end] in wordDict:
>              substring_ends.append(end)
>              break
>  return substring_ends[-1] == len(s)
>  ```
- なるほど
- ループの中の視点ではsubstring_endsの要素は始まりの位置なので、substring_endsの要素をstartと命名するのは自然化

> - **何度も単語を検索するので、`set` を使う判断は妥当です。** リストでは、検索のたびに単語を順に調べます。文字列の長さが300なら、検索回数は最大45,150回です。
> 
> ただし、6 msと4 msの測定だけでは、安定して速くなったとは判断できません。比較するなら、同じ入力で繰り返し測ります。
- 最大検索も見積もってから比較すべきだった。
  - 最大は毎回最後のループでヒットするケース（s = "aaaa"、wordDict = ["a"]）
    - 1文字目まで: "a" →1回目で一致
    - 2文字目まで: "aa", "a" → 2回目で一致
    - 3文字目まで: "aaa", "aa", "a" → 3回目で一致
  - 1 + 2 + 3 + .. 300 = 45,150回
- AIにベンチマークを作ってもらい、測ってみる

> [benchmark.py](benchmark.py) で測定しました。リストは300要素で、検索の半分は一致、半分は不一致です。`set` 版は、変換1回と検索の時間を合わせて測りました。各方式を3回実行した平均時間を5セット測り、その中央値を示します。
>
> | 検索回数 | リスト検索 | set変換＋検索 |
> |---:|---:|---:|
> | 300 | 0.819 ms | 0.017 ms |
> | 1,000 | 3.106 ms | 0.049 ms |
> | 3,000 | 9.744 ms | 0.135 ms |
> | 10,000 | 31.154 ms | 0.441 ms |
> | 45,000 | 146.067 ms | 1.879 ms |

> - **辞書の最長単語より長い文字列は、調べる必要がありません。** 最長単語が4文字なら、5文字以上を切り出しても一致しません。再帰版で使った最大単語長を、最初の2つの実装にも使えます。
- 確かに。

> - **スタックにも、開始位置だけを入れれば十分です。** `(substring, start_index)` の `substring` は、必ず `s[start_index:]` です。例えば、`s = "leetcode"` なら、`("code", 4)` の代わりに `4` だけを持てます。
- 確かに。

> - **再帰版とスタック版では、記録する内容が違います。** 再帰版は「ここから末尾まで分割できるか」を保存します。スタック版は「先頭からここまで分割できたか」を保存します。例えば `"leetcode"` の位置4では、前者は `"code"`、後者は `"leet"` についての記録です。
- 確かに。

### 他の人のコード
- https://discord.com/channels/1084280443945353267/1200089668901937312/1222092873508323368
  - > この問題、まず正規表現で書くことができるので O(n) で解けるはずとまず初めに考えました。
  - https://swtch.com/~rsc/regexp/regexp1.html
    - 正規表現をThompson構成法により、NFAに変換し、それを等価のDFAに変換
    - 対象の文字列を一文字ずつ読んでDFAの状態遷移を辿っていく
- https://discord.com/channels/1084280443945353267/1200089668901937312/1221644164576444527
  - > priority queue を用意して、そこに数字 N が入っている場合は「先頭から N 文字目までの部分文字列は、wordDict の結合で表現できる」ということを意味する
  - Priority Queueで実装（この場合DPは不要）
- https://discord.com/channels/1084280443945353267/1201211204547383386/1235165575592939521
  - ローリングハッシュ的な解法
- https://ja.wikipedia.org/wiki/%E3%83%88%E3%83%A9%E3%82%A4_(%E3%83%87%E3%83%BC%E3%82%BF%E6%A7%8B%E9%80%A0)
  - トライ木（プレフィック木）
  - > トライ木は一種の決定性有限オートマトンと見ることもできるが、エッジ（枝）に対応する記号（文字）はその順序が暗黙のうちに決定される
- https://github.com/fuga-98/arai60/pull/39
  - 先頭からマッチした部分を削っていき、すべてなくなったら（空文字になったら）Trueを返す
- https://github.com/hayashi-ay/leetcode/pull/61
- https://github.com/kazuki-official/leetcode/pull/39
- https://github.com/naoto-iwase/leetcode/pull/44
- https://github.com/mamo3gr/arai60/pull/37
- 


### 自分で実装

再帰・スタック


Priority Queue



## Step3
