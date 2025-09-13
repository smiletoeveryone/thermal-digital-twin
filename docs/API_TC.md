# 熱傳遞數位雙生 - API 參考

## 核心類別

### Experiment

協調熱模擬的主要類別。

#### 建構函數

```python
Experiment(cfg: Dict[str, Any])
```

**參數：**
- `cfg`：配置字典

**範例：**
```python
from twin.experiment import Experiment
import json

with open('configs/default.json', 'r') as f:
    config = json.load(f)

exp = Experiment(config)
```

#### 方法

##### run()

執行完整模擬實驗。

```python
run() -> Tuple[Dict[str, List[float]], List[np.ndarray]]
```

**回傳：**
- `log`：包含時間序列資料的字典
- `frames`：溫度場快照列表

**範例：**
```python
log, frames = exp.run()

print(f"模擬時間：{log['t'][-1]:.2f}秒")
print(f"峰值溫度：{max(log['peak']):.2f}°C")
```

### Heat2D

實作帶對流冷卻的 2D 熱擴散物理模型。

#### 建構函數

```python
Heat2D(nx: int, ny: int, dx: float, dy: float, dt: float,
       alpha: float, h_base: float, rho_cp: float, t_amb: float)
```

**參數：**
- `nx`：x 方向網格點數
- `ny`：y 方向網格點數
- `dx`：x 方向網格間距 (m)
- `dy`：y 方向網格間距 (m)
- `dt`：時間步長 (s)
- `alpha`：熱擴散係數 (m²/s)
- `h_base`：基礎對流係數 (W/m²K)
- `rho_cp`：體積熱容量 (J/m³K)
- `t_amb`：環境溫度 (°C)

#### 方法

##### step()

以一個時間步長推進模擬。

```python
step(q: np.ndarray, fan_pwm: float) -> np.ndarray
```

**參數：**
- `q`：熱源陣列 (W/m³)
- `fan_pwm`：風扇 PWM 值 (0-1)

**回傳：**
- 溫度場陣列

**範例：**
```python
# 建立熱源
q = np.zeros((ny, nx))
q[ny//2, nx//2] = 1e6  # 中心熱源

# 步進模擬
T = model.step(q, fan_pwm=0.5)
```

### WorkloadField

產生時空熱源模式。

#### 建構函數

```python
WorkloadField(ny: int, nx: int, seed: int = 42)
```

**參數：**
- `ny`：y 方向網格點數
- `nx`：x 方向網格點數
- `seed`：重現性的隨機種子

#### 方法

##### qdot_at()

在給定時間產生熱源模式。

```python
qdot_at(t: float, traffic_level: float = 1.0) -> np.ndarray
```

**參數：**
- `t`：時間 (s)
- `traffic_level`：熱產生縮放因子

**回傳：**
- 熱源陣列 (W/m³)

**範例：**
```python
workload = WorkloadField(ny=64, nx=64)
q = workload.qdot_at(t=5.0, traffic_level=2.0)
```

### SensorArray

帶雜訊的虛擬溫度感測器。

#### 建構函數

```python
SensorArray(ny: int, nx: int, grid: int, noise_std: float, seed: int = 42)
```

**參數：**
- `ny`：y 方向網格點數
- `nx`：x 方向網格點數
- `grid`：每維度感測器數量
- `noise_std`：感測器雜訊標準差 (°C)
- `seed`：隨機種子

#### 方法

##### read()

從所有感測器讀取溫度。

```python
read(T: np.ndarray) -> np.ndarray
```

**參數：**
- `T`：溫度場陣列

**回傳：**
- 感測器讀數陣列

**範例：**
```python
sensors = SensorArray(ny=64, nx=64, grid=8, noise_std=0.5)
readings = sensors.read(T)
print(f"平均感測器讀數：{np.mean(readings):.2f}°C")
```

##### stats()

計算感測器讀數統計。

```python
stats(T: np.ndarray) -> Dict[str, float]
```

