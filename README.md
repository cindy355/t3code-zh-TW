# T3 Code 繁體中文（台灣）

給 Windows 版 T3 Code Beta **0.1.13** 使用的非官方語言補丁。安裝後，可以在語言選單選擇「繁體中文（台灣）」，也能繼續使用簡體中文或其他內建語言。

補丁在自己的電腦上讀取 T3 Code 隨附的簡中翻譯，使用 OpenCC 台灣用詞轉換，並調整「對話」、「代理程式」、「分頁」、「儲存庫」等介面用語。涵蓋這個版本內建翻譯目錄的 10,295 個項目，部分文字仍可能需要人工潤飾。

## 安裝

1. 確認已安裝 Windows 版 T3 Code Beta 0.1.13 和 Python 3.11 或更新版本。
2. 下載這個儲存庫的 ZIP 並解壓縮，或用 Git 複製。保留此資料夾，還原時會用到裡面的原版備份。
3. 在資料夾內開啟 PowerShell，依序執行下列指令。安裝程式提示時，請完全結束 T3 Code，等指令執行完再重新開啟。

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe build.py
powershell.exe -NoProfile -File .\Apply.ps1
~~~

若 Windows 對下載的指令碼顯示封鎖訊息，可先檢閱 Apply.ps1，再在檔案內容中選取「解除封鎖」。

原先選用簡體中文的使用者會自動切換至繁中。其他使用者可以到設定搜尋「Language」或「語言」，手動選擇「繁體中文（台灣）」。

## 還原

在同一資料夾執行以下指令，並依提示結束 T3 Code。程式會用建置時保存的原版檔案還原。

~~~powershell
powershell.exe -NoProfile -File .\Apply.ps1 -Restore
~~~

## 相容性與驗證

這版只支援預設安裝位置的特定 Windows 版本。建置和安裝時會核對 SHA-256。T3 Code 更新後，請先確認新版本是否相容。此補丁僅處理應用程式內建的介面翻譯。

開發者可以在建置後使用 Node.js 24 驗證翻譯鍵、變數、語系選擇及模組引用。

~~~powershell
node --experimental-vm-modules verify.cjs
~~~