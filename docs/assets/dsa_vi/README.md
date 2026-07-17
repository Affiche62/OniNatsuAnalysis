# 鬼夏纳财 (OniNatsuAnalysis) — Brand Assets

## 设计方向

**K线狐面 (K-line Fox)** — 将阳线蜡烛柱变形为玩味的狐面/鬼面剪影（呼应鬼冢夏美角色气质），眼部和微笑雕在蜡烛体内，AI 电路点连接趋势线，暗色渐变背景。融合「lovelive × 金融量化 × AI」三重主题。

## 文件清单

| 文件 | 类型 | 尺寸 | 用途 |
|------|------|------|------|
| `icon.svg` | SVG | 256×256 | 主要图标源文件 |
| `logo-light.svg` | SVG | 640×120 | 亮色背景用横版 Logo |
| `logo-dark.svg` | SVG | 640×120 | 暗色背景用横版 Logo |
| `favicon.ico` | ICO | 16+32+48 | 浏览器标签页图标 |
| `icon_16.png` | PNG | 16×16 | 小型 favicon 后备 |
| `icon_32.png` | PNG | 32×32 | 标准 favicon |
| `icon_48.png` | PNG | 48×48 | Windows 任务栏 |
| `icon_64.png` | PNG | 64×64 | Web 组件内嵌 |
| `icon_128.png` | PNG | 128×128 | 中等显示 |
| `icon_180.png` | PNG | 180×180 | Apple Touch Icon |
| `icon_256.png` | PNG | 256×256 | 高分辨率 |
| `icon_512.png` | PNG | 512×512 | PWA / 安装图标 |

## Web 集成

- `apps/dsa-web/public/brand/` — 前端构建时自动复制到 `static/brand/`
- `BrandMark.tsx` — React 组件，用于侧边栏和登录页
- `index.html` — `<link rel="icon">` 引用

## 调色板

| 色值 | 用途 |
|------|------|
| `#22d3a0` / `#0ea87a` | 阳线主体（看涨绿） |
| `#f87171` | 上影线/狐耳（警示红） |
| `#38bdf8` / `#818cf8` | AI 电路/神经网络（科技蓝紫渐变） |
| `#0a1628` / `#1a2744` | 深色背景 |

## 作者

张一杨 — 2026
