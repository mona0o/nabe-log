#!/usr/bin/env python3
"""楽天市場商品ランキングAPIから鍋ジャンルの売れ筋を取得し、
data/ranking.json を生成する（GitHub Actionsで毎朝実行する想定）。

必要な環境変数（GitHub Secrets / ローカル環境に設定。コードに直書きしない）:
  RAKUTEN_APP_ID       楽天ウェブサービスのアプリID
  RAKUTEN_ACCESS_KEY   楽天ウェブサービスのアクセスキー
  RAKUTEN_AFFILIATE_ID 楽天アフィリエイトID（もしも経由に切り替える場合は別途差し替え）

ジャンルIDは楽天ジャンル検索APIで確定してから GENRES に入れる（現在は仮置き）。
"""
import json
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

JST = timezone(timedelta(hours=9))
ENDPOINT = "https://openapi.rakuten.co.jp/ichibaranking/api/IchibaItem/Ranking/20220601"

# TODO: ジャンル検索APIで鍋セット等の正式ジャンルIDを確定して差し替える
GENRES = {
    "総合": None,        # ジャンル未指定＝全体
    "もつ鍋": None,      # TODO
    "一人用": None,      # TODO
}
TOP_N = 10


def fetch_ranking(app_id: str, access_key: str, affiliate_id: str, genre_id):
    params = {
        "applicationId": app_id,
        "accessKey": access_key,
        "affiliateId": affiliate_id,
        "format": "json",
    }
    if genre_id:
        params["genreId"] = genre_id
    url = ENDPOINT + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.load(resp)


def main() -> int:
    app_id = os.environ.get("RAKUTEN_APP_ID")
    access_key = os.environ.get("RAKUTEN_ACCESS_KEY")
    affiliate_id = os.environ.get("RAKUTEN_AFFILIATE_ID")
    if not (app_id and access_key and affiliate_id):
        print("環境変数 RAKUTEN_APP_ID / RAKUTEN_ACCESS_KEY / RAKUTEN_AFFILIATE_ID が未設定です。"
              "ステップ3（楽天API登録）が完了してから実行してください。", file=sys.stderr)
        return 1

    categories = {}
    for name, genre_id in GENRES.items():
        # ジャンルID未確定（None）のカテゴリは取得しない。
        # genreIdなしで呼ぶと総合ランキングが返るため、そのまま
        # 「もつ鍋」「一人用」として保存すると誤表示になる。
        # 「総合」だけは意図的にジャンル未指定で取得する。
        if name != "総合" and not genre_id:
            print(f"ジャンルID未確定のため「{name}」をスキップします", file=sys.stderr)
            continue
        raw = fetch_ranking(app_id, access_key, affiliate_id, genre_id)
        items = []
        for entry in raw.get("Items", [])[:TOP_N]:
            item = entry["Item"]
            items.append({
                "name": item["itemName"],
                "price": item["itemPrice"],
                "reviewCount": item.get("reviewCount", 0),
                "reviewAverage": item.get("reviewAverage", 0),
                "affiliateUrl": item["affiliateUrl"],
            })
        categories[name] = items

    now = datetime.now(JST)
    out = {
        "dummy": False,
        "collectedDate": (now - timedelta(days=1)).strftime("%Y-%m-%d"),
        "fetchedAt": now.strftime("%Y-%m-%d %H:%M JST"),
        "categories": categories,
    }
    with open(os.path.join(os.path.dirname(__file__), "..", "data", "ranking.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2, sort_keys=True)
    print("data/ranking.json を更新しました")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
