<a id="streaming---java"></a>
# 流式响应 — Java / Kotlin / Scala

<!-- 已补充任务阅读指引。 -->

## 使用指引

用于处理事件、文本增量和最终消息。先区分内容块与停止原因，异常或取消时关闭流，保留完整响应及用量；工具输入增量仍须在执行前校验，不把半截数据当作完整结果。

详细参数、字段和代码见下文，示例不代表已在本机执行。


## Streaming

```java
import com.anthropic.core.http.StreamResponse;
import com.anthropic.models.messages.RawMessageStreamEvent;

MessageCreateParams params = MessageCreateParams.builder()
    .model("claude-opus-5-5")
    .maxTokens(64000L)
    .addUserMessage("Write a haiku")
    .build();

try (StreamResponse<RawMessageStreamEvent> streamResponse = client.messages().createStreaming(params)) {
    streamResponse.stream()
        .flatMap(event -> event.contentBlockDelta().stream())
        .flatMap(deltaEvent -> deltaEvent.delta().text().stream())
        .forEach(textDelta -> System.out.print(textDelta.text()));
}
```

---

