# ⚙️ PID Loop Simulator

基于 Python + Streamlit 的互动式 PID 控制器仿真工具，灵感来源于 Excel PID Loop Simulator。

## 功能特色

- 🎛️ 支持 P / PI / PID 三种控制模式
- 📈 FOPDT（一阶纯滞后）过程模型
- 🔢 阶跃、斜坡、S形三种设定值曲线
- 📊 实时显示 SP、PV、MV、误差曲线
- 📉 自动计算 IAE、超调量、调节时间等性能指标
- 🔊 可模拟测量噪声
- 📚 **「教学与基础」标签页**：闭环概念、P/I/D 直觉、FOPDT 参数、指标解读、动手实验建议与公式
- 🌐 界面中英混排（术语英文标注）

## 测试

```bash
pip install -r requirements.txt
pytest tests/ -q
```

## 本地运行

```bash
cd pid-loop-simulator

# （推荐）虚拟环境：没有 .venv 时先执行
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -r requirements.txt
streamlit run pid_simulator.py
```

若提示 `no such file or directory: .venv/bin/activate`，说明**当前目录不对**或**尚未创建 venv**：请先 `cd` 到本项目根目录（与 `pid_simulator.py` 同级），再执行 `python3 -m venv .venv`。

浏览器自动打开 `http://localhost:8501`

界面为**浅色主题**（`/.streamlit/config.toml`），与 [nice-ai.dev](https://nice-ai.dev) / 化工门户阅读风格一致：白底、`#2563eb` 强调色、正文深灰。

---

## 部署到网站（三种方案）

### 方案 A：Streamlit Community Cloud（免费，最简单）✅ 推荐

1. 将本项目推送到 GitHub：
   ```bash
   git init
   git add .
   git commit -m "PID Simulator"
   git remote add origin https://github.com/你的用户名/pid-simulator.git
   git push -u origin main
   ```
2. 前往 [share.streamlit.io](https://share.streamlit.io)，用 GitHub 登录
3. 点击 **"New app"** → 选择仓库 → 主文件填 `pid_simulator.py`
4. 点击 **Deploy** → 几分钟后获得公开 URL（如 `https://yourapp.streamlit.app`）
5. 将该 URL 嵌入到你的网站中（iframe 或直接链接）

#### 嵌入到现有网页（iframe 方式）
```html
<iframe
  src="https://yourapp.streamlit.app/?embed=true"
  width="100%"
  height="900"
  style="border:none; border-radius:12px;"
></iframe>
```

---

### 方案 B：Railway（免费额度，支持自定义域名）

1. 前往 [railway.app](https://railway.app) 注册
2. 新建项目 → "Deploy from GitHub repo"
3. 在项目设置中添加启动命令：
   ```
   streamlit run pid_simulator.py --server.port $PORT --server.address 0.0.0.0
   ```
4. 绑定自己的域名（Settings → Domains）

---

### 方案 C：Docker 自托管

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY pid_simulator.py .
EXPOSE 8501
CMD ["streamlit", "run", "pid_simulator.py", "--server.address=0.0.0.0"]
```

```bash
docker build -t pid-simulator .
docker run -p 8501:8501 pid-simulator
```

---

## 目录结构

```
pid_simulator/
├── pid_simulator.py    # 主程序
├── requirements.txt    # Python 依赖
└── README.md           # 本文件
```

## PID 控制公式

$$MV(t) = K_c \left[ e(t) + \frac{1}{T_i}\int e\,dt + T_d\frac{de}{dt} \right]$$

过程模型（FOPDT）：

$$\frac{dPV}{dt} = \frac{K_p \cdot MV(t-\theta) - PV(t)}{\tau}$$

| 参数 | 含义 |
|------|------|
| Kc | 控制器增益 |
| Ti | 积分时间（秒）|
| Td | 微分时间（秒）|
| Kp | 过程增益 |
| τ (Lag) | 时间常数（秒）|
| θ (Delay) | 纯滞后时间（秒）|
