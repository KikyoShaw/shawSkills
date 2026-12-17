<a id="token-counting"></a>
# Token 计数

使用 `count_tokens` 端点（`POST /v1/messages/count_tokens`）获得 Claude 的准确 token 数。计数与模型有关，必须传入实际推理使用的相同模型 ID。

不要用 `tiktoken`、`gpt-tokenizer` 等其他模型的分词器估算 Claude。按本文件快照，`tiktoken` 在常见文本上约低估 15–20%，代码和非英语输入的偏差可能更大；具体差异应由对应模型的计数接口确定。

<a id="count-a-file-or-string"></a>
## 统计文件或字符串

```python
from anthropic import Anthropic

client = Anthropic()
resp = client.messages.count_tokens(
    model="claude-opus-5-5",
    messages=[{"role": "user", "content": open("CLAUDE.md").read()}],
)
print(resp.input_tokens)
```

TypeScript 使用 `await client.messages.countTokens({model, messages})`，读取 `.input_tokens`；其他 SDK 见 `{lang}/claude-api/README.md`。

<a id="cli"></a>
## CLI

```sh
ant messages count-tokens --model claude-opus-5-5 \
  --message '{role: user, content: "@./CLAUDE.md"}' \
  --transform input_tokens -r
```

<a id="diffing-a-file-across-two-versions"></a>
## 比较文件两个版本的差值

此端点无状态，分别计数后相减。

```python
from anthropic import Anthropic
import subprocess

client = Anthropic()
def count(text: str) -> int:
    return client.messages.count_tokens(
        model="claude-opus-5-5",
        messages=[{"role": "user", "content": text}],
    ).input_tokens

before = subprocess.check_output(["git", "show", "HEAD:CLAUDE.md"], text=True)
after = open("CLAUDE.md").read()
print(count(after) - count(before))
```

完整官方文档见 `shared/live-sources.md` 的 Token Counting 条目。