**參數：**
- `T`：溫度場陣列

**回傳：**
- 包含 'mean'、'std'、'min'、'max'、'p95' 統計的字典

**範例：**
```python
stats = sensors.stats(T)
print(f"峰值溫度：{stats['max']:.2f}°C")
print(f"第 95 百分位：{stats['p95']:.2f}°C")
```

### FanController

風扇轉速調節的 PID 控制器。

#### 建構函數

```python
FanController(target_peak: float, kp: float, ki: float, kd: float,
              pwm_rate_limit: float = 0.1)
```

**參數：**
- `target_peak`：目標峰值溫度 (°C)
- `kp`：比例增益
- `ki`：積分增益
- `kd`：微分增益
- `pwm_rate_limit`：每秒最大 PWM 變化

#### 方法

##### step()

基於目前溫度計算控制動作。

```python
step(peak_temp: float) -> float
```

**參數：**
- `peak_temp`：目前峰值溫度 (°C)

**回傳：**
- PWM 值 (0-1)

**範例：**
```python
controller = FanController(target_peak=75.0, kp=0.1, ki=0.01, kd=0.05)
pwm = controller.step(peak_temp=80.0)
print(f"風扇 PWM：{pwm:.3f}")
```

## 視覺化函數

### animate_temperature()

建立溫度演化的動畫 GIF。

```python
animate_temperature(frames: List[np.ndarray], log: Dict[str, List[float]],
                   out_gif_path: str = "outputs/thermal_dt_sim.gif",
                   fps: int = 20) -> str
```

**參數：**
- `frames`：溫度場快照列表
- `log`：帶時間序列資料的字典
- `out_gif_path`：輸出 GIF 檔案路徑
- `fps`：每秒幀數

**回傳：**
- 建立的 GIF 檔案路徑

**範例：**
```python
from twin.viz import animate_temperature

gif_path = animate_temperature(frames, log, fps=30)
print(f"動畫已儲存：{gif_path}")
```

### plot_summary()

建立模擬結果的摘要圖表。

```python
plot_summary(log: Dict[str, List[float]],
            out_plot_path: str = "outputs/summary_plots.png") -> str
```

**參數：**
- `log`：帶時間序列資料的字典
- `out_plot_path`：輸出圖表檔案路徑

**回傳：**
- 建立的圖表檔案路徑

**範例：**
```python
from twin.viz import plot_summary

plot_path = plot_summary(log)
print(f"摘要圖表已儲存：{plot_path}")
```

## 工具函數

### 配置載入

```python
import json

def load_config(config_path: str) -> Dict[str, Any]:
    """從 JSON 檔案載入配置。"""
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)

# 使用
config = load_config('configs/default.json')
```

### 日誌分析

```python
import numpy as np

def analyze_simulation(log: Dict[str, List[float]]) -> Dict[str, float]:
    """分析模擬結果。"""
    t = np.array(log['t'])
    peak = np.array(log['peak'])
    pwm = np.array(log['pwm'])

    return {
        'duration': t[-1] - t[0],
        'max_temp': np.max(peak),
        'avg_temp': np.mean(peak),
        'temp_std': np.std(peak),
        'avg_pwm': np.mean(pwm),
        'pwm_variation': np.std(pwm)
    }

# 使用
analysis = analyze_simulation(log)
print(f"最大溫度：{analysis['max_temp']:.2f}°C")
```

## 錯誤處理

所有類別包含全面的錯誤處理：

### ValueError
為無效參數值引發：
```python
# 無效網格維度
Heat2D(nx=-1, ny=64, ...)  # 引發 ValueError
```

### KeyError
為缺少配置鍵引發：
```python
# 缺少必要配置
Experiment({})  # 引發 KeyError
```

### OSError
為檔案系統錯誤引發：
```python
# 權限被拒
animate_temperature(frames, log, "/root/output.gif")  # 可能引發 OSError
```

## 型別提示

所有函數和方法包含全面的型別提示：

