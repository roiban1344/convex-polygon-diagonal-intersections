# 計算と図版の再現手順

リポジトリのルートから実行する。証明の検証には Python 3.10 以降と標準ライブラリのみを用いる。

## 定理の検証

```sh
python3 verify/run_all.py
```

座標と規則表のハッシュを確認し、57 個の実現例の凸性・交点数、758 行の証明データ、組合せ論的下界、9 角形の全探索、正多角形の頂点部分集合の分類、有限体での因数分解、円に内接する交点数 96 の 9 角形を厳密に検証する。各行の C 番号は [主張一覧](../CLAIMS.md) に対応する。終了コードが 0 であれば全項目に合格している。`--quick` は一部の探索を省くため、全結果の確認には上のコマンドを用いる。

正多角形からの頂点選択だけを再計算するには次を実行する。

```sh
python3 verify/regular_subsets.py
```

円分多項式による厳密演算を用いる。論文で指定した範囲の分類は数秒で得られる。

## 論文の表と図版の生成

```sh
python3 scripts/paper_data.py
python3 -m pip install numpy scipy matplotlib
python3 scripts/figures.py
scripts/build-papers.sh ja en
```

`paper_data.py` は公開データから座標表・規則表・探索の分岐数・ハッシュ値を生成する。図版の作成には NumPy、SciPy、Matplotlib を使用する。検証に使用したバージョンはそれぞれ 2.5.4、1.18.1、3.11.2 である。組版は Docker が必要で、`build-papers.sh` はダイジェストを指定した TeX Live イメージを使用する。PDF は `paper/ja/main.pdf` と `paper/en/main.pdf` に出力される。環境やライブラリの違いにより図版・PDF のバイト列は変わり得る。

## 再現できる計算の範囲

`data/witnesses.json` と `data/rules.jsonl` は証明の入力である。公開プログラムはその正しさを検証し、定理に必要な有限計算を独立に再実行する。実現例や規則を発見した数値探索、線形計画法、数式処理の全過程を再現するプログラムは収録していない。図版に用いる射影変換や描画のための数値計算は、厳密な交点数の証明には用いない。
