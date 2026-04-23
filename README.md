# th-monitor
为了确保你能顺利部署、运行并维护这个**泰铢换汇智能监控系统**，我为你编写了这份详尽的说明文档。





### 系统架构
项目采用模块化设计，确保各组件职责单一，易于扩展：
* **`core/fetcher.py`**: 数据引擎。支持多源回退机制，确保数据抓取永不掉线。
* **`core/strategy.py`**: 决策大脑。对比 USDT 支付、USDT 换现、银行直刷三种路径。
* **`utils/notifier.py`**: 预警中心。当汇率达标且优于银行时，通过 SMTP 发送邮件。
* **`utils/logger.py`**: 持久化中心。将历史数据保存为 CSV，便于后期回溯分析。
* **`config/`**: 配置中心。通过 YAML 和 .env 分离业务参数与敏感信息。

---

### 安装与配置

#### 第一步：克隆项目与环境准备
确保服务器已安装 Python 3.8+，执行以下命令：
```bash
pip install requests PyYAML python-dotenv
```

#### 敏感信息配置 (`.env`)
在项目根目录创建 `.env` 文件，填入你的邮件授权码（以 QQ 邮箱为例）：
```env
AUTH_CODE=abcd1234efgh5678  # 邮箱设置中开启SMTP获取的授权码
SENDER_EMAIL=your_name@qq.com
RECEIVER_EMAIL=your_name@qq.com
```

#### 第三步：业务逻辑配置 (`config/config.yaml`)
根据实际的市场摩擦成本调整费率：
```yaml
monitor:
  check_interval: 300    # 建议5分钟抓取一次
  target_rate: 4.75      # 你的心理预期汇率

strategy:
  p2p_buy_fee: 1.012     # 人民币买USDT的综合成本（含溢价）
  p2p_sell_fee: 0.990    # 泰铢端USDT换现的到手率
  bank_fee: 1.015        # 银行卡直刷的综合损耗（汇率差+手续费）

api:
  okx_url: "https://okx.cab"
  fiat_url: "https://open.er-api.com/v6/latest/USD"
```

---

### 运行说明

#### 调试运行
```bash
python main.py
```
终端将显示实时看板，展示当前所有路径的即时汇率及决策建议。

#### 生产环境持久化运行
使用 `nohup` 挂载后台，程序关闭窗口也不会停止：
```bash
nohup python3 main.py > logs/output.log 2>&1 &
```


### 常见问题处理
* **KeyError**: 检查 `config.yaml` 缩进是否正确，确保所有键名与代码一致。
* **SMTP Authentication Error**: 检查 `.env` 中的授权码是否过期，或邮箱是否开启了 SMTP 服务。
* **Rate Limited**: 如果收到 API 429 报错，请调大 `check_interval` 间隔。


### 免责声明
本系统仅提供实时汇率监控与计算参考。实际换汇过程中请务必注意 P2P 交易资金安全，避免在不合规的平台操作。