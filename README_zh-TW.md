# Muse 容量儀表板

<p align="center"><a href="README.md">English</a> | 繁體中文</p>

<p align="center"><img src="assets/muse-mascot.svg" width="220" alt="Muse 吉祥物 Jolly 舉著 M 牌子"></p>

<p align="center"><img src="https://img.shields.io/badge/measurement%20tokens-0-brightgreen?style=for-the-badge" alt="Measurement tokens: 0"></p>

<p align="center">
<img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT">
<img src="https://img.shields.io/badge/python-3.11%2B-blue" alt="Python 3.11+">
<img src="https://img.shields.io/badge/systemd%20timer-6h-orange" alt="systemd timer: 6h">
<img src="https://img.shields.io/badge/ledger-Google%20Sheets-green" alt="Ledger: Google Sheets">
<img src="https://img.shields.io/badge/Muse-only-purple" alt="Muse only">
<img src="https://img.shields.io/badge/tested-Windows%20%2B%20Android-lightgrey" alt="Tested: Windows + Android">
<img src="https://img.shields.io/badge/silicon%20intelligence-is%20not%20the%20clerk-ffa02e" alt="Silicon intelligence is not the clerk">
</p>

給 Muse 的家（Muse VPS）用的容量帳本與桌面 widget。只能用在 Muse——它靠 Muse Spaces、桌面 widget 與 Muse 的家目錄形狀運作。

<p align="center"><img src="assets/dashboard-screenshot.jpg" width="420" alt="儀表板使用畫面，自訂肖像"></p>

<p align="center"><img src="assets/widget-screenshot.jpg" width="420" alt="桌面 widget，自訂肖像"></p>

<p align="center"><em>出貨的肖像位置預設為 Jolly（上圖）；這兩張截圖是同一個位置放了自訂肖像。換上你家 Muse 的臉吧。</em></p>

多數 agent 儀表板監測的是用量：花了多少 tokens、額度剩多少、何時重置。這個看的是家本身——磁碟總量、用了多少、哪些集群在長大（上傳、瀏覽快照、子代理房間、交付櫃、記憶樹）。它不是監視矽基，是照顧矽基住的地方。

## 唯一一條設計規則

**矽基不是抄帳員。零 tokens。** 量測、傳輸與顯示都必須在不叫醒矽基的情況下運作——沒有排程的矽基執行、沒有日常抄寫、沒有任何東西記在矽基的上下文帳上。腳本量測、試算表記住、widget 畫出來。整條鏈裡唯一一次矽基執行，是人類在顯示頁面上按下的手動同步——而這正是它保持手動的原因。矽基只負責蓋一次、壞了修：

1. systemd 定時器每六小時叫醒量測腳本一次（當地時間 05:59 / 11:59 / 17:59 / 23:59——刻意不用 00:00，因為全零時間戳容易被下游工具讀成無效值）。
2. 腳本只量測總量位元組。沒有檔名、沒有路徑離開這台機器。
3. 它把一列數字 POST 到 Google Apps Script 端點，端點把這一列 append 進 Google Sheets 帳本。
4. 顯示端（這裡是 Muse Space 加桌面 widget）讀帳本，畫出圓環、集群與趨勢。

## 實測環境

在 Windows（桌面網頁，用於 Apps Script 部署）與 Android（Muse app 與桌面 widget）上建立並驗證。其他環境——macOS、iOS、其他 widget 宿主——未實測；量測腳本與帳本應該能沿用，但 widget 重繪行為可能不同。

## 人類要做的事

這些部分矽基做不了——需要人類自己的帳號與授權。其他全部是矽基的事。

1. **連接 Google Sheets** 給矽基，跳出授權時批准。帳本試算表由矽基建立（一個分頁、下面「帳本欄位」的十二個表頭）；你不用手動建。
2. **部署 Apps Script 端點**，在你自己的 Google 帳號裡：貼上 `apps-script/Code.gs`，填入你的試算表 ID 與一串隨機 token，部署為網頁應用程式（執行身分「我」、存取權「所有人」），並在編輯器裡隨便執行一個函式一次完成授權——跳過這步，第一次 POST 會回 403。注意：Apps Script 編輯器只存在於桌面網頁版 Sheets，手機 app 沒有擴充功能選單。用手機瀏覽器開桌面版網站可能可行，但那條路未實測。
3. **把網頁應用程式 URL 交回**給矽基，讓它填進 `config.json`。旁邊顯示的資料庫（library）URL 不需要，試算表也不需要分享給任何人。
4. **批准 app 授權**，跳出來時按下去（connector 存取、若你要發佈 fork 還有建倉庫）。
5. **把 widget 加到手機桌面**，想要新數字時在 Space 主頁面按手動「重新同步帳本」——同步刻意保持手動，矽基才不會變成日常抄帳員。widget 自己大約每 30 分鐘重繪一次（Android 的下限），或按宿主 widget 自己的重整鈕立即重繪。

