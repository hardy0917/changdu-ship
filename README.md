# 可以拆開來看的三艘巨型飛船：長渡號、北冥號與圖南號

一個互動 3D 網站。你可以點進三艘虛構的飛船，切開艙段、逐層拆解，看每個零件負責什麼，也能看它們從頭到尾怎麼蓋起來。左上角可以切換要看哪一艘。

- **長渡號**：50 公里長的世代飛船，用核融合飛 400 年
- **北冥號**：75,000 公里長的雪茄型飛船，比木星直徑的一半還長，用一顆 0.06 公釐的黑洞當引擎
- **圖南號**：150 AU 長的救援航空母艦，比海王星軌道寬 2.5 倍，用中子星當引擎，帶著四顆太陽去救人

**[線上看長渡號](https://hardy0917.github.io/changdu-ship/)**　**[線上看北冥號](https://hardy0917.github.io/changdu-ship/?ship=beiming)**　**[線上看圖南號](https://hardy0917.github.io/changdu-ship/?ship=tunan)**（全部看完，長渡號約 100 MB、北冥號約 45 MB、圖南號約 30 MB，建議用電腦和 Wi-Fi 開啟）

![長渡號全船](docs/images/ship.jpg)

> **這是 AI 做的。** 模型、貼圖、程式和文字都由 AI（Anthropic 的 Claude）依使用者的指示產生，內容是虛構的，只供參考。詳見[免責聲明](#免責聲明)。

## 可以看什麼

- 長渡號：13 個艙段、13 個特寫場景，386 個有說明的零件
- 北冥號：11 個艙段、一份十二層剖面、5 個特寫場景，236 個有說明的零件
- 圖南號：11 個艙段、一份十層剖面、5 個特寫場景，234 個有說明的零件
- 圖南號的 8 種施工機器：每台都能拆開，96 個零件都寫了用什麼做、怎麼做，也有組裝動畫
- 藍圖：三艘船共 71 張圖紙，有側視、俯視、縱剖面、橫剖面、拆解圖、尺寸線和零件表。線條直接從 3D 模型算出來，可以一直放大，點零件會標出來
- 材料清單：每艘船 20 多種材料，寫了用多少、從哪裡來、怎麼做、用在哪一段。建造的每一步也列出用掉哪些材料，全部加起來剛好等於船的總重
- 能源演變：從化學火箭到中子星的九代能源，每一代都有可以拆開的引擎，並比較能量、噴速、飛到隔壁恆星的時間和功率
- 一層一層打開：點一個零件，再點它，就在原地掀開一層，旁邊的東西都還在。1,000 多個零件都可以
- 動手玩：74 樣東西可以親手試。燃料和水會晃、會濺，沙子和土會流、會整片滑下去，還能切換地球、月球和無重力；也可以往黑洞丟東西、關掉磁場看電漿撞牆、用光推帆
- 拆解滑桿：從外殼到內部一層層分開，也能拆整艘船
- 建造過程動畫：三艘船各有 14 個階段（長渡號 120 年、北冥號 3,000 年、圖南號 12,000 年），每個艙段也有自己的組裝步驟
- 剖面、系統流向（電力、燃料、熱、水、空氣、人員、貨物、資料）
- 比大小：長渡號對玉山、台北 101、航空母艦；北冥號對木星、地球、月球；圖南號對整個太陽系
- 比例尺：從台北 101 一路放大到銀河系，三艘船都在同一條尺上

| 居住艙筒 | 居住艙筒拆解 |
|---|---|
| ![居住艙筒剖面](docs/images/habitat.jpg) | ![居住艙筒拆解](docs/images/habitat-exploded.jpg) |
| **全船拆解** | **住宅街區特寫** |
| ![全船拆解](docs/images/ship-exploded.jpg) | ![住宅街區](docs/images/street.jpg) |
| **建造中：焊接兩個大圓筒** | **建造中：在筒內蓋城市** |
| ![焊接兩個大圓筒](docs/images/build-hull.jpg) | ![在筒內蓋城市](docs/images/build-city.jpg) |

### 打開和動手玩

| 液氧槽翻過來 | 往黑洞丟東西 | 住宅一次打開一層 |
|---|---|---|
| ![液氧在玻璃槽裡晃動](docs/images/play-lox.jpg) | ![一團東西被黑洞拉長](docs/images/play-hole.jpg) | ![住宅一層一層打開](docs/images/play-homes.jpg) |

### 藍圖

![圖南號全船總圖](docs/images/blueprint-tunan.jpg)

| 北冥號居住筒林 | 長渡號燃料槽區 |
|---|---|
| ![居住筒林藍圖](docs/images/blueprint-habitat.jpg) | ![燃料槽區藍圖](docs/images/blueprint-fuel.jpg) |

### 材料

![長渡號的材料，各堆成一塊方塊](docs/images/materials.jpg)

### 能源演變

![九代能源每公斤燃料的能量比較](docs/images/energy.jpg)

| 核脈衝 | 戴森群 |
|---|---|
| ![核脈衝引擎剖面](docs/images/energy-pulse.jpg) | ![戴森群與光帆](docs/images/energy-dyson.jpg) |

### 北冥號

![北冥號剖面](docs/images/beiming-cut.jpg)

| 居住筒林 | 黑洞心臟 |
|---|---|
| ![居住筒林](docs/images/beiming-habitat.jpg) | ![黑洞心臟](docs/images/beiming-hole.jpg) |
| **十二層剖面** | **建造中：織出整艘船的骨架** |
| ![十二層剖面](docs/images/beiming-layers.jpg) | ![織出骨架](docs/images/beiming-frame.jpg) |

### 圖南號

![圖南號](docs/images/tunan.jpg)

| 環世界艙 | 中子星引擎 |
|---|---|
| ![環世界艙](docs/images/tunan-ring.jpg) | ![中子星引擎](docs/images/tunan-star.jpg) |
| **施工機器拆解：母機** | **比例尺** |
| ![母機拆解](docs/images/tunan-robot.jpg) | ![比例尺](docs/images/tunan-ruler.jpg) |
| **建造中：織出整艘船的骨架** | **跟太陽系比大小** |
| ![織出骨架](docs/images/tunan-frame.jpg) | ![跟太陽系比大小](docs/images/tunan-compare.jpg) |

## 在自己的電腦執行

需要 [Node.js](https://nodejs.org/) 22.12 以上，以及支援 WebGL 2 的瀏覽器。建議使用有獨立顯示卡的電腦。

```
git clone https://github.com/hardy0917/changdu-ship.git
cd changdu-ship/web
npm install
npm run dev
```

再打開終端機顯示的網址。Windows 也可以直接雙擊 `開啟長渡號.bat`，第一次會自動安裝並建置。

## 修改模型

模型全部由 Python 腳本在 Blender 裡產生，所以沒有 `.blend` 檔。製作時使用 Blender 4.5 LTS。

```
blender -b --factory-startup --python blender/build.py -- M04 --preview
blender -b --factory-startup --python blender/build.py -- M04 --export
cd web
npm run pack -- M04
```

第一行輸出預覽圖，第二行匯出 GLB 到 `build/`，最後把它壓縮成網站用的檔案。`M01`–`M13` 是艙段，`D01`–`D13` 是特寫，`X01` 是比大小用的參考物，`X02` 是船塢與工程船。北冥號對應的是 `K01`–`K12`、`E04`–`E12`、`Y01` 和 `Y02`；圖南號是 `N01`–`N12`、`F04`–`F10`、施工機器 `R01`–`R08`、`Z01` 和 `Z02`。能源演變的引擎是 `P01`–`P07`（沒有 `P05`，核融合用 `D12`，黑洞用 `K09`，中子星用 `N10`）。

建造過程的階段、步驟和說明文字在 `web/src/build-plan.js`（長渡號）、`web/src/build-plan-b.js`（北冥號）和 `web/src/build-plan-c.js`（圖南號與施工機器），改完可以跑 `node scripts/check-build.mjs` 檢查有沒有漏掉零件。能源演變的說明與數字在 `web/src/energy-data.js`，用 `node scripts/check-energy.mjs` 檢查。可以晃和可以倒的東西列在 `web/src/play-data.js`，用 `node scripts/check-play.mjs` 檢查；流動的計算在 `web/src/sim.worker.js`。

`web/public/models/` 裡的 GLB 用 meshopt 壓縮過，重複物件另存在 `.inst.bin`，Blender 可能無法直接匯入。要在 Blender 裡使用，請先跑上面的 `--export`。少數有中文字的模型和貼圖腳本會讀取 Windows 的微軟正黑體，其他系統要自行改字型路徑。

| 位置 | 內容 |
|---|---|
| `blender/` | 建模腳本與工具庫 |
| `web/` | 網站程式、壓縮後的模型、貼圖與文案 |
| `tools/` | 共用材質與貼圖產生器 |
| `docs/` | 船的設定、各艙段需求、建模指南 |

## 免責聲明

- 本專案由 AI 產生，可能有錯誤、不合理或前後不一致的地方。
- 長渡號、北冥號和圖南號都是虛構的飛船。尺寸、功率、人口等數字是為了設定合理而推估的，不是真實工程資料，請勿用於工程、醫療、安全或學術引用。
- 為了看得清楚，部分厚度與比例經過誇大。例如北冥號的黑洞在畫面上放大了約一百億倍，圖南號的中子星放大了約四百五十萬倍。
- 文中提到的真實地點、建築與船艦只用來比較大小，本專案與相關單位沒有任何關係。
- 本專案按現狀免費提供，不附任何保證，使用風險由使用者自行承擔。

## 授權

以 [MIT 授權](LICENSE)開源。程式、模型、貼圖和文字都可以免費使用、修改、散布，也可以商用，只要保留授權聲明。

使用到的第三方套件各有自己的授權：three.js、Vite、meshoptimizer、glTF Transform（MIT）、postprocessing（Zlib）、n8ao（CC0）。網頁字型 Barlow 與 Noto Sans TC 由 Google Fonts 載入。

## English

An interactive 3D cutaway of three fictional ships: a 50 km fusion generation ship, a 75,000 km cigar-shaped ship (longer than half of Jupiter's diameter) powered by a spinning black hole, and a 150 AU rescue carrier (2.5 times the width of Neptune's orbit) powered by a neutron star. The third ship also lets you take apart the eight kinds of robots that build it. Click into the sections, slice them open, pull them apart, and watch each ship being built in 14 stages. A separate page follows nine generations of energy, from chemical rockets to a neutron star. [Open the live site](https://hardy0917.github.io/changdu-ship/). The interface is in Traditional Chinese.

**Made with AI.** The models, textures, code and text were generated by Anthropic's Claude under human direction. Everything is fictional and for reference only; the numbers are estimates, not engineering data. Provided free of charge, as is, without warranty, under the [MIT License](LICENSE).
