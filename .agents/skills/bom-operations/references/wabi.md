# Wabi のBOM登録と照会

対象 checkout の `AGENTS.md` とプロジェクトの README を確認する。現行のレコードや `src/onepiece/cli.py` から Store の経路を確認する。Balancing Cube の実例は `docs/ja/cube_hardware_bom.md` と `docs/en/cube_configuration_catalogue.md` にある。checkout の配置や資料の版は作業時に確認する。

## 登録用データ

- `bill_of_materials` を既存の One-Piece レコード形式で作り、`project_id`、`product_node`、`id`、`revision` を付ける。Balancing Cube では `data.parts` に部品行、`data.sources` に資料とハッシュを格納する。`source`、`mass_sources`、`review` など既存のフィールドで採用値の根拠をたどれるようにする。
- 同じ用途のBOMを改訂するときは、安定した `id` に新しい `revision` を付け、`derive` の参照先を元の `id` と `revision` で指定する。目的の異なる構成は別の `id` にする。Balancing Cube では実機向け `cube.bom.remrc.hardware` と数値評価用 `cube.bom.remrc` があり、後者は CM-04 の履歴参照に使われる。
- 新規の登録案は `draft` とする。既存の入力レビューから構成全体の承認を推定しない。
- レコードを既存 CLI の `import` または `Store.import_records` で取り込む。Store が生成した `store/commits/` 内の `records.json` と `manifest.json` を版管理する。SQLite 索引は Store が再構築する。原本や証拠ファイルの保存はリポジトリの方針に従う。

## コマンド例

リポジトリのルートで、`bom_json` と `bom_revision` に取り込みファイルのパスと確認対象の版を設定する。以下は Balancing Cube の実機向けBOMを登録する場合の例。

```sh
PYTHONPATH=src python -m onepiece --store projects/balancing-cube/store import "$bom_json"
```

```sh
PYTHONPATH=src python - "$bom_revision" <<'PY'
import sys
from onepiece import Store

store = Store("projects/balancing-cube/store")
bom = next(
    record for record in store.records("balancing-cube", ["bill_of_materials"])
    if (record["id"], record["revision"]) == ("cube.bom.remrc.hardware", sys.argv[1])
)
for part in bom["data"]["parts"]:
    print(part["part_id"], part["name_ja"], part["quantity_reference"], sep="\t")
PY
```

Store を開くとロックや索引が作られることがある。checkout に書き込めない場合は、対象の JSON を直接確認するか、書き込み可能な場所に Store のコピーを作る。

## 取り込み後の確認

取り込んだ版の読み戻し、再取り込み時の重複防止、改訂元や関連構成の参照解決を確認する。リポジトリが指定するテストも実行する。`onepiece check` が過去の証拠オブジェクトの欠損で止まった場合、変更前にも同じエラーが出るか照合し、必要な参照を含めた一時 Store でBOMの整合性を確認する。全体監査の状態とBOM単体の検証結果を報告する。
