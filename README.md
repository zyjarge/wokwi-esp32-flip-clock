# ESP32 + ILI9341 电子翻页时钟（Wokwi，横屏 + 天气）

在 [Wokwi](https://wokwi.com/) 的 ESP32 模拟器里运行的电子翻页时钟（split-flap clock）：
ESP32 DevKit v1 + ILI9341 2.4" SPI TFT 屏幕（横屏 320×240），WiFi 连接 `Wokwi-GUEST`，
NTP 自动校时（东八区），并通过 Open-Meteo 免费 API 显示实时天气（图标 / 温度 / 湿度）。

![运行效果](screenshot.png)

## 功能

- 横屏 320×240 布局：左侧四张卡片显示 `HH:MM`，右侧天气面板（天气图标、温度、湿度），下方日期与状态
- 翻页动画：卡片分上下两半，旧上半页向下压扁落下、新下半页向下展开，带亮度渐变；冒号每秒闪烁
- 开机先显示 `00:00`，随后逐张翻页到当前时间；之后每分钟自动翻页
- 天气：`http://api.open-meteo.com/v1/forecast?current=temperature_2m,relative_humidity_2m,weather_code&timezone=Asia%2FShanghai`
  （无需 API Key），每 10 分钟刷新，失败 30 秒后重试；底部一行显示天气状况与更新时间
- WiFi / NTP：WiFi 掉线或连接失败会自动重试（指定信道 6 跳过扫描）；NTP 未同步时每 60 秒重新发起，同步后每 30 分钟重新校时一次
- 两个按键手动调时：`H`（D32）+1 小时，`M`（D33）+1 分钟（秒归零）；手动调整后不再被 NTP 覆盖，右上角状态显示 `NTP synced (manual)`
- 自带极简 ILI9341 驱动（硬件 SPI，HSPI，不依赖 TFT_eSPI / Adafruit_ILI9341）；
  文字用 Adafruit_GFX 的 FreeSans 字体，大数字用自制的 4-bit alpha 点阵（`DIGIT_ALPHA`）

## 接线（见 `diagram.json`）

| ESP32 | ILI9341 |
|---|---|
| 3V3 | VCC、LED |
| GND | GND |
| D15 | CS |
| D2 | D/C |
| D4 | RST |
| D14 | SCK |
| D13 | MOSI |
| D12 | MISO |

按键：`H` 接 D32 到 GND，`M` 接 D33 到 GND。
LCD 元件在 `diagram.json` 中设置了 `"rotate": 90`，让屏幕在画布上呈横向摆放；驱动里用 MADCTL(0x28) 输出横屏画面。

## 在 Wokwi 中运行

1. 打开 Wokwi，新建 ESP32 项目
2. 在 Library Manager 添加 `Adafruit GFX Library`（即 `libraries.txt` 的内容；`Adafruit ILI9341` 不需要）
3. 把 `sketch.ino` 的全部内容粘贴到项目的 `sketch.ino`
4. 把 `diagram.json` 粘贴到项目的 `diagram.json`
5. 点 **Start the simulation**

> Wokwi 的 SAVE 需要登录，未登录时项目不会保存到账号；本仓库的 `sketch.ino` 与 `diagram.json` 是完整可用的。
> 天气与 NTP 需要 Wokwi 的互联网网关（`Wokwi-GUEST`）可用；如果模拟器里 WiFi 连不上，串口会打印
> `[WiFi] failed, retry...`，恢复后会自动连上，天气显示 `Weather: --` 表示尚未拿到数据。

## 配置

| 常量 | 位置 | 说明 |
|---|---|---|
| `WIFI_SSID` / `WIFI_PASS` | `sketch.ino` | Wokwi 内置 WiFi：`Wokwi-GUEST` / 空密码 |
| `TZ_OFFSET_SECONDS` | `sketch.ino` | 时区偏移，默认东八区 `8*3600` |
| `WEATHER_LAT` / `WEATHER_LON` | `sketch.ino` | 天气坐标，默认北京 |
| `WX_PERIOD_MS` / `WX_RETRY_MS` | `sketch.ino` | 天气刷新周期（10 分钟）/ 失败重试间隔（30 秒） |

## 文件

| 文件 | 说明 |
|---|---|
| `sketch.ino` | 完整 Arduino 代码（含数字点阵数据），直接贴进 Wokwi 即可 |
| `diagram.json` | 接线图（ESP32 + ILI9341 横放 + 2 个按键 + 标签） |
| `libraries.txt` | Wokwi 库列表（Adafruit GFX Library） |
| `digits_body.h` | 大数字 0–9 的 4-bit alpha 点阵数据（由生成脚本产出后合并进 `sketch.ino`） |
| `tools/gen_digits.py` | 从 DejaVuSans-Bold 生成 50×76 数字点阵的脚本 |
| `digits_preview.png` | 数字点阵预览图 |
| `screenshot.png` | 模拟运行效果截图 |

## 说明

- 源文件 `sketch.ino` 是自包含的：大数字点阵直接以 `DIGIT_ALPHA` 数组定义在文件里，因此 Wokwi 不需要额外上传头文件。
- `tools/gen_digits.py` 依赖 Pillow 与系统里的 `DejaVuSans-Bold.ttf`，用于重新生成字形；修改字形后需要把新数据替换进 `sketch.ino` 的 `DIGIT_ALPHA`。
- Wokwi 模拟器若跑不满 100% 速度，时钟会比真实时间慢；代码中每 30 秒重新发起一次 SNTP 查询来补偿。
- 时区常量 `TZ_OFFSET_SECONDS` 默认为东八区（+8h），可按需修改。
