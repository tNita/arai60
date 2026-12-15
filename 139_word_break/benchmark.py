"""実行: python3 139_word_break/benchmark.py

300要素のリスト検索と、setへの変換＋検索を比較する。
検索文字列は事前に作り、両方式で同じものを使う。
半分はリスト内の文字列、半分は存在しない文字列を検索する。
"""

from statistics import median
from timeit import repeat


def search_list(words, queries):
    return sum(query in words for query in queries)


def search_set(words, queries):
    words = set(words)  # 変換は検索を始める前に1回。測定時間に含める。
    return sum(query in words for query in queries)


def main():
    words = [f"word{i:03}" for i in range(300)]
    search_counts = [300, 1_000, 3_000, 10_000, 45_000]

    print("要素数: 300 / 検索の半分は一致、半分は不一致")
    print("3回実行した平均時間を5セット測り、その中央値を表示（ms）")
    print(f"{'検索回数':>8} {'list検索':>12} {'set変換＋検索':>14}")

    for count in search_counts:
        queries = [
            f"word{(i // 2) % 300:03}" if i % 2 == 0 else "missing"
            for i in range(count)
        ]
        assert search_list(words, queries) == count // 2
        assert search_set(words, queries) == count // 2

        list_times = repeat(lambda: search_list(words, queries), repeat=5, number=3)
        set_times = repeat(lambda: search_set(words, queries), repeat=5, number=3)
        list_ms = median(list_times) / 3 * 1_000
        set_ms = median(set_times) / 3 * 1_000
        print(f"{count:>12,} {list_ms:>14.3f} {set_ms:>18.3f}")


if __name__ == "__main__":
    main()
