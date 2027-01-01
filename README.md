<div align="center">

# lecture-notes-kit

**把上課錄音、講義和原文書，整理成每一句都對得回來源的複習筆記。**

講義是配著老師講的：老師口頭補的定義、黑板上的推導、課堂上的更正，講義上都沒有。這個 kit 是一套做法加一組小工具：每一句標出它站在講義哪一頁、原文書哪一頁、錄音哪一分鐘；例題數字由程式重算，再和講義印的值對照；寫完交給沒看過講義的讀者冷讀，找出跳步。附一門虛構課的完整示範頁。

**繁體中文** · [English](README.en.md)

[![code: MIT](https://img.shields.io/badge/code-MIT-22863a?style=flat-square)](LICENSE)
[![docs: CC BY 4.0](https://img.shields.io/badge/docs-CC_BY_4.0-22863a?style=flat-square)](LICENSE-DOCS)
[![demo: invented course](https://img.shields.io/badge/demo-invented_course-1f2328?style=flat-square)](demo/osc-waves/CH2/CH2_notes.md)
[![Python 3.12](https://img.shields.io/badge/python-3.12_tested-1f2328?style=flat-square)](docs/DEVELOPER.md#環境)

[看示範](#一眼看懂) · [做法](#做法七步) · [用法](#用法) · [限制](#限制) · [開發者文件](docs/DEVELOPER.md) · [方法本文 SKILL.md](skill/SKILL.md) · [給 agent 的入口](AGENTS.md) · [版本紀錄](CHANGELOG.md)

<img src="docs/assets/hero.png" alt="左右兩欄的對照圖。左欄是三個輸入：虛構講義第 10 頁的例題 2-2，印的答案是 A = F0/(mγω0) = 12.5 cm，頁邊有紅筆手寫「？跟 p.8 的式子對不起來」；課堂逐字稿兩行，02:08 那行是「所以講義這邊少了一個 2，答案應該是 6.25 公分」；原文書第 43 頁的公式 A = F0/(2 m gamma omega0)。右欄是輸出的筆記頁：例 2.2 的參數卡每個數值標著講義頁碼，程式重算出 6.25 cm 並在對照表標「不一致」，接著是紅框勘誤，說明三個來源一致；每句後面有講義、原文書、錄音時間的小標籤。" width="960">

<sub>上圖由 <code>docs/assets/shoot.py</code> 從本 repo 的示範頁擷取組成。課程「振動與波」、講義、錄音、原文書全部是虛構的（由 <code>demo/osc-waves/_build/make_sources.py</code> 產生），物理內容是標準的阻尼受迫振子。圖上文字是中文。</sub>

</div>

## 它解決什麼

- **講義只有老師講的一半**：只轉抄講義的筆記，會把口述、黑板和課堂更正一起漏掉；複習時跳過的正是那幾步。
- **筆記沒有出處就無法核對**：「這句是講義寫的，還是我自己推的？」寫的當下記得，考前就忘了。這裡每一段都要標出處，建置時機器逐段檢查，沒標的段落、不認得的標籤、找不到原文的引句都會被擋。
- **講義印錯也照抄**：例題數字由程式從題目重算，最後一列和講義印的值對照；對不上就必須寫勘誤，並說明哪幾個來源支持正確值。
- **自己看得懂不代表別人看得懂**：寫完交給沒看過講義的讀者（另一個人，或另開一個 agent 只給它這頁）逐節找「要看講義才懂」的地方，修完並記錄才算完成。

## 一眼看懂

<table>
<tr>
<td width="50%" valign="top">

**每句出處標籤＋原圖先放**<br>
<sub>示範頁 2.1 節：講義原頁（含課後手寫）先放，再用文字講清楚</sub>

<img src="docs/assets/shots/sec_2_1.png" alt="示範筆記頁 2.1 節的畫面：虛構講義第 3 頁的原頁截圖，頁邊紅筆寫著「γ = b/2m！不是 b/m」，下面每一句後面有「講義 p.3」「書 p.41」「錄音 00:24」等彩色小標籤。" width="100%">

</td>
<td width="50%" valign="top">

**例題重算，和講義印的值對照**<br>
<sub>例 2.1：參數卡每個數值標出處，四個量都和講義一致</sub>

<img src="docs/assets/shots/example_2_1.png" alt="示範頁例 2.1 的畫面：參數卡列出 m、k、b 並各自標講義 p.7，四條算式算出 ω0 = 20 rad/s、γ = 1 s⁻¹、Q = 10、ωd = 19.97 rad/s，答案加框，最後一張表逐列對照講義印的值，四列都寫一致。" width="100%">

</td>
</tr>
<tr>
<td width="50%" valign="top">

**錄影只看有筆跡和黑板的段**<br>
<sub><code>tools/lecture_video.py</code> 把 2 分 46 秒的合成錄影切成 12 段，只存 2 張畫面</sub>

<img src="docs/assets/shots/video_board.png" alt="錄影對頁工具抓出的黑板畫面：深綠底上寫著例題 2-2 的推導，A = F0 / (2 m γ ω0) = 0.0625 m = 6.25 cm = Q F0 / k，下面圖說寫課堂錄影 02:37 的畫面並轉寫板書。" width="100%">

</td>
<td width="50%" valign="top">

**章尾整理圖：從本頁文字畫出來**<br>
<sub>箭頭是後一節用到前一節的式子；核心句逐字取自各節</sub>

<img src="docs/assets/shots/org_summary.png" alt="示範頁本章總結的畫面：四個節名方塊橫排，上方弧線箭頭標著式子編號，表示後面的節用到前面節的式子；下方卡片列出四節各自的核心句，以及被引用最多次的四條式子。" width="100%">

</td>
</tr>
</table>

示範頁本身：[`demo/osc-waves/CH2/CH2_notes.html`](demo/osc-waves/CH2/CH2_notes.html)（下載後用瀏覽器開；原稿 [`CH2_notes.md`](demo/osc-waves/CH2/CH2_notes.md)）。全部截圖與說明：[`docs/assets/shots/`](docs/assets/shots/README.md)。

## 做法（七步）

<img src="docs/assets/flow.png" alt="七個方塊由左到右排成一列，代表做法的步驟：讀講義與手寫、錄影對頁（有錄影才做）、對原文書、寫筆記並每句標出處、例題由程式重算、章首章尾整理圖、冷讀並修完。每個方塊下方寫著負責它的檔案或檢查，例如 tools/trace_check.py、tools/cold_read.py。" width="960">

<sub>上圖由 <code>docs/assets/flow.py</code> 產生，方塊對應 <a href="skill/SKILL.md">SKILL.md</a> 的步驟 1–5 與 7（步驟 0 建資料夾、步驟 6 建置檢查沒有畫成方塊，檢查寫在各方塊下方）；圖上文字是中文。下面是同一張圖的文字版。</sub>

```mermaid
flowchart LR
  A[讀講義與手寫<br>步驟 1] --> B[錄影對頁<br>有錄影才做]
  B --> C[對原文書<br>步驟 2]
  C --> D[寫筆記 每句標出處<br>步驟 3]
  D --> E[例題由程式重算<br>步驟 4]
  E --> F[章首章尾整理圖<br>步驟 5]
  F --> G[冷讀 修完才算好<br>步驟 7]
```

## 用法

**給 agent（貼給 Claude Code 或其他會讀檔的 agent）：**

```text
讀 https://github.com/WizerdBaChe/lecture-notes-kit/tree/v0.1.1 的 AGENTS.md 和 skill/SKILL.md，
照 demo/osc-waves 的形狀，把我這一講（講義 PDF、錄音逐字稿、原文書章節）整理成一章筆記：
每段標出處、例題寫重算腳本、建置後跑檢查，最後派一個沒看過講義的讀者冷讀並記錄。
```

**自己動手：**

```powershell
git clone --branch v0.1.1 https://github.com/WizerdBaChe/lecture-notes-kit
cd lecture-notes-kit
python -X utf8 verify/run_controls.py
python -X utf8 tools/notes_build.py demo/osc-waves
```

第三行跑所有工具的正反對照；第四行重建示範頁（需要 [pandoc](https://pandoc.org/)）。

**需要什麼**：Python 3.12（測過）＋ `numpy`、`Pillow`；建頁要 pandoc；錄影對頁要 ffmpeg；重產示範素材要 `matplotlib`、`fontTools` 和 Noto Sans TC 字型；截圖要 `playwright`。不需要任何 API key，資料不離開你的電腦。逐字稿用 [local-transcript-kit](https://github.com/WizerdBaChe/local-transcript-kit) 產生（本 kit 不重做）。

## 你想要……就讀……

| 你想要 | 讀 |
|---|---|
| 照這套做法整理自己的一講 | [`skill/SKILL.md`](skill/SKILL.md)，再看示範頁 |
| 看一頁做完長什麼樣 | [`demo/osc-waves/CH2/CH2_notes.md`](demo/osc-waves/CH2/CH2_notes.md) |
| 知道每條規則哪些有程式檢查、哪些只靠流程 | [`docs/EVIDENCE.md`](docs/EVIDENCE.md) 的執行對照表 |
| 改工具、加檢查 | [`docs/DEVELOPER.md`](docs/DEVELOPER.md) |
| 讓 agent 照著做 | [`AGENTS.md`](AGENTS.md)、[`llms.txt`](llms.txt) |

## 新增

- **v0.1.1**（2027-01-02）：參考用的原始出圖程式更新：同一章被好幾份考古題頁連到時，考古卡每一列會寫出來自哪一份。六支工具沒有變。
- **v0.1.0**（2026-12-10）：第一版。做法八步（0–7）、六支工具加一個字型輔助（`fonts.py`）、虛構示範課一章（含勘誤一處、冷讀 17 處的紀錄）。見 [CHANGELOG](CHANGELOG.md)。

## 限制

- **檢查的是「有沒有出處」，不是「說得對不對」**：機器確認每段有標籤、標籤認得、引句真的在那一頁、例題數字和重算一致；推導本身對不對、標籤是不是標在對的句子上，仍要人讀。哪些規則有程式把關、哪些只靠流程，逐條列在 [`docs/EVIDENCE.md`](docs/EVIDENCE.md) 的執行對照表。
- **假設使用者是會犯錯、不是會作弊的人**：故意貼一個無關但存在的頁碼，檢查擋不住。
- **錄影對頁只處理「投影片佔滿畫面」的錄影**：投影片只佔一角、或畫面常被視窗蓋住的錄影，需要特徵點比對的版本，本 kit 沒有帶（見 [DEVELOPER](docs/DEVELOPER.md)）。
- **整理圖的簡易版適合八節以內的章**：節數更多時關係線會擠在一起；進階的佈線在 [diagram-audience-fit](https://github.com/WizerdBaChe/diagram-audience-fit)。
- **上課錄音、講義和逐字稿通常屬於老師或學校**：只放在自己電腦讀書用；大量引用講義的筆記，公開前先取得同意。
- 只在 Windows 11 測過。

## 作者

巴哲 BaChe · [GitHub](https://github.com/WizerdBaChe) · [網站](https://wizerdbache.com/) · [YouTube](https://www.youtube.com/@wizerdbache) · [Threads](https://www.threads.com/@wizerd.bache)

## 授權

程式碼 [MIT](LICENSE)；文件、示範課（頁面、圖、虛構講義與原文書、虛構逐字稿、合成錄影）與圖片 [CC BY 4.0](LICENSE-DOCS)；第三方材料見 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。
