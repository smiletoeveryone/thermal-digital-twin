# 熱傳遞數位雙生 - 安裝指南

## 系統需求

- Python 3.8 或更高版本
- pip 套件管理器
- [Anaconda/Miniconda](https://docs.conda.io/projects/miniconda/en/latest/)（推薦）

## 安裝方法

### 方法 1：Conda 環境（推薦）

#### 建立新環境
```bash
# 使用 Python 3.11 建立環境
conda create -n thermal_digital_twin python=3.11 -y

# 啟用環境
conda activate thermal_digital_twin

# 安裝依賴套件
pip install -r requirements.txt
```

#### 從環境檔案重新建立
```bash
# 從規格檔案建立環境
conda env create -f environment.yml

# 啟用環境
conda activate thermal_digital_twin
```

#### 快速啟用腳本
```bash
# 設定腳本為可執行（首次執行）
chmod +x activate_env.sh

# 啟用環境
./activate_env.sh
```

### 方法 2：虛擬環境

```bash
# 建立虛擬環境
python -m venv thermal_env

# 啟用環境（Linux/Mac）
source thermal_env/bin/activate

# 啟用環境（Windows）
# thermal_env\Scripts\activate

# 安裝依賴套件
pip install -r requirements.txt
```

### 方法 3：系統 Python

```bash
# 全域安裝依賴套件
pip install -r requirements.txt
```

## 必要套件

| 套件 | 版本 | 用途 |
|------|------|------|
| `numpy` | >=1.20.0 | 數值計算和陣列操作 |
| `matplotlib` | >=3.5.0 | 繪圖和動畫產生 |
| `tqdm` | >=4.60.0 | 模擬步驟的進度條 |

## 驗證安裝

安裝完成後，驗證設定：

```bash
# 檢查 Python 版本
python --version

# 檢查套件版本
pip list | grep -E "(numpy|matplotlib|tqdm)"

# 測試模擬
python main.py
```

預期輸出：
```
Simulating: 100%|██████████████████████████████| 300/300 [00:00<00:00, 2000.00step/s]
Animation saved to: outputs/thermal_dt_sim.gif
Summary plots saved to: outputs/summary_plots.png
```

## 故障排除

### 常見問題

#### 1. 找不到 Conda 指令
```bash
# 安裝 Miniconda
wget https://repo.anaconda.com/miniconda/Miniconda3-latest-MacOSX-x86_64.sh
bash Miniconda3-latest-MacOSX-x86_64.sh

# 或安裝 Anaconda
# 從以下位置下載：https://www.anaconda.com/products/distribution
```

#### 2. 權限錯誤
```bash
# 使用使用者安裝
pip install --user -r requirements.txt

# 或使用 conda
conda install numpy matplotlib tqdm
```

#### 3. 套件安裝失敗
```bash
# 升級 pip
pip install --upgrade pip

# 清除 pip 快取
pip cache purge

# 不使用快取安裝
pip install --no-cache-dir -r requirements.txt
```

#### 4. 匯入錯誤
```bash
# 檢查 Python 路徑
python -c "import sys; print(sys.path)"

# 驗證套件位置
python -c "import numpy; print(numpy.__file__)"
```

### 環境管理

#### 列出環境
```bash
conda env list
```

#### 移除環境
```bash
conda env remove -n thermal_digital_twin
```

#### 更新環境
```bash
conda activate thermal_digital_twin
pip install -r requirements.txt --upgrade
```

## 開發設定

對於貢獻者和開發者：

```bash
# 複製儲存庫
git clone <repository-url>
cd thermal_digital_twin

# 建立開發環境
conda create -n thermal_dev python=3.11 -y
conda activate thermal_dev

# 安裝開發依賴
pip install -r requirements.txt
pip install pytest pytest-cov black isort mypy

# 以開發模式安裝
pip install -e .
```

## 平台特定注意事項

### macOS
- 使用 Homebrew 安裝系統依賴
- 考慮使用 `conda` 獲得更好的套件管理

### Linux
- 確保已安裝開發標頭
- 使用系統套件管理器安裝先備條件

### Windows
- 使用 Anaconda 獲得最佳相容性
- 考慮使用 Windows Subsystem for Linux (WSL)

## 下一步

安裝成功後：
1. [執行第一次模擬](USAGE_TC.md)
2. [配置模擬參數](CONFIGURATION_TC.md)
3. [探索 API](API_TC.md)