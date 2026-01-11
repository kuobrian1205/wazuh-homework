# GitHub 上傳指南

本指南說明如何將 wazuh-homework 專案上傳到 GitHub。

## 方法 1: 使用 Git 命令行（推薦）

### 步驟 1: 初始化 Git 倉庫

在專案目錄下打開終端機（PowerShell 或命令提示字元），執行：

```powershell
cd C:\Users\user\wazuh\wazuh-homework
git init
```

### 步驟 2: 添加所有文件

```powershell
git add .
```

### 步驟 3: 提交文件

```powershell
git commit -m "Initial commit: Wazuh homework project with 3 topics"
```

如果這是第一次使用 Git，需要先設置用戶資訊：

```powershell
git config --global user.name "您的姓名"
git config --global user.email "您的email@example.com"
```

### 步驟 4: 在 GitHub 上創建新倉庫

1. 登入 GitHub (https://github.com)
2. 點擊右上角的 **+** 號，選擇 **New repository**
3. 填寫倉庫資訊：
   - **Repository name**: `wazuh-homework` (或您想要的名稱)
   - **Description**: `Wazuh 資安專案作業 - 三個主題整合`
   - 選擇 **Public** 或 **Private**
   - **不要**勾選 "Initialize this repository with a README"（因為我們已經有文件了）
4. 點擊 **Create repository**

### 步驟 5: 連接本地倉庫到 GitHub

GitHub 會顯示命令，類似這樣：

```powershell
git remote add origin https://github.com/您的用戶名/wazuh-homework.git
git branch -M main
git push -u origin main
```

執行這些命令（將 URL 替換為您的實際倉庫 URL）。

### 步驟 6: 上傳文件

```powershell
git push -u origin main
```

如果提示輸入認證資訊：
- **用戶名**: 您的 GitHub 用戶名
- **密碼**: 使用 Personal Access Token（不是 GitHub 密碼）

#### 如何創建 Personal Access Token：

1. GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. 點擊 **Generate new token (classic)**
3. 設置：
   - Note: `wazuh-homework upload`
   - Expiration: 選擇有效期
   - 勾選 **repo** 權限
4. 點擊 **Generate token**
5. **複製 token**（只顯示一次）

## 方法 2: 使用 GitHub Desktop（圖形界面，更簡單）

### 步驟 1: 下載並安裝 GitHub Desktop

從 https://desktop.github.com/ 下載並安裝

### 步驟 2: 登入 GitHub Desktop

使用您的 GitHub 帳號登入

### 步驟 3: 添加本地倉庫

1. 點擊 **File** → **Add local repository**
2. 點擊 **Choose...**，選擇 `C:\Users\user\wazuh\wazuh-homework`
3. 點擊 **Add repository**

### 步驟 4: 提交更改

1. 在左側會看到所有文件
2. 在左下角輸入提交訊息：`Initial commit: Wazuh homework project`
3. 點擊 **Commit to main**

### 步驟 5: 發布到 GitHub

1. 點擊 **Publish repository**
2. 取消勾選 "Keep this code private"（如果要在公開倉庫）
3. 點擊 **Publish repository**

## 方法 3: 使用 GitHub Web 介面上傳（最簡單但較慢）

### 步驟 1: 在 GitHub 創建新倉庫

1. 登入 GitHub
2. 點擊 **+** → **New repository**
3. 填寫資訊並創建（這次可以勾選 README）

### 步驟 2: 上傳文件

1. 在倉庫頁面，點擊 **uploading an existing file**
2. 將整個 `wazuh-homework` 資料夾的內容拖拽到頁面
3. 輸入提交訊息
4. 點擊 **Commit changes**

## 常見問題

### Q: 提示 "fatal: not a git repository"

**A:** 確保您在正確的目錄下執行 `git init`

### Q: 認證失敗

**A:** 
- 使用 Personal Access Token 而不是密碼
- 確保 Token 有 `repo` 權限

### Q: 上傳後看不到文件

**A:**
- 檢查是否執行 `git add .`
- 檢查是否執行 `git commit`
- 檢查是否有錯誤訊息

### Q: 如何更新文件

**A:** 修改文件後執行：
```powershell
git add .
git commit -m "更新說明"
git push
```

## 快速命令參考

```powershell
# 初始化
git init
git add .
git commit -m "Initial commit"

# 連接 GitHub（替換為您的 URL）
git remote add origin https://github.com/用戶名/倉庫名.git
git branch -M main
git push -u origin main

# 之後更新
git add .
git commit -m "更新說明"
git push
```

## 推薦做法

1. **使用 .gitignore**：已經為您創建了，會忽略不必要的文件
2. **經常提交**：完成一個功能就提交一次
3. **寫清楚提交訊息**：說明這次改動的內容
4. **使用分支**：對於大功能可以使用分支開發

---

**提示**：如果遇到任何問題，可以查看 GitHub 的幫助文檔或使用 GitHub Desktop 的圖形界面。

