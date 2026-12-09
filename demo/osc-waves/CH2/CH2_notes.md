# 第 2 章　阻尼與受迫振盪 (damped and driven oscillations)

> 講義第 2 講只有十頁投影片，老師口頭補的東西（γ 的定義、例題 2-2 的更正、黑板上的共振振幅）都不在講義上。
> 這份筆記把講義、課堂錄音、錄影畫面與原文書對到同一頁，每一句標出它站在哪個來源上。

## 怎麼讀這份筆記 {#how-to-read}

- 每一句後面的小標籤是它的出處，顏色代表來源種類：〔講義 p.3〕是講義第 3 頁，〔書 p.41〕是原文書印刷頁碼第 41 頁，〔錄音 00:24〕是課堂錄音的時間，〔手寫 p.3〕是講義第 3 頁上的手寫註記。右欄統計本頁每種出處各有幾個。
- 〔推導〕是本筆記自己補的推導或歸納，講義與原文書都沒有逐字寫；〔勘誤〕是講義印錯的地方（紅框）；〔應注意〕是本筆記提醒的陷阱。
- 每節結尾的「一句話收斂」分四格：**核心**（一句因果）、**公式**（這節要記的式子）、**旋鈕 → 結果**（改什麼、會怎樣、依據哪一式）、**讀圖**（這節的圖讀得出什麼、讀不出什麼）。
- 例題的數字不是抄講義：由 `_build/ch2_paper.py` 重算，算式區塊由程式填入，最後一列對照講義印的值。

## 章節地圖 {#chapter-map}

