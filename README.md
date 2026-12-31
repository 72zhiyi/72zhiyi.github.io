# ZHIYI XIAO 的博客

网址：<https://72zhiyi.github.io/>。用 [Hugo](https://gohugo.io/) 和 [PaperMod](https://github.com/adityatelange/hugo-PaperMod) 搭建。
把改动推送到 `main` 分支后，GitHub 会自动构建并发布，进度可以在仓库的 Actions 页面查看。

## 日常使用

先安装 Git 和 Hugo **0.160.1 extended** 版（[下载页](https://github.com/gohugoio/hugo/releases/tag/v0.160.1)），然后：

```shell
git clone https://github.com/72zhiyi/72zhiyi.github.io.git
cd 72zhiyi.github.io
hugo server          # 本地预览，打开 http://localhost:1313
```

`hugo server` 只用来预览。不用提交 `public/` 文件夹，正式版本由 GitHub 生成。

### 更换首页照片

把照片放到 `static/images/`，然后修改 `layouts/index.html` 里的图片路径和 `alt` 描述。首页使用的是占位图，替换前请确认照片不包含不想公开的位置信息。

### 写文章

```shell
hugo new posts/my-post.md
```

打开 `content/posts/my-post.md`，改标题，在第二个 `---` 下面写正文。还没写完又想先提交，就在开头那段里加一行 `draft: true`。

### 发便利贴

```shell
hugo new micro/2026-05-01.md
```

直接在第二个 `---` 下面写内容，不需要标题。文件名不重复就行。想显示发布地点时，在上面的 `location` 引号中填写省或州；留空则不显示。地点需要手动填写，不会自动读取 IP 地址。

### 给「过来书店」加照片

> **不要把手机原图直接放进仓库。** 原图常带有拍摄地点，而仓库是公开的，删除后仍能从历史记录里找到。请一律用下面的脚本，它会清除这些信息。

```shell
pip install pillow pillow-heif          # 只需要装一次，要先有 Python
python scripts/add_photos.py 照片或文件夹
```

处理好的照片在 `content/gallery/photos/`。文件名就是图注：`2026-05-01-晒太阳.jpg` 显示为「2026-05-01 晒太阳」，想改图注就改文件名。照片按日期从新到旧排列。

有了真照片后，把 `占位图-1.png` 到 `占位图-3.png` 删掉。

### 发布

```shell
git add .
git commit -m "写了一篇新文章"
git push
```

## 第一次上线（只做一次）

合并重建源码的 PR 时：

1. 打开仓库 Settings → Pages，把 Source 改成 **GitHub Actions**。
2. 马上合并 PR。
3. 到 Actions 页面确认运行成功，再打开网站检查。如果运行失败，修好后点 Re-run jobs。

## 开通留言（只做一次）

留言用 [Twikoo](https://twikoo.js.org/)，数据存在 Zhiyi 自己的 Cloudflare 账号里。开通之前，留言页显示「留言功能即将开放」。

需要 Node.js 和一个 Cloudflare 账号。在**博客文件夹之外**、用 Git Bash 或 macOS/Linux 终端运行：

```shell
git clone https://github.com/twikoojs/twikoo-cloudflare.git
cd twikoo-cloudflare
git checkout 64c0048671e1a483d6a056968f08f08407b5bf8a
npm ci

# 免费版有体积限制，清空几个用不上的包
echo "" > node_modules/jsdom/lib/api.js
echo "" > node_modules/tencentcloud-sdk-nodejs/tencentcloud/index.js
echo "" > node_modules/nodemailer/lib/nodemailer.js

npx wrangler login
npx wrangler d1 create twikoo
```

编辑 `wrangler.toml`：

- 把 `database_id` 换成上一条命令输出的值。
- 删除 `[[r2_buckets]]` 和 `[vars]` 两段。它们用于留言传图，这里不开通。

然后继续：

```shell
npx wrangler d1 execute twikoo --remote --file=./schema.sql
npx wrangler deploy --minify
```

最后：

1. 把输出的 `https://twikoo-cloudflare.xxx.workers.dev` 填到 `hugo.toml` 的 `envId`，提交并推送。
2. 网站更新后**立刻**打开留言页，点留言框旁的齿轮图标，设置管理员密码。密码由第一个打开设置的人决定，不要拖。
3. 在管理面板里调整这几项：
   - `SITE_URL`：填博客网址。
   - `REQUIRED_FIELDS`：默认要求填昵称和邮箱，改成 `nick` 就只需要昵称。
   - `SHOW_IMAGE`：填 `false`，隐藏用不了的传图按钮。
   - 想先审核再显示留言，就开启人工审核（`AKISMET_KEY` 填 `MANUAL_REVIEW`）。

`workers.dev` 在国内可能打不开。如果朋友反映看不到留言，就需要买一个域名绑定到这个 Worker，再更新 `envId`，已有留言不受影响。

## 维护备注

- PaperMod 直接放在 `themes/PaperMod/`，版本是提交 `2ede2cdb9cdbfffdf2419a40d238bc80dd87c227`。不要改里面的文件，自定义内容放在根目录的 `layouts/` 和 `assets/`。
- 升级 Hugo 时，同时修改 `.github/workflows/deploy.yml` 里的版本号和校验值。
- `assets/js/twikoo-1.6.44.min.js` 要和 Worker 里的 `twikoo-func` 版本保持一致。
