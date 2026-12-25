# 建模指南（給每位建模者）

先讀 `docs/DESIGN.md`（尺寸、物理數字、風格）與 `docs/BRIEFS.md`（你負責的艙段）。工具庫是 `blender/shiplib.py`，**先通讀 Builder 的函式簽名與註解再動手**。

## 你要交付的檔案（每個艙段四個）
1. `blender/modules/Mxx.py` — 艙段模型（1u=100 m）
2. `blender/details/Dxx.py` — 特寫模型（1u=1 m，有真人比例的人）
3. `web/src/data/Mxx.json`、4. `web/src/data/Dxx.json` — 文案
最後都要成功跑過 `--export`（輸出在 `build/`）。

## 執行
```
blender -b --factory-startup --python blender/build.py -- M04 --preview            # 全部視角
... -- M04 --preview cut,ex1 --res 1600x950                                                             # 指定視角
... -- M04 --export
```
（在專案根目錄執行；輸出很長，用 `| grep -E "BUILD|PREVIEW|EXPORT|Error|error|  File|!"` 過濾。）
預覽圖在 `blender/preview/`，**用 Read 工具親眼看圖**再決定怎麼改。

## 腳本範例
```python
import numpy as np, math
import shiplib as S
from shiplib import *           # Builder, T, R, Sc, polar, xf, frame, CUT, KEEP ...

S.spine(-45, 45); S.collar(-45); S.collar(45)
b = Builder(); b.panels(33.4, -44, 44, KEEP, nx=12, na=20, mats=('hull_white','hull_white','hull_grey'))
S.add(b, 'armor_keep', 'armor', ex=(0, 14, -10), t=(0, .35), ext=True)
b = Builder(); b.panels(33.4, -44, 44, CUT, nx=12, na=10)
S.add(b, 'armor_cut', 'armor', ex=(0, -34, 28), t=(0, .35), cut=True, ext=True)
S.inst(proto, polar(angles, 29.0, xs, inward=True) @ xf(...), 'towers', 'city', spin=1)   # 筒內建築
S.light((0,0,0), '#ffe9c8', power=1, reach=30)      # 最多 4 盞，照亮內部
S.view('cut', target=(0,0,0), dist=170, az=-65, el=22, cut=True)
```
- `at(...)` 是變換堆疊：`with b.at(T(5,0,0), R('z',90)): b.box(...)`。lathe / cyl / tube / torus / dish 都繞局部 X 軸。
- `polar(a, r, x, inward)` 給圓筒表面的座標系；`inward=True` 時局部 +Z 朝軸心。與 `xf()`、`Sc()`、`R('z',..)` 用 `@` 組合。
- 大量重複（>30 個）的東西一律用 `S.inst`（GPU instancing），不要塞進 Builder。
- 同一零件相同移動方式的幾何合併成一個 Builder → 一個物件，減少 draw call。
- 自訂貼圖：可用系統 python + numpy + PIL 產生 `web/public/tex/<Mxx_名字>_c.jpg`（選配 `_n` `_r` `_e`），再於腳本中 `S.MATS['Mxx_名字']=dict(color='#ffffff',rough=1,metal=0,tex='Mxx_名字',tile=[寬,高],off=[.5,0])`。`b.cyl_uv = 29.0` 讓該 Builder 用圓筒展開 UV（u=x、v=弧長），`tile=[艙長, 2π*29]` 就能把一張地圖剛好鋪滿整個筒內壁。貼圖 ≤ 4096×4096、jpg ≤ 4 MB。
- 不要改 `shiplib.py`、`tools/`、`materials.json`、別人的檔案。發現工具庫 bug → 在自己的腳本繞過，並在最後回報。

## 拆解與剖面（這是網站的核心玩法，務必做好）
- 拆解滑桿 0→1：外殼先剝、內層後出。每個物件給合理的 `ex` 向量與 `t` 區間，讓 explode=1 時**每一層、每個設備都分得開、看得清、還認得出原本位置**。徑向結構往外剝，沿軸排列的設備沿 X 拉開。
- 剖面模式：`cut=True` 的物件消失後，要能清楚看進內部；切面必須有厚度與材質（用 `shell`/`tube` 的 `a=KEEP`），不能是紙片。
- 內部要真的有東西：樓板、設備、走道、管線、車輛、樹、人員設施……放大看要還有細節。
- 自轉物件標 `spin=1`（M04）或 `spin=-1`（M05）。
- `ext=True` = 全船遠看時載入的外觀，只放外殼與大輪廓。

## 預算（單一艙段）
- ext：≤ 180k 獨立三角形、≤ 60 draw call。int：≤ 700k 獨立三角形、含實例 ≤ 3M、≤ 200 draw call。
- 特寫：≤ 500k 三角形、≤ 150 draw call。單一 GLB 原始檔 ≤ 25 MB。
- `--export` 會印出數字；超過就合併材質或改用實例。圓角分段依大小調：直徑 60u 的筒 seg 128 左右，小管 6–8。

## 視角（S.view）
艙段至少：`hero`（完整外觀）、`cut`（剖面）、`ex`（explode=1, cut=False）、`in1` `in2`（剖面近看內部兩處）。特寫至少：`hero`、`ex`、`close`。
網頁會直接拿 `hero`/`cut`/`ex` 的 target/dist/az/el/fov 當預設鏡頭，所以構圖要好看、主體完整入鏡。

## 文案 JSON（繁體中文、台灣用語、給一般人看）
```json
{ "id":"M04", "name":"居住艙筒「晨灣」", "tagline":"62 萬人住在這個會自轉的圓筒裡",
  "summary":"兩三句：這一段在處理什麼、為什麼放在這個位置。",
  "stats":[["長度","9 km"],["外徑","6.8 km"]],
  "parts":[ {"id":"armor","name":"靜態裝甲殼","role":"擋住輻射與微隕石，自己不旋轉",
             "desc":"兩三句：怎麼運作、處理什麼、壞了會怎樣或為何這樣設計。","specs":[["厚度","40 m"]]} ] }
```
Dxx.json 另加 `"host":"M04"`、`"at":[x,y,z]`（這個特寫在艙段裡的位置，艙段座標，要對得上真實設備）、`"scale":"約 40 公尺寬"`。
- `parts` 的 id 要跟腳本用到的 part 完全一致且全部都有（`spine`、`collar` 也寫一條）；依剝開順序排列；艙段 9–16 個、特寫 8–14 個。
- `role` 一句話講「負責什麼」（≤ 24 字）；`desc` 60–110 字，具體、講因果，不要空話、不要誇飾、不用「不是…而是…」句型。
- 數字要跟幾何尺寸、DESIGN.md 一致；自己推的數字要算過、數量級合理。

## 工作方式
- 先做大形體 → 預覽 → 內部 → 預覽 → 細節 → 預覽。每個模型大約 4–7 輪預覽，把明顯的問題修到好：漂浮物件、穿模、材質單調、內部太空、比例怪、拆開後重疊。
- 電腦上還有使用者自己的 Blender 在跑：**同時間只開一個 Blender，絕對不要 kill 任何 blender 程序**。記憶體有限，預覽維持 samples ≤ 24、寬 ≤ 1600。
- 不要開 subagent、不要 git、不要裝套件。暫存檔放 `build/tmp/<你的代號>/`。
- 完成後回報：每個模型一兩句說明、三角形/draw call 數字、還不滿意或沒做到的地方（誠實說）。
