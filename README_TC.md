# 熱傳遞數位雙生 (Thermal Digital Twin)

一個基於 Python 的高速匯流排互連和運算模組熱管理數位雙生模擬。此專案實作了帶有虛擬感測器和閉迴路 PID 控制的 2D 瞬態熱擴散模型，用於風扇轉速調節。

## 功能特色

- **2D 熱擴散模型**：使用有限差分求解器配合對流冷卻
- **虛擬感測器**：具有高斯雜訊的真實溫度測量
- **PID 控制器**：閉迴路風扇轉速調節以維持目標溫度
- **工作負載產生**：模擬匯流排流量和熱點的合成熱模式
- **視覺化**：顯示溫度演化的動畫 GIF 輸出
- **可配置**：所有模擬參數的 JSON 基礎配置

## 安裝說明

### 系統需求

- Python 3.8 或更高版本
- pip 套件管理器
- [Anaconda/Miniconda](https://docs.conda.io/projects/miniconda/en/latest/)（推薦）

### 選項 1：Conda 環境（推薦）

建立並啟用專用的 conda 環境：

```bash
# 建立新環境
conda create -n thermal_digital_twin python=3.11 -y

# 啟用環境
conda activate thermal_digital_twin

# 安裝依賴套件
pip install -r requirements.txt
```

或從環境檔案重新建立：

```bash
# 從檔案重新建立環境
conda env create -f environment.yml

# 啟用環境
conda activate thermal_digital_twin
```

快速啟用腳本：

```bash
# 設定腳本為可執行（首次執行）
chmod +x activate_env.sh

# 啟用環境
./activate_env.sh
```

### 選項 2：虛擬環境

```bash
# 建立虛擬環境
python -m venv thermal_env

# 啟用環境
source thermal_env/bin/activate  # Windows: thermal_env\Scripts\activate

# 安裝依賴套件
pip install -r requirements.txt
```

### 必要套件

- `numpy`：數值計算和陣列操作
- `matplotlib`：繪圖和動畫產生
- `tqdm`：模擬步驟的進度條

## 使用方法

### 基本模擬

執行預設模擬：

```bash
python main.py
```

這將會：
1. 從 `configs/default.json` 載入配置
2. 執行 15 秒的熱模擬
3. 將日誌儲存到 `outputs/logs.npz`
4. 產生動畫為 `outputs/thermal_dt_sim.gif`
5. 產生摘要圖表為 `outputs/summary_plots.png`

### 自訂配置

使用自訂配置檔案：

```bash
python main.py --config configs/my_config.json
```

### 輸出檔案

#### 日誌 (`outputs/logs.npz`)
- `t`：時間戳記
- `pwm`：風扇 PWM 值
- `peak`：峰值溫度
- `mean`：平均溫度
- `p95`：95th 百分位溫度

#### 動畫 (`outputs/thermal_dt_sim.gif`)
- 熱圖形式的溫度場
- 時間進度
- 峰值溫度
- 風扇 PWM 值

#### 摘要圖表 (`outputs/summary_plots.png`)
- 溫度演化（峰值、平均值、95th 百分位）
- 風扇 PWM 控制訊號
- 溫度分佈直方圖
- 控制效能分析

## 配置參數

### 網格設定
- `nx`, `ny`：網格維度
- `dx`, `dy`：網格間距 (m)

### 物理性質
- `alpha`：熱擴散係數 (m²/s)
- `h_base`：基礎對流係數 (W/m²K)
- `rho_cp`：體積熱容量 (J/m³K)
- `t_amb`：環境溫度 (°C)

### 模擬控制
- `dt`：時間步長 (秒)
- `t_end`：模擬結束時間 (秒)

### 感測器
- `grid`：每維度的感測器數量
- `noise_std`：感測器雜訊標準差 (°C)

### 控制系統
- `target_peak`：目標峰值溫度 (°C)
- `kp`, `ki`, `kd`：PID 增益
- `pwm_rate_limit`：PWM 速率限制

### 流量/工作負載
- `level`：熱產生強度縮放因子

## 專案結構

```
thermal_digital_twin/
├── main.py                 # 主程式入口點
├── configs/
│   └── default.json       # 預設配置檔案
├── twin/
│   ├── __init__.py
│   ├── physics.py         # 熱物理模型
│   ├── workload.py        # 工作負載產生器
│   ├── sensors.py         # 虛擬感測器
│   ├── controller.py      # PID 控制器
│   ├── experiment.py      # 實驗協調器
│   └── viz.py            # 視覺化函數
├── outputs/               # 輸出檔案目錄
├── requirements.txt       # Python 依賴套件
├── environment.yml       # Conda 環境配置
├── activate_env.sh       # 環境啟用腳本
└── README.md            # 英文說明文件
```

## API 參考

### Experiment 類別

```python
from twin.experiment import Experiment

# 初始化實驗
exp = Experiment(config_dict)

# 執行模擬
log, frames = exp.run()
```

### 視覺化函數

```python
from twin.viz import animate_temperature, plot_summary

# 建立動畫
gif_path = animate_temperature(frames, log)

# 建立摘要圖表
plot_path = plot_summary(log)
```

## 故障排除

### 常見問題

**Q: 模擬執行緩慢**
A: 減少網格尺寸 (`nx`, `ny`) 或增加時間步長 (`dt`)

**Q: 記憶體不足**
A: 減少網格尺寸或降低動畫幀率

**Q: 配置檔案錯誤**
A: 檢查 JSON 語法和參數範圍

**Q: 依賴套件安裝失敗**
A: 使用 conda 環境或檢查 Python 版本相容性

### 效能優化

- 使用較小的網格尺寸進行快速測試
- 增加 `dt` 以加速模擬
- 停用動畫產生以節省記憶體

## 開發

### 程式碼風格

此專案遵循以下慣例：
- 使用 Google 風格 docstrings
- 完整的型別提示
- PEP 8 程式碼格式
- 描述性變數名稱

### 測試

```bash
# 安裝測試依賴
pip install pytest pytest-cov

# 執行測試
python -m pytest tests/

# 帶覆蓋率測試
python -m pytest --cov=twin tests/
```

## 授權

此專案採用 MIT 授權條款。

## 貢獻

歡迎提交問題和拉取請求！

1. Fork 此專案
2. 建立功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交變更 (`git commit -m 'Add some AmazingFeature'`)
4. 推送分支 (`git push origin feature/AmazingFeature`)
5. 開啟拉取請求

## 聯絡資訊

如有問題或建議，請建立 GitHub 問題。