| 節次 | 這節在回答什麼 | 講義頁 | 原文頁 |
|---|---|---|---|
| [2.1](#sec-2-1) | 加了阻力的振子，運動方程長什麼樣？ | p.3 | 書 p.41 |
| [2.2](#sec-2-2) | 阻力大小不同，運動有哪三種樣子？ | p.4–5 | 書 p.41 |
| [2.3](#sec-2-3) | 能量怎麼衰減？品質因子 Q 量的是什麼？ | p.6–7 | 書 p.42 |
| [2.4](#sec-2-4) | 外力推著振子時，振幅怎麼隨頻率變？ | p.8–10 | 書 p.43–44 |

<!-- gen:org-map -->
<figure class="org">
<svg class="org-svg" viewBox="0 0 1022 244" role="img" aria-label="本章各節：節名、這節在回答什麼、講義頁與重點公式"><defs><marker id="org-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="org-arrhead"/></marker></defs><a href="#sec-2-1"><rect class="org-node" x="0" y="0" width="230" height="204" rx="8"/><text class="org-h" x="14" y="36">2.1  阻尼振盪的運動方程</text><text class="org-q" x="14" y="66">彈簧振子加上阻力之後，運動</text><text class="org-q" x="14" y="88">方程怎麼寫，γ 和 ω₀ 這兩個</text><text class="org-q" x="14" y="110">符號各代表什麼。</text><text class="org-p" x="14" y="132">講義 p.3　書 p.41</text><text class="org-k" x="14" y="154">▸ 阻尼振子的標準形</text></a><path class="org-flow" d="M236,102.0 L258,102.0" marker-end="url(#org-arr)"/><a href="#sec-2-2"><rect class="org-node" x="264" y="0" width="230" height="204" rx="8"/><text class="org-h" x="278" y="36">2.2  欠阻尼、臨界阻尼、過阻尼</text><text class="org-q" x="278" y="66">式 (2) 的解有哪三種樣子，</text><text class="org-q" x="278" y="88">分界在哪裡。</text><text class="org-p" x="278" y="110">講義 p.4–5　書 p.41</text><text class="org-k" x="278" y="132">▸ 欠阻尼解</text></a><path class="org-flow" d="M500,102.0 L522,102.0" marker-end="url(#org-arr)"/><a href="#sec-2-3"><rect class="org-node" x="528" y="0" width="230" height="204" rx="8"/><text class="org-h" x="542" y="36">2.3  能量衰減與品質因子</text><text class="org-q" x="542" y="66">欠阻尼振子的能量怎麼掉，品</text><text class="org-q" x="542" y="88">質因子 Q 用一個數字描述什</text><text class="org-q" x="542" y="110">麼。</text><text class="org-p" x="542" y="132">講義 p.6–7　書 p.42</text><text class="org-k" x="542" y="154">▸ 品質因子</text></a><path class="org-flow" d="M764,102.0 L786,102.0" marker-end="url(#org-arr)"/><a href="#sec-2-4"><rect class="org-node" x="792" y="0" width="230" height="204" rx="8"/><text class="org-h" x="806" y="36">2.4  受迫振盪與共振</text><text class="org-q" x="806" y="66">外力 F0cos ω t 推著振子時，</text><text class="org-q" x="806" y="88">穩態振幅與相位怎麼隨驅動頻</text><text class="org-q" x="806" y="110">率 ω 變化。</text><text class="org-p" x="806" y="132">講義 p.8–10　書 p.43–44</text><text class="org-k" x="806" y="154">▸ 受迫振幅</text><text class="org-k" x="806" y="176">▸ 共振振幅</text></a><text class="org-cap" x="0" y="232">整理圖：本章四節的順序、各節的問題與重點公式（點方塊跳到該節）。由 tools/organizer.py 從本頁文字產生。</text></svg>
</figure>
<!-- /gen:org-map -->

## 來源與界線 {#sources}

- **講義**：`handout/CH2_handout.pdf`，10 頁投影片；第 3 頁與第 10 頁有紅筆手寫（課後自己寫的）。〔講義 p.1〕
- **課堂錄音**：`recording/CH2_lecture.srt`，2 分 46 秒的逐字稿；轉寫標出 3 處可能聽錯（見 [2.2](#sec-2-2) 與 [2.4](#sec-2-4)）。〔錄音 00:00〕
- **錄影畫面**：`recording/timeline/timeline.md` 由錄影對頁工具產生。工具每秒取一張小圖，畫面大跳就切一段，每段和講義各頁比相似度：比得上的段記下頁碼；比不上任何一頁（例如老師切到黑板）或段首段尾差了筆跡的段，才存一張畫面。本章只有兩段要看：02:19 老師在講義 p.10 上的紅筆、02:37 的黑板。〔錄音 02:20〕
- **原文書**：*A Short Course on Oscillations* 第 3 章 p.41–44（本示範虛構的原文書）。〔書 p.41〕
- 以上全部是 lecture-notes-kit 的示範材料，課程、講義、錄音與原文書都是虛構的；物理內容是標準的阻尼振子。〔應注意〕

## 2.1 阻尼振盪的運動方程 {#sec-2-1}

**這節在回答什麼**：彈簧振子加上阻力之後，運動方程怎麼寫，γ 和 ω₀ 這兩個符號各代表什麼。

![講義 p.3 原頁（含課後紅筆手寫「γ = b/2m！不是 b/m」）](handout/pages/p03_annotated.png)

講義把阻力寫成與速度成正比的 $-b\dot{x}$，$b$ 稱為阻尼係數 (damping coefficient)，單位 kg/s。〔講義 p.3〕
加上彈簧力 $-kx$，牛頓第二定律給出：〔講義 p.3〕〔書 p.41〕

$$m\ddot{x}+b\dot{x}+kx=0\qquad(1)$$

講義接著定義兩個符號，讓式子只剩兩個參數：自然角頻率 (natural angular frequency) $\omega_0=\sqrt{k/m}$，以及阻尼率 (damping rate) $\gamma=b/2m$。〔講義 p.3〕
式 (1) 除以 $m$ 得到標準形：〔講義 p.3〕

::: {.key label="阻尼振子的標準形 (standard form of the damped oscillator)"}
$$\ddot{x}+2\gamma\dot{x}+\omega_0^2x=0\qquad(2)$$
:::

講義 p.3 頁邊的紅筆手寫是「γ = b/2m！不是 b/m」，指的就是這個定義。〔手寫 p.3〕
老師上課也特別說「gamma 我定義成 b 除以 2m，這樣後面式子比較乾淨」。〔錄音 00:24〕
原文書同樣用 $\gamma=b/2m$，它的式 3.7 就是本筆記的式 (2)，所以本筆記全章沿用這個定義。〔書 p.41〕

> **〔應注意〕** 有些書把 $b/m$ 叫做 γ，這時式 (2) 的中間項會寫成 $\gamma\dot{x}$，後面每一條含 γ 的式子都差一個 2。
> 講義 p.10 的例題（本筆記的[例 2.2](#ex-2-2)）印的答案就是差在這個 2。〔推導〕

### 一句話收斂

**核心**：阻力只多了一個和速度成正比的項，所以整個運動只由兩個速率決定：回復有多快（ω₀）、耗散有多快（γ）。〔推導〕

**公式**：式 (1) 是物理形，式 (2) 是之後每一節都用的標準形；$\omega_0=\sqrt{k/m}$、$\gamma=b/2m$。〔講義 p.3〕

| 旋鈕 | 結果 | 依據 |
|---|---|---|
| $b$ 加倍 | γ 加倍 | $\gamma=b/2m$ 〔講義 p.3〕 |
| $m$ 加倍 | ω₀ 變 $1/\sqrt2$ 倍，γ 減半 | 式 (2) 的兩個定義〔推導〕 |

**讀圖**：本節沒有圖；講義 p.3 只有式子和頁邊手寫。〔講義 p.3〕

## 2.2 欠阻尼、臨界阻尼、過阻尼 {#sec-2-2}

**這節在回答什麼**：式 (2) 的解有哪三種樣子，分界在哪裡。

把試解 $x=e^{st}$ 代入式 (2)，得到特徵方程式 (characteristic equation) 的兩個根：〔講義 p.4〕

$$s=-\gamma\pm\sqrt{\gamma^2-\omega_0^2}\qquad(3)$$

根號裡的正負決定運動的樣子：〔講義 p.4〕〔書 p.41〕

- $\gamma<\omega_0$，欠阻尼 (underdamped)：根號是虛數，一邊振盪一邊衰減。〔講義 p.4〕
- $\gamma=\omega_0$，臨界阻尼 (critically damped)：重根，不振盪，回到零點最快。〔講義 p.4〕〔書 p.41〕
- $\gamma>\omega_0$，過阻尼 (overdamped)：兩個負實根，慢慢爬回零點，不越過。〔講義 p.4〕

![講義 p.4 原圖：三種阻尼的 x(t)](handout/pages/p04.png)

講義 p.4 的圖畫三條曲線，橫軸是時間 $t$（0 到 3 s），縱軸是位移除以初始位移 $x/x(0)$，三條都從 1 出發、初速為零。〔講義 p.4〕
藍線（欠阻尼）約 0.27 s 越過零點、0.5 s 到谷底約 −0.6，之後振幅一次比一次小；綠線（臨界）約 1 s 內貼近零點；棕線（過阻尼）最慢，3 s 時還沒完全回到零。〔講義 p.4〕
圖上看得出「臨界阻尼回得最快」，這是講義沒有寫成文字、只畫在圖裡的資訊。〔推導〕

欠阻尼時根號裡是負數，式 (3) 寫成 $s=-\gamma\pm i\omega_d$，其中 $\omega_d=\sqrt{\omega_0^2-\gamma^2}$。〔推導〕
兩個解 $e^{(-\gamma\pm i\omega_d)t}$ 疊加成實數，就是一個衰減的餘弦：〔講義 p.5〕〔書 p.41〕

::: {.key label="欠阻尼解 (underdamped solution)"}
$$x(t)=Ae^{-\gamma t}\cos(\omega_d t+\phi),\qquad \omega_d=\sqrt{\omega_0^2-\gamma^2}\qquad(4)$$
:::

![講義 p.5 原圖：欠阻尼的 x(t) 與紅色虛線的包絡線](handout/pages/p05.png)

$\omega_d$ 比 $\omega_0$ 略小；振幅被包絡線 $\pm e^{-\gamma t}$ 包住，就是講義 p.5 圖上上下兩條紅色虛線。〔講義 p.5〕
另外兩種情況講義只畫圖、不寫解，原文書也只給名稱；標準的形式是：臨界時 $x=(A+Bt)e^{-\gamma t}$，過阻尼時是兩個衰減指數 $e^{s_1t}$、$e^{s_2t}$ 的疊加（$s_{1,2}$ 為式 (3) 的兩個負實根）。本章後面用不到這兩式。〔推導〕
課堂逐字稿在這段把「阻尼」轉成了「組泥」，轉寫的術語比對有標出來，本筆記照講義的寫法改回。〔錄音 00:32〕

### 一句話收斂

**核心**：γ 和 ω₀ 誰大決定會不會振；γ 越接近 ω₀，振盪越少、回得越快，到 γ = ω₀ 剛好不振。〔推導〕

**公式**：式 (3) 判斷類型；欠阻尼用式 (4)。〔講義 p.4〕〔講義 p.5〕

| 旋鈕 | 結果 | 依據 |
|---|---|---|
| γ 從 0 增加到 ω₀ | 振盪變慢、衰減變快，最後不振 | 式 (3)、式 (4)〔推導〕 |
| γ 超過 ω₀ | 回到零點反而變慢 | 講義 p.4 圖的棕線〔講義 p.4〕 |

**讀圖**：p.4 的圖讀得出三種類型的形狀與快慢順序；讀不出 γ 的數值（講義沒標每條線用的 γ）。〔講義 p.4〕

## 2.3 能量衰減與品質因子 {#sec-2-3}

**這節在回答什麼**：欠阻尼振子的能量怎麼掉，品質因子 Q 用一個數字描述什麼。

能量正比於振幅平方，而式 (4) 的振幅是 $Ae^{-\gamma t}$，所以弱阻尼 ($\gamma\ll\omega_0$) 時能量以兩倍的速率衰減：〔講義 p.6〕〔書 p.42〕〔推導〕

$$E(t)\approx E_0\,e^{-2\gamma t}\qquad(5)$$

品質因子 (quality factor) 的定義是「$2\pi$ × 儲存的能量 ÷ 每一週期損失的能量」。〔講義 p.6〕〔書 p.42〕
由式 (5)，能量的損失率是 $-dE/dt=2\gamma E$；一個週期 $T=2\pi/\omega_0$ 損失 $2\gamma E\cdot T=4\pi\gamma E/\omega_0$。〔推導〕
代回定義，$Q=2\pi E\big/(4\pi\gamma E/\omega_0)$，化簡成：〔推導〕

::: {.key label="品質因子 (quality factor)"}
$$Q\approx\frac{\omega_0}{2\gamma}\qquad(6)$$
:::

由式 (5)，能量掉到 $1/e$ 要 $1/(2\gamma)$ 秒，這段時間振了 $\omega_0/(2\gamma)/(2\pi)=Q/2\pi$ 圈；原文書用同一句話解釋 Q 的意思。〔書 p.42〕〔推導〕
課堂逐字稿把「品質因子」轉成「品質銀子」，轉寫有標出這處。〔錄音 00:58〕

### 本節例題 {#ex-sec-2-3}

:::: {.example #ex-2-1}
**例 2.1　由 m、k、b 求 ω₀、γ、Q、ω<sub>d</sub>**

題目〔講義 p.7〕：質量 0.20 kg 的振子，彈簧常數 80 N/m，阻尼係數 0.40 kg/s，求 $\omega_0$、$\gamma$、$Q$ 與 $\omega_d$。

![講義 p.7 原頁：例題 2-1 的題目與講義印的答案](handout/pages/p07.png)

<!-- gen:ex-2-1 -->
::: params
**已知**

- $m$ = 0.20 kg〔講義 p.7〕
- $k$ = 80 N/m〔講義 p.7〕
- $b$ = 0.40 kg/s〔講義 p.7〕
:::

$$\omega_0=\sqrt{k/m}=\sqrt{80/0.2}=\boxed{20\ \mathrm{rad/s}}$$

$$\gamma=\frac{b}{2m}=\frac{0.4}{2\times0.2}=\boxed{1\ \mathrm{s^{-1}}}$$

$$Q=\frac{\omega_0}{2\gamma}=\frac{20}{2\times1}=\boxed{10}$$

$$\omega_d=\sqrt{\omega_0^2-\gamma^2}=\sqrt{20^2-1^2}=\boxed{19.97\ \mathrm{rad/s}}$$

重算與講義印的值〔推導〕：

| 量 | 重算 | 講義印的值 | 對照 |
|---|---|---|---|
| $\omega_0$ | 20 rad/s | 20 rad/s〔講義 p.7〕 | 一致 |
| $\gamma$ | 1 s$^{-1}$ | 1 s$^{-1}$〔講義 p.7〕 | 一致 |
| $Q$ | 10  | 10 〔講義 p.7〕 | 一致 |
| $\omega_d$ | 19.97 rad/s | 19.97 rad/s〔講義 p.7〕 | 一致 |
<!-- /gen:ex-2-1 -->

**討論**：Q = 10 表示能量掉到 1/e 之前大約振 1.6 圈；$\omega_d$ 和 $\omega_0$ 只差 0.1 %，弱阻尼近似成立。〔推導〕
::::

### 一句話收斂

**核心**：能量衰減比振幅快一倍，Q 把「耗散有多慢」換成「能振幾圈」。〔推導〕

**公式**：式 (5)、式 (6)；例題常用 $Q=\omega_0 m/b$（式 (6) 代入 $\gamma=b/2m$）。〔推導〕

| 旋鈕 | 結果 | 依據 |
|---|---|---|
| $b$ 減半 | Q 加倍 | 式 (6)〔推導〕 |
| $k$ 變 4 倍 | ω₀ 與 Q 都加倍 | 式 (6)〔推導〕 |

**讀圖**：本節沒有圖；能量正比於振幅平方，所以 [2.2](#sec-2-2) 講義 p.5 圖上的振幅包絡 $e^{-\gamma t}$ 就是 $\sqrt{E(t)/E_0}$。〔講義 p.5〕〔推導〕

## 2.4 受迫振盪與共振 {#sec-2-4}

**這節在回答什麼**：外力 $F_0\cos\omega t$ 推著振子時，穩態振幅與相位怎麼隨驅動頻率 ω 變化。

加上週期外力，式 (1) 變成：〔講義 p.8〕

$$m\ddot{x}+b\dot{x}+kx=F_0\cos\omega t\qquad(7)$$

等暫態以式 (4) 的速率衰減掉之後，只剩穩態 $x=A\cos(\omega t-\delta)$。〔講義 p.8〕
講義直接給結果；來由是把這個試解代入式 (7)，$\cos\omega t$ 與 $\sin\omega t$ 兩項的係數各自相等，解出 $A$ 與 δ。〔推導〕〔書 p.43〕
δ 是位移落後外力的相位，取值在 0 到 π 之間：〔推導〕

::: {.key label="受迫振幅 (driven amplitude)"}
$$A(\omega)=\frac{F_0/m}{\sqrt{(\omega_0^2-\omega^2)^2+(2\gamma\omega)^2}}\qquad(8)$$
:::

$$\tan\delta=\frac{2\gamma\omega}{\omega_0^2-\omega^2}\qquad(9)$$

![講義 p.9 原圖：Q = 2、5、10 的共振曲線](handout/pages/p09.png)

講義 p.9 的圖橫軸是 $\omega/\omega_0$（0.2 到 1.8），縱軸是 $Ak/F_0$（振幅除以靜態位移）；Q = 10 的藍線峰高約 10，Q = 2 的棕線峰高約 2。〔講義 p.9〕
峰高等於 Q 這件事講義沒有寫成文字，代入式 (8) 與式 (6) 才看得出來（下一段）。〔推導〕

在 $\omega=\omega_0$ 時，式 (8) 分母只剩 $2\gamma\omega_0$，再用式 (6) 換掉 γ：〔推導〕〔書 p.43〕

::: {.key label="共振振幅 (amplitude at resonance)"}
$$A(\omega_0)=\frac{F_0}{2m\gamma\omega_0}=\frac{QF_0}{k}\qquad(10)$$
:::

老師在黑板上把這一步寫了一次，畫面是錄影對頁工具抓出的「對不到講義」那一段：〔錄音 02:20〕

![課堂錄影 02:37 畫面（合成示範錄影）：黑板上寫「A = F0/(2mγω0) = 0.50/(2·0.20·1.0·20) = 0.0625 m = 6.25 cm = QF0/k」](recording/timeline/key_0237.png)

共振曲線的寬度由式 (6) 得 $\Delta\omega\approx2\gamma=\omega_0/Q$，Q 越大峰越窄。〔講義 p.9〕〔書 p.44〕

> **〔應注意〕** 講義寫「半高寬」，沒說是哪條曲線。原文書寫明這是**功率**（$A^2$）曲線在一半高度處的全寬；振幅曲線在一半高度處要寬得多。〔書 p.44〕〔推導〕
振幅的峰其實落在 $\omega_r=\sqrt{\omega_0^2-2\gamma^2}$，比 ω₀ 低一點；Q ≥ 5 時差約 1 % 以內，所以講義直接用 ω₀。〔書 p.44〕
逐字稿把「共振峰」轉成「公正峰」，轉寫有標出這處。〔錄音 01:44〕

### 本節例題 {#ex-sec-2-4}

:::: {.example #ex-2-2}
**例 2.2　共振時的穩態振幅**

題目〔講義 p.10〕：沿用例 2.1 的振子，外力振幅 0.50 N、驅動頻率等於 ω₀，求穩態振幅 A。

<!-- gen:ex-2-2 -->
::: params
**已知**

- $m$ = 0.20 kg〔講義 p.7〕
- $k$ = 80 N/m〔講義 p.7〕
- $b$ = 0.40 kg/s〔講義 p.7〕
- $F_0$ = 0.50 N〔講義 p.10〕
:::

由例 2.1：$\gamma=1\ \mathrm{s^{-1}}$，$\omega_0=20\ \mathrm{rad/s}$，$Q=10$。〔推導〕

$$A(\omega_0)=\frac{F_0}{2m\gamma\omega_0}=\frac{0.5}{2\times0.2\times1\times20}=0.0625\ \mathrm{m}=\boxed{6.25\ \mathrm{cm}}$$

驗算（式 (10) 的另一種寫法）：$QF_0/k=10\times0.5/80=0.0625\ \mathrm{m}$。〔推導〕

重算與講義印的值〔推導〕：

| 量 | 重算 | 講義印的值 | 對照 |
|---|---|---|---|
| $A$ | 6.25 cm | 12.5 cm〔講義 p.10〕 | **不一致** |
<!-- /gen:ex-2-2 -->

![課堂錄影 02:19 畫面：老師在講義 p.10 圈出答案並寫「少一個 2 → 6.25 cm」](recording/timeline/key_0219.png)

> **〔勘誤〕** 講義 p.10 印的 $A=F_0/(m\gamma\omega_0)=12.5$ cm 少了式 (10) 分母的 2，正確值是 6.25 cm。
> 三個來源一致：程式重算（上面的算式區塊）、老師上課的更正、原文書式 3.19。〔書 p.43〕
> 老師的更正有兩處紀錄：02:08 口頭說「講義這邊少了一個 2，答案應該是 6.25 公分」，02:19 的畫面是同一段裡在講義上補的紅筆（上圖）。〔錄音 02:08〕

講義 p.10 頁邊的紅筆手寫「？跟 p.8 的式子對不起來」，是課後自己發現對不上時寫的；它指的正是這個少掉的 2。〔手寫 p.10〕
::::

### 一句話收斂

**核心**：驅動頻率靠近 ω₀ 時，外力每一圈都推在同方向，振幅只被阻尼擋住，所以峰高正比於 Q。〔推導〕

**公式**：式 (8) 求任意 ω 的振幅；共振時用式 (10)；半高寬 $\Delta\omega\approx\omega_0/Q$。〔講義 p.8〕〔講義 p.9〕

| 旋鈕 | 結果 | 依據 |
|---|---|---|
| Q 加倍 | 共振振幅加倍、峰寬減半 | 式 (10)、式 (6)〔推導〕 |
| ω 遠低於 ω₀ | $A\to F_0/k$（靜態位移） | 式 (8)〔推導〕 |
| ω 遠高於 ω₀ | $A\to F_0/m\omega^2$，相位落後 π | 式 (8)、式 (9)〔推導〕 |

**讀圖**：p.9 的圖讀得出峰高（約等於 Q）與峰寬；讀不出相位，相位要看式 (9)。〔講義 p.9〕

## 本章總結 {#summary}

<!-- gen:org-summary -->
<figure class="org">
<svg class="org-svg" viewBox="0 0 1022 246" role="img" aria-label="本章各節之間的公式引用關係"><defs><marker id="org-arr2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" class="org-arrhead"/></marker></defs><path class="org-rel" d="M131.0,142 C131.0,108 363.0,108 363.0,142" marker-end="url(#org-arr2)"/><text class="org-rl" x="247.0" y="112.5" text-anchor="middle">式 (2)</text><path class="org-rel" d="M395.0,142 C395.0,108 627.0,108 627.0,142" marker-end="url(#org-arr2)"/><text class="org-rl" x="511.0" y="112.5" text-anchor="middle">式 (4)</text><path class="org-rel" d="M659.0,142 C659.0,108 891.0,108 891.0,142" marker-end="url(#org-arr2)"/><text class="org-rl" x="775.0" y="112.5" text-anchor="middle">式 (6)</text><path class="org-rel" d="M421.0,142 C421.0,74 865.0,74 865.0,142" marker-end="url(#org-arr2)"/><text class="org-rl" x="643.0" y="87.0" text-anchor="middle">式 (4)</text><path class="org-rel" d="M157.0,142 C157.0,40 839.0,40 839.0,142" marker-end="url(#org-arr2)"/><text class="org-rl" x="498.0" y="61.5" text-anchor="middle">式 (1)</text><a href="#sec-2-1"><rect class="org-node" x="0" y="142" width="230" height="64" rx="8"/><text class="org-h" x="115.0" y="180" text-anchor="middle">2.1  阻尼振盪的運動方程</text></a><a href="#sec-2-2"><rect class="org-node" x="264" y="142" width="230" height="64" rx="8"/><text class="org-h" x="379.0" y="180" text-anchor="middle">2.2  欠阻尼、臨界阻尼、過阻尼</text></a><a href="#sec-2-3"><rect class="org-node" x="528" y="142" width="230" height="64" rx="8"/><text class="org-h" x="643.0" y="180" text-anchor="middle">2.3  能量衰減與品質因子</text></a><a href="#sec-2-4"><rect class="org-node" x="792" y="142" width="230" height="64" rx="8"/><text class="org-h" x="907.0" y="180" text-anchor="middle">2.4  受迫振盪與共振</text></a><text class="org-cap" x="0" y="236">整理圖：箭頭表示後一節用到前一節的式子（線上標式號）；只畫本頁正文裡寫出的「式 (n)」引用。</text></svg>
</figure>

::: takeaway
**各節核心**（逐字取自各節的「核心」）

- **[2.1](#sec-2-1)**　阻力只多了一個和速度成正比的項，所以整個運動只由兩個速率決定：回復有多快（ω₀）、耗散有多快（γ）。〔推導〕
- **[2.2](#sec-2-2)**　γ 和 ω₀ 誰大決定會不會振；γ 越接近 ω₀，振盪越少、回得越快，到 γ = ω₀ 剛好不振。〔推導〕
- **[2.3](#sec-2-3)**　能量衰減比振幅快一倍，Q 把「耗散有多慢」換成「能振幾圈」。〔推導〕
- **[2.4](#sec-2-4)**　驅動頻率靠近 ω₀ 時，外力每一圈都推在同方向，振幅只被阻尼擋住，所以峰高正比於 Q。〔推導〕

**最常被引用的式子**（計數：本頁各節的正文、表格與例題裡寫到「式 (n)」的次數）

- 式 (6)（8 處）：$Q\approx\frac{\omega_0}{2\gamma}\qquad(6)$
- 式 (2)（6 處）：$\ddot{x}+2\gamma\dot{x}+\omega_0^2x=0\qquad(2)$
- 式 (8)（5 處）：$A(\omega)=\frac{F_0/m}{\sqrt{(\omega_0^2-\omega^2)^2+(2\gamma\omega)^2}}\qquad(8)$
- 式 (3)（4 處）：$s=-\gamma\pm\sqrt{\gamma^2-\omega_0^2}\qquad(3)$
:::
<!-- /gen:org-summary -->

## 附錄 A｜本章參數與數值總表 {#appendix-a}

<!-- gen:values -->
| 量 | 值 | 來源 |
|---|---|---|
| $m$ | 0.20 kg | 〔講義 p.7〕 |
| $k$ | 80 N/m | 〔講義 p.7〕 |
| $b$ | 0.40 kg/s | 〔講義 p.7〕 |
| $F_0$ | 0.50 N | 〔講義 p.10〕 |
| $\omega_0$ | 20 rad/s | [例 2.1](#ex-2-1) |
| $\gamma$ | 1 s$^{-1}$ | [例 2.1](#ex-2-1) |
| $Q$ | 10 | [例 2.1](#ex-2-1) |
| $\omega_d$ | 19.97 rad/s | [例 2.1](#ex-2-1) |
| $A(\omega_0)$ | 6.25 cm | [例 2.2](#ex-2-2)（講義印 12.5 cm，見勘誤） |
<!-- /gen:values -->

## 附錄 B｜公式總整理 {#appendix-b}

| 式 | 內容 | 條件 | 節 |
|---|---|---|---|
| (1)、(2) | 阻尼振子運動方程與標準形 | 阻力正比於速度 | [2.1](#sec-2-1) |
| (3)、(4) | 特徵根；欠阻尼解與 $\omega_d$ | (4) 需 γ < ω₀ | [2.2](#sec-2-2) |
| (5)、(6) | 能量衰減；品質因子 | γ ≪ ω₀ | [2.3](#sec-2-3) |
| (7)–(10) | 受迫運動方程、穩態振幅、相位、共振振幅 | 穩態（暫態已衰減） | [2.4](#sec-2-4) |

## 附錄 C｜講義與原文書的差異 {#appendix-c}

| 位置 | 講義 | 原文書／重算 | 處理 |
|---|---|---|---|
| 講義 p.10 例題 2-2 | $A=F_0/(m\gamma\omega_0)=12.5$ cm | 書式 3.19 $F_0/(2m\gamma\omega_0)$；重算 6.25 cm | 〔勘誤〕採 6.25 cm |
| 講義 p.9 共振峰位置 | 峰畫在 ω₀ | 書 p.44：峰在 $\sqrt{\omega_0^2-2\gamma^2}$ | Q ≥ 5 時差約 1 % 以內，沿用講義 |
| 講義 p.9「半高寬」 | 沒說是哪條曲線 | 書 p.44：功率曲線的半高全寬 | 〔應注意〕框說明 |

## 詞彙表

| 中文 | English | 一句話定義 |
|---|---|---|
| 阻尼係數 | damping coefficient | 阻力與速度的比例常數 $b$，單位 kg/s |
| 阻尼率 | damping rate | $\gamma=b/2m$，振幅衰減的速率 |
| 自然角頻率 | natural angular frequency | 沒有阻尼時的振盪角頻率 $\omega_0=\sqrt{k/m}$ |
| 品質因子 | quality factor | $2\pi$ × 儲存能量 ÷ 每週期損失能量，弱阻尼時 $\omega_0/2\gamma$ |
| 共振 | resonance | 驅動頻率接近 ω₀ 時穩態振幅出現峰值 |
