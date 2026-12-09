# 開發者文件 (DEVELOPER)

給要修改工具、加檢查、或拿這個 kit 做自己課程的人。做法本身在 [`skill/SKILL.md`](../skill/SKILL.md)（英文）；每條規則有沒有程式把關在 [`docs/EVIDENCE.md`](EVIDENCE.md) 的執行對照表 (enforcement map)。

## 結構

```text
lecture-notes-kit/
├── skill/SKILL.md                 做法本文（步驟 0–7）
├── tools/
│   ├── notes_build.py              建頁：整理圖 → pandoc → 檢查
│   ├── trace_check.py              出處檢查 T1–T3
│   ├── gen_blocks.py               <!-- gen:KEY --> 區塊讀寫
│   ├── organizer.py                章首卡片圖、章尾關係圖（從頁面文字產生）
│   ├── cold_read.py                冷讀紀錄檢查
│   ├── lecture_video.py            錄影 → 頁碼時間軸＋關鍵畫面
│   ├── fonts.py                    可變字型切成固定字重給 matplotlib
│   └── assets/notes.css            頁面樣式
├── demo/osc-waves/                虛構示範課「振動與波」
│   ├── course.json                 章節、來源、更新與冷讀紀錄
│   ├── index.html, _assets/        建出來的目錄頁與 CSS
│   ├── _build/make_sources.py      產生全部虛構來源
│   ├── _build/ch2_paper.py         第 2 講例題重算
│   ├── _evidence/CH2.jsonl         引句帳本
│   └── CH2/
│       ├── CH2_notes.md / .html     筆記頁
│       ├── handout/                 講義 PDF、逐頁文字、頁面圖（含手寫版）
│       ├── textbook/                原文書節錄 p.41–44
│       └── recording/               逐字稿 .srt、校對旗標、合成錄影、timeline/
├── docs/
│   ├── DEVELOPER.md, BUILD-SPEC.md, EVIDENCE.md
│   └── assets/                     README 圖與產生它們的 shoot.py、flow.py；shots/ 截圖
├── reference-impl/_site/          原專案四個檔案的逐位元組複本（來歷，不在這裡執行）
└── verify/                        正反對照、執行紀錄、未附檔路徑清單
```

## 元件與資料流

```mermaid
flowchart LR
  subgraph 來源
    H[講義 PDF<br>pages.json＋頁面圖]
    B[原文書節錄<br>pages.json]
    S[逐字稿 .srt]
    V[錄影 .mp4]
  end
  V --> LV[tools/lecture_video.py] --> TL[timeline.md<br>關鍵畫面]
  MD[CH2_notes.md<br>手寫正文] --> NB[tools/notes_build.py]
  RC[_build/ch2_paper.py] -->|gen_blocks.fill| MD
  NB -->|organizer.refresh| MD
  NB -->|pandoc| HTML[CH2_notes.html]
  NB --> TC[tools/trace_check.py]
  NB --> RC
  NB --> CR[tools/cold_read.py]
  H --> TC
  B --> TC
  S --> TC
  LED[_evidence/CH2.jsonl] --> TC
  CJ[course.json] --> CR
```

`notes_build.py` 的順序：先刷新整理圖區塊（`organizer.refresh`），再用 pandoc 轉 HTML（MathML），把〔…〕換成彩色出處標籤、〔勘誤〕〔應注意〕段落換成紅框／黃框，最後跑 `trace_check`（錯誤＝失敗）、該章的重算腳本 `--check`（不一致＝失敗）、`cold_read`（只警告，不擋建置；發布時當成待修）。

## 環境

| 需要 | 用途 | 沒有時 |
|---|---|---|
| Python 3.12（測過 3.12.7） | 全部 | — |
| numpy、Pillow | `lecture_video.py`、示範素材 | 錄影工具無法執行 |
| pandoc（測過 3.9） | 建頁；放 PATH 或設 `PANDOC=<路徑>` | `notes_build.py` 結束並說明；`run_controls.py` 的建頁對照標 SKIP |
| ffmpeg（測過 8.1） | 錄影工具、重產合成錄影 | 錄影對照標 SKIP |
| matplotlib、fontTools | 重產示範素材、`flow.py`、`shoot.py`；fontTools 切固定字重（`tools/fonts.py`） | 只影響重產 |
| playwright（Python，裝好 Chromium） | `shoot.py` 截圖 | 只影響 README 圖 |
| 中文字型 Noto Sans TC（OFL） | 示範素材的字 | `make_sources.py` 結束並說明 |

不需要 API key，也不連網。

## 驗證

```powershell
python -X utf8 verify/run_controls.py
```

11 組對照，每組都印出「示範頁的值」和「埋了錯之後的值」：

| 對照 | 示範頁 | 埋的錯 |
|---|---|---|
| 五支工具的 `--selftest` | ok | 各自內建的錯例（fonts：同一個字用最細字重與切出的一般、粗體字重各畫一次，比墨量；沒裝 Noto Sans TC 時標 SKIP） |
| trace_check | 0 錯 | 不存在的頁碼、拿掉一段的標籤、改壞一條引句 |
| 重算 | 0 區塊不同 | 在 ex-2-2 區塊手打 12.5 |
| cold_read | 0 待修 | 冷讀之後又改內容 |
| organizer | fresh | 改一句核心 |
| 建頁 | 0 stale | 手改 HTML |
| 錄影 | 12 段、2 張關鍵畫面 | 和附的 timeline.json 逐段比對 |