```python
from typing import Dict, List, Any, Tuple, Optional
import numpy as np

def process_data(data: Dict[str, List[float]],
                threshold: Optional[float] = None) -> Tuple[np.ndarray, Dict[str, float]]:
    # 函數實作
    pass
```

## 範例

### 完整模擬腳本

```python
#!/usr/bin/env python3
"""
完整熱傳遞數位雙生模擬範例。
"""

import json
from twin.experiment import Experiment
from twin.viz import animate_temperature, plot_summary

def main():
    # 載入配置
    with open('configs/default.json', 'r') as f:
        config = json.load(f)

    # 建立並執行實驗
    exp = Experiment(config)
    log, frames = exp.run()

    # 產生輸出
    animate_temperature(frames, log)
    plot_summary(log)

    # 列印摘要
    print("模擬完成！")
    print(f"持續時間：{log['t'][-1]:.2f} 秒")
    print(f"峰值溫度：{max(log['peak']):.2f}°C")
    print(f"平均 PWM：{sum(log['pwm'])/len(log['pwm']):.3f}")

if __name__ == "__main__":
    main()
```

### 自訂配置建構器

```python
from twin.experiment import Experiment
from twin.viz import animate_temperature

def create_custom_config(base_config: Dict[str, Any],
                        target_temp: float = 75.0,
                        grid_size: int = 64) -> Dict[str, Any]:
    """建立自訂配置。"""
    config = base_config.copy()

    # 更新網格
    config['grid']['nx'] = grid_size
    config['grid']['ny'] = grid_size

    # 更新控制
    config['control']['target_peak'] = target_temp

    return config

# 使用
base_config = load_config('configs/default.json')
custom_config = create_custom_config(base_config, target_temp=70.0, grid_size=128)

exp = Experiment(custom_config)
log, frames = exp.run()
animate_temperature(frames, log, "outputs/custom_simulation.gif")
```

## 效能考量

### 記憶體使用
- 網格尺寸直接影響記憶體消耗
- 大型動畫需要大量 RAM
- 對於記憶體受限系統考慮使用較小網格

### 運算時間
- 模擬時間隨網格尺寸和時間步長縮放
- PID 控制增加最小的運算負擔
- 視覺化通常是最耗時的步驟

### 優化提示
```python
# 快速模擬
config = {
    'grid': {'nx': 32, 'ny': 32},
    'sim': {'dt': 0.1},
    'sensors': {'grid': 4}
}

# 高準確度
config = {
    'grid': {'nx': 128, 'ny': 128},
    'sim': {'dt': 0.01},
    'sensors': {'grid': 16, 'noise_std': 0.1}
}
```

## 執行緒安全

模擬類別不是執行緒安全的。對於平行執行：

```python
import multiprocessing as mp

def run_simulation(config):
    exp = Experiment(config)
    return exp.run()

# 平行執行
configs = [config1, config2, config3]
with mp.Pool() as pool:
    results = pool.map(run_simulation, configs)
```

## 擴充性

### 自訂物理模型

```python
class CustomHeatModel:
    def __init__(self, config):
        self.config = config

    def step(self, q, fan_pwm):
        # 自訂物理實作
        return custom_heat_equation(q, fan_pwm, self.config)
```

### 自訂控制器

```python
class AdvancedController:
    def __init__(self, config):
        self.setpoint = config['target_peak']
        self.history = []

    def step(self, temperature):
        # 進階控制演算法
        self.history.append(temperature)
        return advanced_control_algorithm(temperature, self.history)
```

## 版本相容性

- **Python**：3.8+
- **NumPy**：1.20+
- **Matplotlib**：3.5+
- **Pillow**：與 Matplotlib 相容

## 另請參閱

- [安裝指南](INSTALLATION_TC.md)
- [使用指南](USAGE_TC.md)
- [配置指南](CONFIGURATION_TC.md)
- [貢獻指南](../CONTRIBUTING.md)