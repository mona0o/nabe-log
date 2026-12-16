# なべログ（本番用リポジトリ）

楽天アフィリエイト鍋サイトの本番構成。完全無料運用が前提。

## 構成
- `index.html` / `assets/` : 静的サイト本体（ビルド不要）
- `data/ranking.json` : 売れ筋ランキングデータ。`scripts/update_ranking.py` が楽天APIから生成する。現在はダミーデータ（`dummy: true`）
- `scripts/update_ranking.py` : 楽天市場商品ランキングAPI → ranking.json 生成
- `.github/workflows/update-ranking.yml` : 毎朝6時（JST）にランキングを自動更新してコミット

## Cloudflare Pages への公開手順（ステップ2の後半）
1. GitHub（mona0o）にこのリポジトリを `nabe-log` として作成し、push する
2. Cloudflare ダッシュボード → Workers & Pages → Create → Pages → Connect to Git で `nabe-log` を選ぶ
3. ビルド設定：Framework preset = None / Build command = 空 / Build output directory = `/`
4. Deploy すると `nabe-log.pages.dev` のようなURLが発行される（プロジェクト名で決まる）

## 秘密情報の扱い
- 楽天のアプリID・アクセスキー・アフィリエイトIDはコードに書かず、GitHub Secrets に登録する
- パスワード類はチャットに貼らない

## ステップ3以降
- 楽天ウェブサービスでアプリID／アクセスキーを発行し、GitHub Secrets に登録
- ジャンル検索APIで鍋関連の正式ジャンルIDを確定し、`scripts/update_ranking.py` の GENRES を差し替える
- もしもアフィリエイトの楽天プログラムでリンク形式を確認し、必要なら affiliateUrl の生成方式を切り替える