錯都埋在暫存資料夾的複本裡，不動 repo 內的檔案。紀錄：[`verify/controls_run.txt`](../verify/controls_run.txt)、[`verify/fresh_clone_run.txt`](../verify/fresh_clone_run.txt)。

## 刻意的設計

- **檢查只判斷它判斷得了的事**：有沒有標籤、頁碼存在、引句在頁上、數字和重算一致。推導對不對、標籤標得對不對，交給冷讀和人。
- **冷讀紀錄只看紀錄**：`cold_read.py` 無法知道讀者有沒有真的沒看過講義，所以 SKILL.md 把「讀者沒看過來源」寫成流程，EVIDENCE 標為 process only。
- **講義印的答案只拿來比，不拿來算**：重算腳本把講義答案放在獨立的表，算式只用題目給的數據。
- **整理圖不加任何自己的主張**：關係線只從「後一節寫到前一節定義的式 (n)」來；正文沒寫，圖上就沒有。
- **錄影只存兩種畫面**：有筆跡的、對不到講義頁的（黑板）。其他時段只寫進 timeline，讀 timeline 比看錄影快。
- **頁面外觀**：取作者的文章外觀（一個研究網站的 theme 數值，2026-12-02 定）：暖紙色底、鏽紅強調色、全頁只用 Noto Sans TC（不用襯線字）。左右兩條側欄用較深的 2 px 分隔線加淡紙板底，跟正文的格線分開；每節標題上方的換區線是 3 px 深灰。底紋層用 research-site-shell 的稿紙格線（24 px 方格，SH-26 `--ground-grid`），列印時關掉。例題、公式框、參數卡、表格、圖都放在素色紙板上，格線不會壓在數字底下。正文欄寬 760 px（theme 原本 680 px；這裡有例題表和投影片，放寬）。出處用膠囊形彩色小標籤、勘誤紅框；顏色同時配文字（「講義 p.3」），不只靠顏色辨識。
- **字型一律 Noto Sans TC**：系統裡的 Noto 多半只裝了可變字型 (variable font)，matplotlib 會把它畫成最細字重、粗體也無效。`tools/fonts.py` 先用 fontTools 切出 400／700 兩個固定字重再交給 matplotlib（`make_sources.py`、`flow.py` 都用它）；Pillow 直接設字重軸。
- **手寫字也用 Noto Sans TC**（作者 2026-12-10 定：全部用 Noto Sans TC）：「手寫」靠紅筆、微微傾斜和粗體跟印刷字區分，不靠另一套字型。楷書字型更像手寫，但常見的楷書授權不允許嵌進要公開的 PDF／圖片。

## 限制

- 錄影對頁用縮圖相關係數比對整張畫面，適合投影片佔滿畫面的錄影。投影片只佔一角、或常被其他視窗蓋住時，需要特徵點 (feature matching) 比對；原專案有這個版本，本 kit 沒有帶。
- 門檻（`CUT`、`CUT_FRAC`、`MATCH_MIN`、`INK_MIN`）是在合成示範錄影上定的；用在真實錄影時，請對照 `timeline.md` 目視檢查一次。
- 整理圖是簡易 SVG，節數多於八時關係線會擠；精細佈線在 [diagram-audience-fit](https://github.com/WizerdBaChe/diagram-audience-fit) 的 archdiag。
- 「一節收斂四格」的格式檢查原專案有（`reference-impl/_site/chapter_shape.py`），本 kit 沒有重寫，屬於流程。
- 只在 Windows 11 測過。

## 人工驗收

**A 必驗**（出錯會誤導讀者）

1. 打開 `demo/osc-waves/CH2/CH2_notes.html`：數學式正常顯示（不是原始 TeX），例 2.2 的答案有框。
2. 例 2.2 的對照表寫「不一致」，下面有紅框勘誤，說明講義、原文書、錄音三方支持 6.25 cm。
3. 兩張錄影關鍵畫面的中文字是正常字（不是方塊），p.10 的紅圈圈在印錯的答案上。
4. 右欄的出處統計和冷讀紀錄（17 處、修 16、回答 1）有顯示。

**B 體驗**（不影響正確性）

1. 章首、章尾整理圖的字不重疊、箭頭沒有擠在同一點。
2. 出處標籤的顏色在左欄說明裡找得到對應。
3. 窄視窗（手機寬度）下正文仍可讀。

## 重產 README 圖

```powershell
python -X utf8 docs/assets/shoot.py
python -X utf8 docs/assets/flow.py
```

`shoot.py` 用 playwright 開 `demo/osc-waves/CH2/CH2_notes.html` 截 12 張圖到 `docs/assets/shots/`，並組出 `docs/assets/hero.png`；`flow.py` 畫 `docs/assets/flow.png`。示範頁改了就重跑兩支，再看一次圖。
