# 凸 10 角形の対角線の交点は何個になりうるか

[English](README.md)

**論文** · [日本語 PDF](paper/ja/main.pdf) · [English PDF](paper/en/main.pdf)

<p align="center"><img src="figures/decagons.png" width="640" alt="交点が 153 個の 2 つの凸 10 角形と、154 個、155 個の凸 10 角形"></p>

凸 10 角形の対角線の交点の個数として現れる値は、**153 から 206 までのすべての整数と、208、210 の 56 通り**である。このディレクトリには、その証明の論文、検算プログラム、データを置く。9 角形までの結果は[リポジトリの最初のページ](../README.ja.md)にある。

## 主張

| 記号 | 主張 | 種類 | 根拠 |
|---|---|---|---|
| D1 | 152 個以下は現れない。 | 計算機援用の定理 | 論文 §3、`verify/rules.py`、`verify/search.rs` |
| D2 | 153〜206、208、210 はすべて現れる。 | 計算機援用の定理 | 論文 §4.1、`verify/witnesses.py` |
| D3 | 多重点どうしの両立条件だけから分かる下界は 126 である。 | 計算機援用の定理 | 論文 §2.3、`verify/pairwise_bound.py` |
| D4 | 交点が 154 個の 10 角形があり、公比 ρ（ρ³ = ρ + 1）の等比数列から作られる。 | 計算機援用の定理 | 論文 §4.2、§4.3、`verify/geometric154.py` |
| D5 | 交点が 94 個の凸 9 角形は、射影変換と番号の付け替えを除いてただ 1 つである。 | 計算機援用の定理 | 論文 §5.1、`verify/nonagon94.py` |
| D6 | 頂点を 1 つ除くと交点が 94 個の 9 角形になる凸 10 角形の交点は、155 個以上である。 | 計算機援用の定理 | 論文 §5.2、`verify/nonagon94.py` |
| D7 | 5 本の対角線が集まる点をもち、交点が 154 個以下の凸 10 角形は、射影変換と番号の付け替えを除いてただ 1 つで、交点は 153 個である。 | 計算機援用の定理 | 論文 §5.4、`verify/five.py`、`verify/rules.py`、`verify/search.rs` |
| D8 | 交点が 154 個の 10 角形と、D7 の 153 個の 10 角形は、射影変換で移すと、9 個の頂点を共有する。 | 計算機援用の定理 | 論文 §5.5、`verify/common_nonagon.py` |

## 数分で終わる検算

Python 3.10 以降の標準ライブラリだけで動く。リポジトリのルートで実行する。

```sh
python3 decagon/verify/run_all.py
```

D2〜D6 と D8、および多項式の方程式で証明される規則を確かめる。D1 と D7 には、次の 2 つの長い計算も要る。

## 長い計算

1. **不等式で証明される規則の証明データを作り、確かめる。** 作るときに NumPy、SciPy、python-flint を使う。確かめるときは標準ライブラリだけを使う。証明データは約 400 MB になるので、リポジトリには置かない。

   ```sh
   python3 decagon/scripts/certify.py certificates.jsonl 4
   python3 decagon/verify/rules.py certificates.jsonl 4
   ```

2. **候補を尽くす探索。** Rust のコンパイラが要る。4 コアで、欠損 58 以上（D1）は 1 時間弱、5 重点を含む欠損 56 以上（D7）は数分かかる。

   ```sh
   python3 decagon/scripts/prepare_rules.py rules.txt
   rustc -O -C target-cpu=native -o search decagon/verify/search.rs
   ./search rules.txt 10 58 run log58.txt 4
   WITH=1023 ./search rules.txt 10 56 run log56.txt 4 > five.txt
   ```

   1 つ目の探索（D1）は、最後の行が `END found 0` になる。規則に反しない候補が 1 つもないという意味である。2 つ目の探索（D7）は、候補を 1 つだけ出力して `END found 1` で終わる。そのあとで `python3 decagon/verify/five.py five.txt` を実行すると、その候補が、実在する 153 個の 10 角形と一致することを確かめられる。

## ファイル

| 場所 | 内容 |
|---|---|
| `paper/ja/main.tex`, `paper/ja/sec1.tex`, `paper/ja/sec2.tex`, `paper/ja/sec3.tex`, `paper/ja/sec4.tex`, `paper/ja/sec5.tex`, `paper/ja/appendix.tex` | 論文（日本語）の原稿 |
| `paper/en/main.tex`, `paper/en/sec1.tex`, `paper/en/sec2.tex`, `paper/en/sec3.tex`, `paper/en/sec4.tex`, `paper/en/sec5.tex`, `paper/en/appendix.tex` | 論文（英語）の原稿 |
| `verify/run_all.py`, `verify/witnesses.py`, `verify/pairwise_bound.py`, `verify/geometric154.py`, `verify/nonagon94.py`, `verify/five.py`, `verify/common_nonagon.py`, `verify/rules.py`, `verify/search.rs` | 検算プログラム |
| `data/witnesses.json` | 交点が 153〜180 個の凸 10 角形の座標 |
| `data/rules-lp-first.jsonl.xz`, `data/rules-nonagon.jsonl.xz`, `data/rules-lp-search.jsonl.xz`, `data/rules-equations.jsonl` | D1 の証明に使う規則 |
| `data/rules-five.jsonl.xz`, `data/rules-five-equations.jsonl` | D7 の証明に加える規則 |
| `data/five-solution.json` | D7 で最後に残る候補の実現が 1 つしかないことの証明データ |
| `data/SHA256SUMS` | データのハッシュ値 |
| `data/rules-nonagon94.jsonl` | D5 の証明に使う規則と証明データ |
| `figures/decagons.pdf`, `figures/gaps.pdf`, `figures/extension.pdf`, `figures/progression.pdf`, `figures/common.pdf` | 論文の図。同じ名前の PNG（`figures/gaps.png`, `figures/extension.png`, `figures/progression.png`, `figures/common.png`）もある |
| `scripts/figures.py`, `scripts/build-paper.sh`, `scripts/certify.py`, `scripts/prepare_rules.py` | 図、組版、証明データの作成、探索の入力の作成 |

## クレジットとライセンス

研究の方針は roiban1344 が決め、計算、証明、原稿は Claude（Anthropic）とともに作った。プログラムは [MIT License](../LICENSE)、文章・図・データは [CC BY 4.0](../LICENSE-CC-BY-4.0) による。
