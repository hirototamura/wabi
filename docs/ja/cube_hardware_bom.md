# Balancing Cube ハードウェアBOM

`cube.bom.remrc.hardware@hardware-bom-20261213-3` は、2026年11月28日までに確認できた部品・調達・実測データをまとめた登録案です。部品は45行あり、内訳は3Dプリント11、電装16、締結12、配線6です。`W-002` の相手側リードと基板端子台は、1式を構成する内訳として記録しています。

## 出典と採用した値

| 資料 | 反映内容 |
| --- | --- |
| `Self_Balancing_Cube_BOM_Research20261031.xlsx` | 11月8日更新が入った `hardware-work` 直下の版。45行の部品番号、参考数量、購入候補、調査価格、セル内の追記を照合。 |
| `Self_Balancing_Cube_BOM_Research20261025_measured_weight.xlsx` | `BOM!G8:G18` から造形品10行の単体実測値を採用。6 mm穴ホイールの実測値は空欄。 |
| `20261107_Wire_harness_selection.xlsx` | `W-001` のモーター側と基板側のコネクター候補を補足。 |
| `remrc-reference-input-review-control-timing.xlsx` | 11月28日の製造版Reference入力レビュー。購入品の実測値・掲載値、CAD r3の造形品数量、締結品の訂正、完成ホイールの測定値を反映。 |

JSON の `sources` に各資料の相対パスと SHA-256 を記録しています。各部品の `source`、`mass_sources`、`review` から該当するセルを確認できます。購入候補と価格は各資料の調査時点の記録です。

11月28日の入力レビューで承認された造形品6品種の実測質量のCAD数量への適用（R02）、モーターの選定と実測質量（R04）、バッテリーの選定と実測質量（R05）は、`input_approvals` に承認セルと適用範囲を記録しています。

## 主要部品と確認事項

| 部品 | 登録した内容 |
| --- | --- |
| `E-001` モーター | 購入済みの Nidec 24H404H160 ×3。単体実測は135.1 g。質量配分とローター慣性は確認待ち。 |
| `E-004` バッテリー | 購入済みの Kypom K6 3S、11.1 V・450 mAh ×1。実測43.9 g、商品掲載47 g。元表の500 mAhは当初の目標値。 |
| `E-011` コンデンサー | 使用数は1個。元表に「10個入り」と「1個売り」の両方があり、調査価格100円が適用される販売単位は未確定。 |
| `P-005`、`P-006` ホイール | 製造版Referenceは通常穴の `P-005` ×3。裸の単体実測は26.4 g。外周ウェイト込みの3輪は48.0、50.4、50.4 g。6 mm穴の `P-006` は代替候補。質量集計で完成ホイールの値を使う場合は、裸ホイールと外周ウェイトを別途加算しない。 |
| `H-002` モーター固定ねじ | レビュー指定のM4と、元表のM3用ホルダー穴φ3.3 mmに不整合があるため取付を保留。M4×5（なべ）の長さ・頭形状と数量9は元表に基づく参考値。取付前に現物の穴径と締結部を照合し、ホルダーの変更要否を確認する。 |
| `H-007`、`H-012` 外周ウェイト | 写真で照合した M4×8皿ねじとM4ナットを各16点／輪、3輪で各48点。各96点は元表の最大数量。単体質量は相当品・規格の参考値。 |
| `W-001`、`W-003`、`W-006` 配線 | モーターハーネスは1本1.4 g、3本を見込む。追加電源線・信号線 `W-003` は不使用で数量0。IMUハーネスの写真で使われている線径と型番は確認待ち。 |
| `W-004` ユニバーサル基板 | ユーザー提示の50×70 mm品はメーカー・価格ともに未確認。代替候補の秋月102628はPicotec International製（72×48 mm、220円）。実測10 gがどちらの基板に対応するかは確認待ち。 |
| `E-016` プルダウン抵抗 | 任意部品。意図した10 kΩと元表の候補 CF25J10RB（10 Ω）が一致しないため、選定を保留。 |

参考数量、CAD数量、実装を確認した数量にはそれぞれ独立したフィールドがあります。`null` は値が不明または対象外であることを示します。予備品、選択部品、締結品の未計測値を含むため、完成機の質量と調達費の合計は未確定です。BOMの承認状態は `draft` です。

## Wabi Record で読み出す

リポジトリのルートから既存の `Store` で版を指定して部品行を取得できます。SQLite 索引はローカルで再構築されます。

```sh
PYTHONPATH=src python - <<'PY'
from wabi_record import Store

store = Store('projects/balancing-cube/store')
bom = next(
    record for record in store.records('balancing-cube', ['bill_of_materials'])
    if (record['id'], record['revision']) == ('cube.bom.remrc.hardware', 'hardware-bom-20261213-3')
)
for part in bom['data']['parts']:
    print(part['part_id'], part['name_ja'], part['quantity_reference'], sep='\t')
PY
```

更新時は `cube.bom.remrc.hardware` の新しい `revision` を作り、改訂元の正確な版を `derive` リンクで指定します。`wabi_record --store projects/balancing-cube/store import <records.json>` を使うと、検証済みの JSON とマニフェストが同じストアに追加されます。10月21日の `cube.bom.remrc@bom-reference-20261021-1` は [CM-04 の数値評価](../en/cube_configuration_catalogue.md) が参照する履歴です。
