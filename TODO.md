## **1. Function Comment / Docstring**

建议将目前简单的 Docstring 替换为以下版本。采用 Google-style Docstring，保留英文描述，方便后续 ASAP Global Function 的维护及审计。

```
"""Creates and configures an ASAP-compatible logger with sourceline number support.Log messages are routed to the ASAP Stream through fs.output()instead of the standard Python logging output streams.Args:    level (int, optional):        Minimum logging level. Defaults to logging.INFO.    formatter_string (str, optional):        Log output format, including timestamp, logger name,        logging level, source line number, and message.    name (str, optional):        Logger name. Defaults to "asap_waterfall".Returns:    logging.Logger:        Configured logger with an ASAP-compatible output handler.Features:    - Supports standard Python logging levels.    - Routes log messages directly to the ASAP Stream.    - Supports automatic and manually assigned source line numbers.    - Displays "N/A" when the source line number is unavailable.    - Removes existing handlers to prevent duplicate log messages.    - Disables propagation to the root logger.Notes:    - IronPython may report line number 1 for top-level scripts.    - Automatic line numbers depend on runtime tracing support.    - Source line numbers can be manually assigned using      extra={"source_line": line_number}.Example:    logger = gf.Logger(level=logging.DEBUG)    _info = logger.info    _debug = logger.debug    _warn = logger.warning    _info("Monthly processing started")    _debug("Calculating asset balance")    _warn("Missing asset information", extra={"source_line": 125})"""
```

## **2. 优化代码内部的 Inline Comments**

你现有的代码逻辑不需要修改，建议将各部分的注释统一为以下风格：

```
# Resolve manually assigned or runtime source line number
```

```
# Fall back to N/A when runtime line number is unreliable
```

```
# Route formatted log message to the ASAP Stream
```

```
# Initialize and configure the named logger
```

```
# Remove existing handlers to prevent duplicate log output
```

```
# Create and configure the ASAP-specific logging handler
```

```
# Configure log format and timestamp format
```

```
# Register the configured handler
```

```
# Return the configured logger instance
```

## **3. Git Commit Message**

**推荐完整版：**

**Commit Message**

&#x20;Copy

feat(logger): enhance ASAP Stream logging with source line support

- Route log output through fs.output() using a custom logging handler.
- Support automatic and manually assigned source line numbers.
- Display N/A when runtime line information is unreliable.
- Support configurable logging levels, formats, and logger names.
- Remove existing handlers to prevent duplicate log output.
- Disable root logger propagation to isolate ASAP logging.
- Document IronPython runtime limitations and usage examples.



**简洁版（适合 ASAP Global Function Change History）：**

```
Enhance Logger with ASAP Stream output, source line support,
configurable formatting, and duplicate handler prevention.
```

**Conventional Commit 单行版：**

```
feat(logger): support ASAP Stream output and source line numbers
```

## **4. Version History**

如果还保留原来 Global Function 顶部的版本更新记录，可以增加：

```
"""Purpose:    Provides centralized logging functionality for ASAP scripts.Version History:    2026-12-10:        - Replaced StreamHandler with ASAP-specific handler.        - Integrated fs.output() for ASAP Stream compatibility.        - Added automatic and manual source line support.        - Added fallback for unavailable runtime line numbers.        - Prevented duplicate handlers and root logger propagation."""
```

本次文档说明完全基于你截图中的最新版本，尤其是你已经将 `print()` 替换为 `fs.output()` 的实现。同时，没有将自动获取顶层代码行号描述为已解决的功能，因为目前 IronPython 的这一运行时限制仍然存在。