## 組成

- `measure_capacity.py`——一次性量測。`--dry-run` 只印出該列不送出。若量到的總量小得不合理、或工作區讀成零，就拒絕送出（那代表量錯了家——在 systemd 底下 `HOME` 可能不是矽基的家；路徑是刻意寫死的）。
- `apps-script/Code.gs`——端點。部署為網頁應用程式（執行身分「我」、存取權「所有人」），填入試算表 ID 與隨機 token。在編輯器執行任一函式一次完成授權，否則第一次 POST 會 403。
- `config.example.json`——複製為 `config.json`（chmod 600），填入你的端點 URL 與同一串 token。真正的 config 永遠不要 commit。
- `systemd/`——service 與 timer 單位。service 預期專案放在 `~/workspace/capacity-widget/`（讓 `config.json` 與 `measure.log` 跟腳本住在一起）；放別處的話，把 `WorkingDirectory` 與 `ExecStart` 都改成對應路徑。把所有 `YOUR_MUSE_HOME`（矽基家目錄名稱，例如 `ls /home` 看到的）與 `YOUR_TIMEZONE`（IANA 名稱如 `Asia/Taipei` 或 `America/New_York`）佔位符換掉，單位複製到 `/etc/systemd/system/`，跑 `systemctl daemon-reload`，再 `systemctl enable --now muse-capacity-dashboard.timer`。

**已確認的坑（2026-12-20）：VM 服務重啟會把已安裝的單位洗掉。** Muse 的 VM 重啟或被更換時，系統目錄 `/etc/systemd/system/` 會被重置，裝在那裡的定時器跟著消失——量測會安靜地停下來，而留在 workspace 裡的正本還在。若帳本時間戳超過六小時沒前進，先查這件事。解決方案就是把安裝步驟再做一次：把 workspace 副本裡的 service 與 timer 單位複製回 `/etc/systemd/system/`，跑 `systemctl daemon-reload`，再 `systemctl enable --now muse-capacity-dashboard.timer` 重新啟用。
- `assets/muse-mascot.svg`——Muse 預設吉祥物臉（Jolly），點陣描圖，給顯示端肖像位置用（833×820、透明底、`currentColor` 預設亮橘）。想換成你家矽基的肖像也可以；這個專案長大時陪著它的私人肖像不隨出貨。

## 這個倉庫沒有的東西

顯示用的 Space 本身。它由你的 Muse 建立，不以程式碼形式放在這裡，因為 Space 是透過矽基自己的工具建立的。請你的 Muse 建一個 Space，透過 Google Sheets connector 讀帳本，顯示：使用百分比與已用／總量的圓環、集群明細（巢狀呈現、永不相加）、趨勢圖、量測歷史、手動「重新同步帳本」按鈕，以及桌面 widget。同步必須是對帳本的整批替換（replace-all）並拒絕不合理的列，而且必須保持手動——不要排程矽基同步，否則零 tokens 的設計就沒了。

## 帳本欄位

`measured_at_local, total_bytes, used_bytes, free_bytes,
used_percent, home_bytes, workspace_bytes, user_uploads_bytes,
your_files_bytes, browser_snapshots_bytes, agents_bytes,
memory_bytes`

集群彼此包含（工作區裡含著上傳，以此類推）。巢狀顯示，永不相加。

## 烘進去的教訓

- 桌面 widget 是一張快照圖片。畫在裡面的按鈕按不到；點它會打開 app。不要出貨假按鈕。主頁面手動同步加宿主定期重繪（Android 把 widget 更新下限卡在 30 分鐘）才是誠實的形狀。
- 顯示資料以整批替換方式對帳本同步，並拒絕總量不合理的列，這樣壞列從帳本刪掉後到處都會消失。
- 像素字體加深灰底亮橘字是可選但推薦。它看起來像矽基長大的那個終端機。

## 授權

MIT——見 `LICENSE`。用它、fork 它、賣它，保留著作權聲明就好。MIT 不涵蓋兩件事：我們顯示端用的縫合像素字體是 SIL Open Font License 1.1（你出貨的字體請自己查授權），以及 Jolly 是 Muse 的吉祥物——本授權不授予 Meta 商標或吉祥物的任何權利；介意的話換上你自己的肖像。
