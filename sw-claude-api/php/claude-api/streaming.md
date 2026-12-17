<a id="streaming---php"></a>
# 流式响应 — PHP

<!-- 已补充任务阅读指引。 -->

## 使用指引

用于处理事件、文本增量和最终消息。先区分内容块与停止原因，异常或取消时关闭流，保留完整响应及用量；工具输入增量仍须在执行前校验，不把半截数据当作完整结果。

详细参数、字段和代码见下文，示例不代表已在本机执行。


## Streaming

> **Requires SDK v0.5.0+.** v0.4.0 and earlier used a single `$params` array; calling with named parameters throws `Unknown named parameter $model`. Upgrade: `composer require "anthropic-ai/sdk"`

```php
use Anthropic\Messages\RawContentBlockDeltaEvent;
use Anthropic\Messages\TextDelta;

$stream = $client->messages->createStream(
    model: 'claude-opus-5-5',
    maxTokens: 64000,
    messages: [
        ['role' => 'user', 'content' => 'Write a haiku'],
    ],
);

foreach ($stream as $event) {
    if ($event instanceof RawContentBlockDeltaEvent && $event->delta instanceof TextDelta) {
        echo $event->delta->text;
    }
}
```

### Tool input and final usage

Tool input arrives as JSON fragments in `$event->delta->partialJSON` (`JSON` in capitals; any other spelling throws), and can't be parsed until its block ends. Usage in `RawMessageDeltaEvent` is a running total, so read the last value and don't add them up. `MessageAccumulator` does both for you, and `$message->content` then holds parsed input:

```php
use Anthropic\Lib\Streaming\MessageAccumulator;
use Anthropic\Messages\InputJSONDelta;
use Anthropic\Messages\RawContentBlockDeltaEvent;
use Anthropic\Messages\RawContentBlockStartEvent;
use Anthropic\Messages\RawContentBlockStopEvent;
use Anthropic\Messages\ToolUseBlock;

$stream = $client->messages->createStream(
    model: 'claude-opus-5-5',
    maxTokens: 64000,
    tools: $tools,
    messages: [['role' => 'user', 'content' => 'Check the stock level of item A-100']],
);

$accumulator = MessageAccumulator::forMessages();  // for ->beta->messages: forBetaMessages(), and import the Beta-prefixed versions of these classes from Anthropic\Beta\Messages
$json = [];
foreach ($stream as $event) {
    $accumulator->accumulate($event);
    if ($event instanceof RawContentBlockStartEvent && $event->contentBlock instanceof ToolUseBlock) {
        $json[$event->index] = '';
    } elseif ($event instanceof RawContentBlockDeltaEvent && $event->delta instanceof InputJSONDelta && isset($json[$event->index])) {
        $json[$event->index] .= $event->delta->partialJSON;
    } elseif ($event instanceof RawContentBlockStopEvent && isset($json[$event->index])) {
        print_r(json_decode($json[$event->index], true));  // the block is complete
    }
}

$message = $accumulator->message();
echo $message->usage->outputTokens, "\n";
```

---

