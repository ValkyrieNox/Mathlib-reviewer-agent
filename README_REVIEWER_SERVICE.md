# Mathlib Reviewer Service Usage

这份文档是给直接使用 reviewer service 的同学看的。

目标很简单：

1. 服务端同学启动 reviewer service，给你一个 URL
2. 你把一份 `.lean` 文件或者一段 Lean 代码发给这个 service
3. client 会把 reviewer 的输出写到你自己指定的文件夹

## 一、你会拿到什么

你会拿到一个 service URL，例如：

```text
http://10.0.0.12:8000
```

只要这个 URL 能访问，你就可以调 reviewer。

## 二、你本地需要什么

你本地只需要：

1. Python 3
2. `requests`
3. 这份 client 脚本：

- [use_reviewer_service.py](/volume/rhxie/tongwen-research/mathlib-review-agent/scripts/use_reviewer_service.py)

如果没有 `requests`：

```bash
python3 -m pip install requests
```

## 三、支持的两种输入方式

### 方式 1：提交一份 `.lean` 文件

```bash
python3 scripts/use_reviewer_service.py \
  --service-url http://10.0.0.12:8000 \
  review-file \
  --code-file /path/to/MyFile.lean \
  --output-dir /path/to/my_review_output
```

如果你想显式指定 reviewer 看到的文件名：

```bash
python3 scripts/use_reviewer_service.py \
  --service-url http://10.0.0.12:8000 \
  review-file \
  --code-file /path/to/MyFile.lean \
  --file-path Mathlib/MyArea/MyFile.lean \
  --output-dir /path/to/my_review_output
```

### 方式 2：直接提交一段 Lean 代码

```bash
python3 scripts/use_reviewer_service.py \
  --service-url http://10.0.0.12:8000 \
  review-code \
  --code 'theorem Foo : True := by simp' \
  --file-path Scratch.lean \
  --output-dir /path/to/my_review_output
```

## 四、结果会写到哪里

所有结果都会写到你指定的 `--output-dir`。

里面至少会有这三个文件：

1. `review.json`
   完整结构化结果
2. `review.md`
   较完整的 markdown 结果
3. `comment.md`
   更像 reviewer comment 的精简输出

## 五、最推荐的用法

如果你是本地有一份 Lean 文件要检查，最推荐：

```bash
python3 scripts/use_reviewer_service.py \
  --service-url http://10.0.0.12:8000 \
  review-file \
  --code-file /path/to/MyFile.lean \
  --output-dir /path/to/my_review_output
```

如果你只是想快速试一小段 Lean 代码，最推荐：

```bash
python3 scripts/use_reviewer_service.py \
  --service-url http://10.0.0.12:8000 \
  review-code \
  --code 'theorem Foo : True := by simp' \
  --output-dir /path/to/my_review_output
```

## 六、服务端同学怎么启动

服务端同学在 reviewer 仓库里运行：

```bash
cd /volume/rhxie/tongwen-research/mathlib-review-agent
PYTHONPATH=src python3 scripts/run_reviewer_service.py serve --host 0.0.0.0 --port 8000
```

这样同一网络里能访问这台机器 `8000` 端口的人就可以用。

## 七、现在可用的 HTTP 接口

服务端当前支持：

1. `GET /healthz`
2. `GET /v1/meta`
3. `POST /v1/review/pr-paths`
4. `POST /v1/review/pr-files`
5. `POST /v1/review/code`
6. `POST /v1/review/code-file`

但对普通同学来说，**最简单的还是直接用 client 脚本**，因为它已经帮你把输出写到本地目录里了。

## 八、补充说明

1. `review-file` 是把你的 `.lean` 文件内容上传给 service，不要求你能访问服务端机器上的文件系统。
2. `review-code` 是直接传一段字符串。
3. `comment.md` 适合直接看 reviewer comments。
4. `review.json` 适合程序化处理。
