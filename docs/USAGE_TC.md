# 熱傳遞數位雙生 - 使用指南

## 快速開始

### 基本模擬

執行預設模擬：

```bash
python main.py
```

此指令將會：
1. 從 `configs/default.json` 載入配置
2. 執行 15 秒的熱模擬
3. 將日誌儲存到 `outputs/logs.npz`
4. 產生動畫為 `outputs/thermal_dt_sim.gif`
5. 產生摘要圖表為 `outputs/summary_plots.png`

### 自訂配置

使用自訂配置執行：

```bash
python main.py --config configs/my_config.json
```

## 命令列選項

```bash
python main.py [選項]

選項：
  --config 路徑    配置檔案路徑（預設：configs/default.json）
  --help           顯示說明訊息
```

## 輸出檔案

### 日誌檔案 (`outputs/logs.npz`)

包含以 NumPy 壓縮格式儲存的時間序列資料：

| 變數 | 描述 | 單位 |
|------|------|------|
| `t` | 時間戳記 | 秒 |
| `pwm` | 風扇 PWM 值 | 0-1 |
| `peak` | 峰值溫度 | °C |
| `mean` | 平均溫度 | °C |
| `p95` | 第 95 百分位溫度 | °C |

在 Python 中載入日誌：
```python
import numpy as np

# 載入日誌資料
data = np.load('outputs/logs.npz')
time = data['t']
peak_temp = data['peak']
pwm_values = data['pwm']
```

### 動畫 (`outputs/thermal_dt_sim.gif`)

動畫 GIF 顯示：
- 熱圖形式的溫度場
- 時間進度
- 峰值溫度
- 風扇 PWM 值

### 摘要圖表 (`outputs/summary_plots.png`)

多面板圖表包含：
- 溫度演化（峰值、平均值、第 95 百分位）
- 風扇 PWM 控制訊號
- 溫度分佈直方圖
- 控制效能分析

## 進階使用

### Python API 使用

```python
from twin.experiment import Experiment
import json

# 載入配置
with open('configs/default.json', 'r') as f:
    config = json.load(f)

# 建立並執行實驗
exp = Experiment(config)
log, frames = exp.run()

# 存取結果
print(f"模擬在 {log['t'][-1]:.2f} 秒內完成")
print(f"峰值溫度：{max(log['peak']):.2f}°C")
```

### 自訂工作負載模式

修改 `configs/default.json` 以建立自訂熱模式：

```json
{
  "traffic": {
    "level": 2.0
  }
}
```

較高的流量等級會建立更強烈的熱模式。

### 感測器配置

調整感測器參數：

```json
{
  "sensors": {
    "grid": 8,
    "noise_std": 0.5
  }
}
```

- `grid`：每維度的感測器數量（較高 = 更多感測器）
- `noise_std`：感測器雜訊標準差（°C）

### 控制調校

微調 PID 控制器：

```json
{
  "control": {
    "target_peak": 75.0,
    "kp": 0.1,
    "ki": 0.01,
    "kd": 0.05,
    "pwm_rate_limit": 0.1
  }
}
```

## 效能優化

### 速度優化

為了更快的模擬：
- 減少網格尺寸 (`nx`, `ny`)
- 增加時間步長 (`dt`)
- 減少動畫幀數

```json
{
  "grid": {"nx": 32, "ny": 32},
  "sim": {"dt": 0.1},
  "viz": {"fps": 10}
}
```

### 記憶體優化

對於記憶體受限的系統：
- 使用較小的網格
- 停用動畫產生
- 減少感測器數量

### 品質優化

為了更高準確度：
- 增加網格解析度
- 減少時間步長
- 新增更多感測器
- 降低雜訊等級

## 批次處理

執行多個模擬：

```bash
#!/bin/bash
# 使用不同配置執行模擬

configs=("config1.json" "config2.json" "config3.json")

for config in "${configs[@]}"; do
    echo "使用 $config 執行模擬..."
    python main.py --config "configs/$config"

    # 重新命名輸出
    mv outputs/thermal_dt_sim.gif "outputs/sim_${config%.json}.gif"
    mv outputs/summary_plots.png "outputs/plots_${config%.json}.png"
done
```

## 視覺化選項

### 自訂動畫

```python
from twin.viz import animate_temperature

# 自訂動畫參數
gif_path = animate_temperature(
    frames=frames,
    log=log,
    out_gif_path="outputs/custom_animation.gif",
    fps=30  # 較高的幀率
)
```

### 摘要圖表自訂

```python
from twin.viz import plot_summary

# 產生摘要圖表
plot_path = plot_summary(
    log=log,
    out_plot_path="outputs/custom_summary.png"
)
```

## 故障排除

### 常見問題

#### 模擬執行過慢
- 減少網格維度
- 增加時間步長
- 檢查系統資源

#### 記憶體錯誤
- 減少網格尺寸
- 停用動畫
- 關閉其他應用程式

#### 未產生輸出檔案
- 檢查寫入權限
- 驗證輸出目錄存在
- 檢查配置檔案語法

#### 動畫品質問題
- 調整 matplotlib 後端
- 更新 matplotlib 版本
- 檢查系統圖形驅動程式

### 除錯模式

啟用詳細日誌：

```python
import logging
logging.basicConfig(level=logging.DEBUG)

# 使用除錯輸出執行模擬
exp = Experiment(config)
log, frames = exp.run()
```

## 範例

### 範例 1：高溫情境

```json
{
  "control": {
    "target_peak": 85.0
  },
  "traffic": {
    "level": 3.0
  }
}
```

### 範例 2：精確控制

```json
{
  "control": {
    "kp": 0.05,
    "ki": 0.005,
    "kd": 0.02,
    "pwm_rate_limit": 0.05
  },
  "sensors": {
    "grid": 12,
    "noise_std": 0.2
  }
}
```

### 範例 3：快速模擬

```json
{
  "grid": {"nx": 16, "ny": 16},
  "sim": {"dt": 0.2},
  "traffic": {"level": 1.0}
}
```

## 下一步

- [配置模擬參數](CONFIGURATION_TC.md)
- [探索 API 參考](API_TC.md)
- [貢獻專案](../CONTRIBUTING.md)