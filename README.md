# ANN-News-Filter
A simple handwritten program that filters Anime News Network (ANN) news using Kimi K3.2 Flash and pushes matched results to ServerChan. Edit `prompt.txt` to customize your interests.

一个手写的简单程序，通过 Kimi K3.2 Flash 筛选 ANN 首页上的新闻，并把匹配到的结果推送到 ServerChan（Server 酱）。你可以根据自己的兴趣修改 `prompt.txt` 里的提示词。

## 推送流程
ANN 首页
↓
抓取近三天的新闻
↓
保存为 ANN_news_data.json
↓
Kimi API 分析新闻（Low 思考强度）
↓
根据 prompt.txt 判断新闻是否值得关注
↓
保存筛选结果
↓
Server酱推送重要新闻

## 文件说明
`ANN_first_page_catch.py`
负责从 ANN 首页抓取新闻链接、日期、标题和正文，并保存到 ANN_news_data.json。
网络超时、HTTP 429 和 5xx 错误最多尝试五次；单篇新闻缺少有效链接、日期、标题或正文时跳过。如果没有抓取到有效新闻，程序会退出并保留原有数据文件。

`Deepseek_API_call.py`
读取新闻数据，调用 Kimi K3.2 Flash 对每条新闻进行分析，以 JSON 格式输出筛选结果并保存到 `API_data.json`。沿用原有脚本文件名以兼容运行命令。

`Server_message_send.py`
读取 Kimi 的分析结果，将被标记为重要的新闻整理后，通过 Server酱推送。

`prompt.txt`
Kimi 使用的提示词。
可以直接修改这里的内容，使新闻筛选标准符合自己的兴趣。

`requirements.txt`
项目运行所需要的 Python 第三方库。

`.github/workflows/anime_news.yml`
GitHub Actions 工作流，用于定时自动运行程序。

## 环境要求
Python 3.13。安装依赖：

```bash
pip install -r requirements.txt
```

同时需要准备：
1. Kimi API Key（[Moonshot 开放平台](https://platform.moonshot.cn/)）
2. Server酱 SendKey
3. 可以正常访问 Anime News Network 的网络环境

在 Windows PowerShell 中可为当前终端配置环境变量（将示例值换成自己的密钥）：

```powershell
$env:KIMI_API_KEY = 'your-kimi-api-key'
$env:SERVER_KEY = 'your-serverchan-url'
```

## 自定义新闻筛选
项目的筛选规则主要写在 prompt.txt 中。

你可以根据自己的兴趣修改提示词，例如指定：

- 喜欢的动画作品
- 喜欢的声优
- 喜欢的制作公司
- 对哪些类型的新闻更感兴趣
- 哪些新闻应该忽略

程序本身不固定新闻筛选标准，主要由 prompt.txt 决定。

## 运行方式
按照以下顺序运行：

```bash
python ANN_first_page_catch.py
python Deepseek_API_call.py
python Server_message_send.py
```

三个程序分别完成：
抓取新闻 → AI 筛选 → 推送结果

## GitHub Actions
项目包含 GitHub Actions 工作流，可以让程序在云端按照设定的时间自动运行。因此不需要每天手动打开电脑运行 Python。

使用 GitHub Actions 时，在仓库的 Settings → Secrets and variables → Actions 中配置以下 Repository secrets：

- `KIMI_API_KEY`：Kimi API 密钥。
- `SERVER_KEY`：Server 酱推送 URL。

首次配置完成后，可进入 Actions → Anime News Agent → Run workflow 手动运行一次，检查抓取、筛选和推送是否成功。

具体运行时间可以在 `.github/workflows/anime_news.yml` 中修改。

## 已知限制
这是一个个人学习项目，因此仍然存在一些限制：

- 新闻抓取依赖 ANN 首页的网页结构，因此 ANN 修改网页结构后，爬虫可能失效
- 新闻日期按照 ANN 页面提供的数据进行处理
- Kimi 的筛选结果依赖提示词和模型判断，不同轮次可能存在差异
- 每条新闻都需要调用一次 API，因此新闻数量增加后 API 使用量也会增加
- 网络环境可能影响 ANN 的访问
- 项目面向个人使用，采用串行 API 请求；单次筛选耗时取决于新闻数量和模型响应速度
