# AI Code Review Report

## Summary

| Metric | Value |
|--------|-------|
| Files reviewed | 13 |
| Issues found | 60 |
| Critical | 0 |
| High | 3 |
| Medium | 15 |
| Low | 42 |
| Tokens | 125,431 |
| Cost | $0.0215 |

### By Dimension

| Dimension | Issues |
|-----------|--------|
| 🐛 bugs | 8 |
| 🔒 security | 5 |
| 🎨 style | 32 |
| ⚡ performance | 15 |

### Per-File Dimension Summary

**... project\ai-code-reviewer\ai_review\__init__.py**

- 🐛 **bugs**: 该代码仅包含模块文档字符串和版本号定义，没有逻辑错误、边界情况或正确性问题。
- 🔒 **security**: 该文件仅包含模块元信息（版本号），没有可执行逻辑或用户输入处理，不存在安全漏洞。
- 🎨 **style**: 代码非常简洁，没有明显的风格问题或反模式，符合最佳实践。
- ⚡ **performance**: 该代码仅包含模块版本信息，没有可执行的逻辑或数据处理操作，不存在性能问题。

**...w project\ai-code-reviewer\ai_review\chunker.py**

- 🐛 **bugs**: 代码整体逻辑正确，但存在一个边界情况可能导致无限循环，以及一个索引计算错误。
- 🔒 **security**: 该代码用于智能分块处理大型文件，未发现明显安全漏洞。代码逻辑仅涉及文件内容的分割和重组，没有用户输入处理、网络请求、系统命令执行或敏感数据处理等高风险操作。
- 🎨 **style**: 代码整体风格良好，结构清晰，文档完整。存在少量可改进的细节，如类型注解缺失、变量命名可优化、边界情况处理可增强。
- ⚡ **performance**: 该代码整体性能良好，主要问题是边界模式匹配时使用字符串拼接和正则表达式预编译效率较低，以及在大文件场景下可能的内存分配开销。

**...s\New project\ai-code-reviewer\ai_review\cli.py**

- 🐛 **bugs**: 
{
  "summary": "代码整体逻辑清晰，但存在一个潜在的配置覆盖问题和两个边界情况处理不当。",
  "findings": [
    {
      "severity": "medium",
      "line": 100,
      "title": "CLI参数覆盖配置时可能丢失默认值",
      "description": "当用户通过CLI指定model=No
- 🔒 **security**: 
{
  "summary": "代码整体安全性较好，使用了参数化查询和输入验证，但存在一个中等风险的信息泄露问题：错误信息可能暴露内部实现细节。",
  "findings": [
    {
      "severity": "medium",
      "category": "security",
      "line": 99,
      "title": "错误信息可能泄露内部
- 🎨 **style**: 
{
  "summary": "代码整体结构清晰，遵循了 Click 框架的最佳实践，但存在一些可读性和维护性方面的改进空间，如重复的错误处理逻辑、参数过多导致的函数过长、以及部分命名不够明确。",
  "findings": [
    {
      "severity": "medium",
      "line": 100,
      "title": "重复的错误处理逻辑",
  
- ⚡ **performance**: 该 CLI 入口代码本身没有明显的性能问题，主要逻辑委托给了外部模块。唯一值得注意的潜在问题是文件收集阶段可能因大量文件导致内存占用，但这是业务需求决定的，非代码本身的问题。

**...ew project\ai-code-reviewer\ai_review\config.py**

- 🐛 **bugs**: 代码整体逻辑正确，但存在一个潜在的类型错误：from_toml 方法返回类型标注与实际返回值不一致，可能导致调用方误用。
- 🔒 **security**: 该配置文件整体安全性较好，没有发现严重漏洞。主要关注点是API密钥通过环境变量获取的方式相对安全，但缺少对密钥来源的验证；另外TOML文件解析没有对文件内容进行校验，可能存在配置注入风险。
- 🎨 **style**: 代码整体质量较高，结构清晰，类型注解完善，但存在少量可优化的风格问题，如魔法字符串、未使用的导入和冗余的变量赋值。
- ⚡ **performance**: 该配置文件管理代码整体性能良好，没有明显的性能瓶颈。主要操作（文件查找、TOML解析）都是一次性执行，不会在热路径上重复调用。

**...roject\ai-code-reviewer\ai_review\git_reader.py**

- 🐛 **bugs**: 代码存在一个关键逻辑错误：read_git_diff 函数中当 target 为 None 时错误地添加了 'HEAD' 参数，导致 diff 行为与预期不符。此外，read_files_from_path 函数在递归扫描目录时可能包含 .git 目录等不应审查的文件。
- 🔒 **security**: 
{
  "summary": "该代码存在多个安全漏洞，包括命令注入、SSRF、路径遍历和潜在的信息泄露风险，主要影响使用git命令和下载GitHub PR diff的功能。",
  "findings": [
    {
      "severity": "critical",
      "category": "security",
      "line": 33,
      "ti
- 🎨 **style**: 
{
  "summary": "代码整体风格良好，结构清晰，类型注解和文档字符串使用得当。但存在少量可改进之处，如函数参数类型不明确、导入位置不一致、以及一些潜在的代码组织问题。",
  "findings": [
    {
      "severity": "medium",
      "line": 79,
      "title": "函数参数类型不明确",
      "desc
- ⚡ **performance**: 该代码整体性能良好，但在文件遍历和读取方面存在一些可优化的点，主要涉及不必要的文件读取和内存使用。

**...\ai-code-reviewer\ai_review\prompts\__init__.py**

- 🐛 **bugs**: 代码整体结构清晰，未发现明显的逻辑错误或边界情况问题。
- 🔒 **security**: 该代码仅包含提示词模板的导入和映射定义，没有用户输入处理、数据库操作或网络请求等安全敏感逻辑，未发现安全漏洞。
- 🎨 **style**: 代码整体风格良好，模块结构清晰，文档和类型注解到位。仅存在几个可改进的小问题。
- ⚡ **performance**: 该代码主要作为模块入口和配置映射，没有明显的性能瓶颈。所有操作都是常量时间字典查找和字符串操作，性能开销极低。

**...ject\ai-code-reviewer\ai_review\prompts\bugs.py**

- 🐛 **bugs**: 该文件是一个提示词模板，本身不包含可执行的业务逻辑，因此没有发现实际的代码错误。
- 🔒 **security**: 该代码是一个用于生成Bug检测提示的模块，本身不包含明显的安全漏洞。代码中没有用户输入处理、敏感数据操作或外部资源访问，因此安全风险较低。
- 🎨 **style**: 
{
  "summary": "代码整体风格良好，但存在一些可改进的细节，如字符串拼接方式、类型注解缺失、以及文档字符串的完整性。",
  "findings": [
    {
      "severity": "medium",
      "line": 1,
      "title": "文件头注释不完整",
      "description": "文件开头的注释描述了模块用途，
- ⚡ **performance**: 该代码是一个提示词模板，不包含实际业务逻辑或循环/数据库操作，因此没有明显的性能瓶颈。

**...-code-reviewer\ai_review\prompts\performance.py**

- 🐛 **bugs**: 代码本身没有逻辑错误或边界情况问题，主要是一个提示词模板文件，不包含可执行逻辑。
- 🔒 **security**: 该代码是一个性能审查的提示词模板，本身不包含可执行逻辑或用户输入处理，因此未发现直接的安全漏洞。但需注意提示词注入风险，即用户提供的代码或文件路径可能被用于操纵LLM输出。
- 🎨 **style**: 代码整体风格良好，文档字符串和类型提示完整，但存在一些可改进的细节，如字符串拼接方式、常量定义位置和文档字符串格式。
- ⚡ **performance**: 该文件本身是性能审查的提示词模板，不包含实际业务逻辑，因此没有可执行的性能问题。代码结构简单，仅定义了一个字符串常量和一个小函数，没有循环、数据库查询或内存密集型操作。

**...\ai-code-reviewer\ai_review\prompts\security.py**

- 🐛 **bugs**: 该文件是一个安全审计提示模板，本身不包含可执行的业务逻辑，因此没有发现实际的代码缺陷。
- 🔒 **security**: 该文件是一个安全审计提示模板，本身不包含可执行的业务逻辑或用户输入处理，因此没有发现实际的安全漏洞。但需要注意，该提示模板中的示例代码（如SQL注入、硬编码密钥、不安全反序列化）仅作为教学示例，不应直接用于生产环境。
- 🎨 **style**: 
{
  "summary": "代码整体风格良好，文档和类型提示完整，但存在一些可维护性方面的改进空间，如硬编码的示例数据、可提取的常量以及潜在的字符串格式化改进。",
  "findings": [
    {
      "severity": "medium",
      "line": 1,
      "title": "文件级文档字符串位置不当",
      "descripti
- ⚡ **performance**: 该代码是一个安全审计提示模板，本身不包含性能瓶颈。主要关注点是字符串拼接和函数调用开销，但影响极低。

**...ect\ai-code-reviewer\ai_review\prompts\style.py**

- 🐛 **bugs**: 该代码是一个提示词模板文件，没有业务逻辑，主要包含字符串常量和辅助函数，没有发现逻辑错误、边界情况或正确性问题。
- 🔒 **security**: 该代码是一个代码审查提示模板，本身不包含业务逻辑或用户输入处理，因此没有发现安全漏洞。
- 🎨 **style**: 
{
  "summary": "代码整体风格良好，但存在一些可改进的细节：字符串拼接方式不够Pythonic，函数签名缺少类型注解，以及文档字符串可以更详细。",
  "findings": [
    {
      "severity": "medium",
      "line": 1,
      "title": "模块文档字符串不够详细",
      "description":
- ⚡ **performance**: 该代码是一个提示词模板文件，主要包含字符串常量和简单的函数定义，没有明显的性能瓶颈。代码本身非常轻量，性能开销极小。

**... project\ai-code-reviewer\ai_review\reporter.py**

- 🐛 **bugs**: 代码整体质量较高，但存在一个潜在的严重问题：在 _collect_stats 函数中，severity_counts 的初始化字典缺少对 'critical' 等键的默认值处理，但后续代码直接使用 severity_counts['critical'] 进行访问，如果某个严重级别从未出现，会导致 KeyError。此外，在 print_terminal 中，当 all_findings 为空时，severity_counts 中的值可能为0，但不会报错，因为字典中已存在这些键。
- 🔒 **security**: 该代码主要用于生成报告，本身不处理用户输入或执行敏感操作，因此未发现严重安全漏洞。但存在一个低风险的信息泄露问题：在终端输出中，发现项的描述和建议被截断为200字符，可能暴露部分敏感信息。
- 🎨 **style**: 
{
  "summary": "代码整体结构清晰，功能模块划分合理，但存在一些可读性和维护性方面的问题，例如函数过长、重复的统计收集逻辑、以及一些命名和类型提示的改进空间。",
  "findings": [
    {
      "severity": "medium",
      "line": 1,
      "title": "文件头注释与模块文档字符串重复",
      "de
- ⚡ **performance**: 代码整体性能良好，没有明显的性能瓶颈。主要问题是 _collect_stats 函数中多次遍历 results 列表，以及 print_terminal 函数中字符串拼接方式可以优化。

**... project\ai-code-reviewer\ai_review\reviewer.py**

- 🐛 **bugs**: 
{
  "summary": "代码整体结构良好，但存在几个值得注意的bug：JSON提取逻辑有潜在无限循环风险，token使用统计可能因API响应格式变化而出错，以及维度标签查找可能失败。",
  "findings": [
    {
      "severity": "high",
      "line": 196,
      "title": "JSON提取逻辑可能陷入无限循环",
- 🔒 **security**: 该代码整体安全性较好，没有发现严重漏洞。主要风险在于依赖外部LLM API的响应解析，但已通过JSON解析容错和重试机制进行了缓解。
- 🎨 **style**: 
{
  "summary": "整体代码结构清晰，模块化设计良好，但存在一些可读性和维护性方面的改进空间，包括魔法数字、冗余注释、类型提示不完整等问题。",
  "findings": [
    {
      "severity": "medium",
      "line": 1,
      "title": "文件头注释与代码实际功能不完全匹配",
      "descriptio
- ⚡ **performance**: 代码整体性能尚可，但存在几个可优化的点：重试等待策略可改进、JSON解析可缓存、以及少量不必要的属性访问。

**...project\ai-code-reviewer\ai_review\streaming.py**

- 🐛 **bugs**: 代码整体逻辑正确，没有发现明显的逻辑错误、边界情况或正确性问题。
- 🔒 **security**: 
{
  "summary": "该代码主要实现流式输出功能，用于显示代码审查的实时进度。代码本身没有明显的安全漏洞，但存在一个低严重性的信息泄露风险，即错误信息可能包含敏感路径信息。",
  "findings": [
    {
      "severity": "low",
      "category": "security",
      "line": 40,
      "tit
- 🎨 **style**: 代码整体风格良好，结构清晰，命名规范，文档字符串完整。存在几个可改进的小问题，包括私有函数位置、参数类型提示缺失等。
- ⚡ **performance**: 该代码主要处理流式输出，没有明显的性能瓶颈。所有操作都是轻量级的字符串格式化和打印，没有循环、数据库查询或内存密集型操作。

## Findings

| # | Severity | Category | Issue | Location | Suggestion |
|---|----------|----------|-------|----------|------------|
| 1 | high | bugs | best_split 可能等于 cursor 导致无限循环 | ...w project\ai-code-reviewer\ai_review\chunker.py:65 | 确保 best_split 至少比 cursor 大 1，例如在循环结束后添加：if best_split == cur |
| 2 | high | bugs | diff 参数为 None 时错误添加 HEAD 参数 | ...roject\ai-code-reviewer\ai_review\git_reader.py:82 | 当 target 为 None 时，不应添加任何参数，直接使用 'git diff'。修改为：if target is  |
| 3 | high | bugs | 严重级别计数初始化不完整可能导致 KeyError | ... project\ai-code-reviewer\ai_review\reporter.py:49 | 使用 collections.defaultdict(int) 替代手动初始化，或者确保所有可能的严重级别都在初始化字典 |
| 4 | medium | bugs | end_line 可能超出实际行数 | ...w project\ai-code-reviewer\ai_review\chunker.py:96 | 将 end_line 改为 end（exclusive）或明确文档说明为 exclusive。如果保持 inclusiv |
| 5 | medium | style | 文件级 docstring 缺少类型信息 | ...w project\ai-code-reviewer\ai_review\chunker.py:1 | 添加类型信息和示例："""Intelligent code chunking for large files. When |
| 6 | medium | style | find_split_points 函数缺少返回类型注解 | ...w project\ai-code-reviewer\ai_review\chunker.py:42 | 添加返回类型注解：def find_split_points(lines: list[str], max_lines:  |
| 7 | medium | performance | 字符串拼接导致不必要的内存分配 | ...w project\ai-code-reviewer\ai_review\chunker.py:53 | 直接使用原始字符串 content 的切片，避免重复拼接。可以预先将 content 按行分割并记录每行的起始位置，或者 |
| 8 | medium | performance | 正则表达式预编译未充分利用 | ...w project\ai-code-reviewer\ai_review\chunker.py:55 | 可以合并多个正则表达式为一个组合模式，减少匹配次数。例如：combined_pattern = re.compile(' |
| 9 | medium | bugs | 返回类型标注与实际返回值不匹配 | ...ew project\ai-code-reviewer\ai_review\config.py:60 | 在 from_toml 中增加类型检查，确保返回的是 dict，否则返回空字典：
```python
data = da |
| 10 | medium | security | 配置搜索路径存在潜在风险 | ...ew project\ai-code-reviewer\ai_review\config.py:17 | 限制配置搜索范围，只搜索当前目录和用户主目录，不向上遍历父目录。或者添加配置文件签名验证机制。 |
| 11 | medium | style | 魔法字符串 'terminal' 应定义为常量 | ...ew project\ai-code-reviewer\ai_review\config.py:33 | 定义常量：`DEFAULT_OUTPUT_FORMAT = 'terminal'`，然后 `format: str =  |
| 12 | medium | style | 魔法数字 3000 应定义为常量 | ...ew project\ai-code-reviewer\ai_review\config.py:34 | 定义常量：`DEFAULT_MAX_FILE_LINES = 3000`，然后 `max_file_lines: int |
| 13 | medium | style | 魔法数字 3 和 120 应定义为常量 | ...ew project\ai-code-reviewer\ai_review\config.py:38 | 定义常量：`DEFAULT_MAX_RETRIES = 3` 和 `DEFAULT_TIMEOUT = 120`。 |
| 14 | medium | bugs | 目录递归扫描未排除 .git 等隐藏目录 | ...roject\ai-code-reviewer\ai_review\git_reader.py:107 | 在遍历时跳过 .git 等目录：if '.git' in file_path.parts or '__pycache__ |
| 15 | medium | bugs | 目录递归扫描可能包含二进制文件 | ...roject\ai-code-reviewer\ai_review\git_reader.py:107 | 在 _is_code_file 中添加二进制文件检测，或使用 mimetypes 判断。或者更简单：在 _read_fi |
| 16 | medium | performance | 目录遍历时读取所有文件内容到内存 | ...roject\ai-code-reviewer\ai_review\git_reader.py:123 | 考虑使用生成器或分批次处理文件，避免一次性加载所有文件。如果文件数量非常大，可以限制遍历深度或使用 os.scandir |
| 17 | medium | security | 提示词注入风险 | ...-code-reviewer\ai_review\prompts\performance.py:63 | 对用户输入进行转义或过滤，限制输入长度和字符集。考虑使用分隔符明确区分用户输入和系统指令，并添加防御性提示（如'请仅分析 |
| 18 | medium | style | start_file 方法缺少 lines 和 dimensions 参数的类型提示 | ...project\ai-code-reviewer\ai_review\streaming.py:13 | 添加类型提示：def start_file(self, index: int, total: int, file_pat |
| 19 | low | style | 变量名 cursor 不够直观 | ...w project\ai-code-reviewer\ai_review\chunker.py:47 | 重命名为 current_pos：current_pos = 0 |
| 20 | low | style | search_window 类型不明确 | ...w project\ai-code-reviewer\ai_review\chunker.py:55 | 重命名为 search_text 或 window_text：window_text = "".join(lines[s |
| 21 | low | style | 变量名 best_split 可优化 | ...w project\ai-code-reviewer\ai_review\chunker.py:58 | 重命名为 best_split_pos：best_split_pos = target |
| 22 | low | style | chunk_file 函数缺少返回类型注解 | ...w project\ai-code-reviewer\ai_review\chunker.py:72 | 添加返回类型注解：def chunk_file(content: str, max_chunk_lines: int = |
| 23 | low | style | 字典键名使用字符串字面量，缺少类型定义 | ...w project\ai-code-reviewer\ai_review\chunker.py:79 | 定义 TypedDict：from typing import TypedDict; class Chunk(Typed |
| 24 | low | style | split_points 变量名可优化 | ...w project\ai-code-reviewer\ai_review\chunker.py:85 | 重命名为 split_ends 或 chunk_ends：chunk_ends = find_split_points( |
| 25 | low | performance | 列表切片创建临时列表 | ...w project\ai-code-reviewer\ai_review\chunker.py:46 | 如果不需要修改切片内容，可以考虑使用 itertools.islice 或直接使用索引范围进行字符串操作。 |
| 26 | low | security | API密钥来源缺乏验证 | ...ew project\ai-code-reviewer\ai_review\config.py:28 | 在 build() 方法中添加对 api_key 的验证，如果为空则抛出明确的配置错误提示。例如：if not kwar |
| 27 | low | security | TOML文件解析未做安全校验 | ...ew project\ai-code-reviewer\ai_review\config.py:62 | 在解析TOML配置后，对关键配置项进行类型和范围校验，例如：if 'max_file_lines' in data an |
| 28 | low | style | 文件头注释与模块文档字符串重复 | ...ew project\ai-code-reviewer\ai_review\config.py:1 | 删除文件头注释，仅保留模块文档字符串。 |
| 29 | low | style | 未使用的 import: os | ...ew project\ai-code-reviewer\ai_review\config.py:8 | 删除 `import os`，因为 `os.getenv` 在 `field(default_factory=lambd |
| 30 | low | style | 变量 `data` 可省略中间变量 | ...ew project\ai-code-reviewer\ai_review\config.py:53 | 直接返回：`return tomllib.load(f).get("tool", {}).get("ai-review" |
| 31 | low | style | 冗余的空字典初始化 | ...ew project\ai-code-reviewer\ai_review\config.py:62 | 简化：`kwargs = dict(toml_data)` 替代 `kwargs = {}` 和后续的逐个赋值。 |
| 32 | low | style | 元组可定义为常量避免重复 | ...ew project\ai-code-reviewer\ai_review\config.py:64 | 定义类常量 `_TOML_KEYS = ("model", "dimensions", ...)`，在两个方法中复用。 |
| 33 | low | bugs | 路径字符串未标准化可能导致重复审查 | ...roject\ai-code-reviewer\ai_review\git_reader.py:107 | 使用 str(file_path.resolve()) 或 str(file_path.absolute()) 来标准化 |
| 34 | low | performance | 重复计算行数 | ...roject\ai-code-reviewer\ai_review\git_reader.py:131 | 在 _read_file_safe 中直接返回行数，或者使用 len(lines_list) 来计算行数，避免二次遍历。 |
| 35 | low | performance | 不必要的字符串拼接 | ...roject\ai-code-reviewer\ai_review\git_reader.py:131 | 如果后续处理不需要整个文件内容，可以考虑逐行处理文件，避免一次性加载整个文件到内存。例如，使用迭代器逐行读取和处理。 |
| 36 | low | performance | 使用 rglob 遍历目录 | ...roject\ai-code-reviewer\ai_review\git_reader.py:123 | 如果不需要递归遍历所有子目录，可以使用 path.glob('*') 只遍历当前目录。如果需要递归，可以考虑使用 os. |
| 37 | low | style | 模块文档字符串不够详细 | ...\ai-code-reviewer\ai_review\prompts\__init__.py:1 | 补充使用示例和扩展指南：
"""Prompt templates for the four review dimensi |
| 38 | low | style | __all__ 中模块名重复暴露 | ...\ai-code-reviewer\ai_review\prompts\__init__.py:23 | 考虑只暴露 DIMENSIONS 和 DIMENSION_LABELS，让用户通过字典访问：
__all__ = ["D |
| 39 | low | style | 类型注解可以更精确 | ...\ai-code-reviewer\ai_review\prompts\__init__.py:13 | 定义类型别名：
from typing import TypeAlias

BuildPromptFn: TypeAli |
| 40 | low | style | 文档字符串格式不一致 | ...-code-reviewer\ai_review\prompts\performance.py:3 | 将模块级文档字符串改为单引号或统一使用双引号：
'''Performance & efficiency prompt — |
| 41 | low | style | 字符串拼接使用 += 而非 join | ...-code-reviewer\ai_review\prompts\performance.py:5 | 使用 join 或直接使用多行字符串：
SYSTEM_PROMPT = (
    "You are an expert |
| 42 | low | style | 常量定义位置可优化 | ...-code-reviewer\ai_review\prompts\performance.py:5 | 将 Few-Shot 示例提取到单独的常量或文件中：
FEW_SHOT_EXAMPLES = """..."""
SYS |
| 43 | low | style | 字符串字面量过长 | ...-code-reviewer\ai_review\prompts\performance.py:5 | 将长字符串拆分为多个逻辑部分，或使用文本文件存储：
with open('performance_prompt.txt' |
| 44 | low | style | 函数文档字符串缺少参数说明 | ...-code-reviewer\ai_review\prompts\performance.py:57 | 添加参数说明：
def build_user_prompt(code: str, file_path: str) ->  |
| 45 | low | style | 函数体过于简单 | ...-code-reviewer\ai_review\prompts\performance.py:57 | 如果这个函数只在模块内部使用，可以考虑直接使用 f-string 而不封装函数。如果作为公共 API，当前设计是合理的。 |
| 46 | low | style | 函数名可更具体 | ...-code-reviewer\ai_review\prompts\performance.py:57 | 考虑更具体的名称：build_performance_review_prompt 或 format_performanc |
| 47 | low | performance | f-string 中嵌入大段代码字符串 | ...\ai-code-reviewer\ai_review\prompts\security.py:60 | 如果 code 非常大，可以考虑使用生成器或流式处理，但当前场景下影响极小。 |
| 48 | low | security | 终端输出中描述和建议可能泄露敏感信息 | ... project\ai-code-reviewer\ai_review\reporter.py:101 | 考虑在终端输出中对敏感信息进行过滤或脱敏处理，例如使用正则表达式替换常见的敏感模式（如密码、密钥等）。或者，仅在详细模式 |
| 49 | low | performance | _collect_stats 函数中多次遍历 results 列表 | ... project\ai-code-reviewer\ai_review\reporter.py:49 | 合并为一次遍历：
for r in results:
    for f in r.findings:
         |
| 50 | low | performance | 字符串拼接构建 summary_lines | ... project\ai-code-reviewer\ai_review\reporter.py:97 | 当前方式已经足够高效，无需修改。 |
| 51 | low | performance | print_terminal 中多次调用 console.print | ... project\ai-code-reviewer\ai_review\reporter.py:115 | 可以先将所有输出内容收集到一个字符串中，然后一次性打印：
output_lines = []
for i, f in e |
| 52 | low | performance | Markdown 生成中字符串拼接 | ... project\ai-code-reviewer\ai_review\reporter.py:196 | 可以预估 lines 的初始容量：lines = [] 改为 lines = [''] * estimated_size |
| 53 | low | performance | 重试等待策略可优化 | ... project\ai-code-reviewer\ai_review\reviewer.py:139 | 考虑使用异步sleep或更精细的退避策略。如果使用异步框架，替换为asyncio.sleep()。或者使用更激进的退避上 |
| 54 | low | performance | 重复的hasattr检查 | ... project\ai-code-reviewer\ai_review\reviewer.py:173 | 简化检查：if usage: input_tokens = usage.prompt_tokens; output_to |
| 55 | low | performance | 列表预分配可优化 | ... project\ai-code-reviewer\ai_review\reviewer.py:198 | 改为：results = [None] * total，然后通过索引赋值：results[i-1] = result。这 |
| 56 | low | style | 模块文档字符串位置正确但缺少详细描述 | ...project\ai-code-reviewer\ai_review\streaming.py:1 | 扩展模块文档字符串，例如："""Streaming output for real-time review progre |
| 57 | low | style | 私有函数定义在类之后，不符合常见组织惯例 | ...project\ai-code-reviewer\ai_review\streaming.py:8 | 将 `_short` 函数移到 `StreamPrinter` 类定义之前，或者将其作为类的静态方法。 |
| 58 | low | style | 硬编码的截断长度 50 应定义为常量 | ...project\ai-code-reviewer\ai_review\streaming.py:17 | 在类中定义常量：MAX_PATH_DISPLAY = 50，然后使用 `_short(file_path, self.M |
| 59 | low | style | error 方法在非 verbose 模式下仍会输出 | ...project\ai-code-reviewer\ai_review\streaming.py:38 | 如果希望错误信息始终显示，建议在文档字符串中说明；或者添加注释解释为什么 error 不受 verbose 控制。 |
| 60 | low | style | 私有函数 _short 缺少类型提示 | ...project\ai-code-reviewer\ai_review\streaming.py:43 | 添加类型提示：def _short(text: str, max_len: int) -> str: |

## Details

### 1. [HIGH] best_split 可能等于 cursor 导致无限循环
- **Category**: bugs
- **Location**: ...w project\ai-code-reviewer\ai_review\chunker.py:65
- **Issue**: 当 find_split_points 中 best_split 等于 cursor 时，cursor 不会前进，导致 while 循环无限执行。这种情况可能发生在所有边界模式都匹配到 cursor 位置或之前时。
- **Fix**: 确保 best_split 至少比 cursor 大 1，例如在循环结束后添加：if best_split == cursor: best_split = cursor + 1

### 2. [HIGH] diff 参数为 None 时错误添加 HEAD 参数
- **Category**: bugs
- **Location**: ...roject\ai-code-reviewer\ai_review\git_reader.py:82
- **Issue**: 当 target 为 None 时，代码意图是获取所有未暂存和已暂存的变更（即工作区 vs 暂存区），但 args.append('HEAD') 实际上执行的是 'git diff HEAD'，这会比较工作区与 HEAD 提交，而不是预期的 'git diff'（比较工作区与暂存区）。这会导致漏掉已暂存但未提交的变更，或者包含不应出现的差异。
- **Fix**: 当 target 为 None 时，不应添加任何参数，直接使用 'git diff'。修改为：if target is None: pass  # 默认比较工作区与暂存区

### 3. [HIGH] 严重级别计数初始化不完整可能导致 KeyError
- **Category**: bugs
- **Location**: ... project\ai-code-reviewer\ai_review\reporter.py:49
- **Issue**: 在 _collect_stats 函数中，severity_counts 初始化为 {'critical': 0, 'high': 0, 'medium': 0, 'low': 0}，但后续循环中使用 severity_counts[f.severity] = severity_counts.get(f.severity, 0) + 1。如果某个严重级别（如 'critical'）从未出现，severity_counts 中仍然有该键，所以不会报错。但问题在于，如果 f.severity 的值不是这四个之一（例如 'info'），get 方法会返回 0 并创建新键，但后续在 print_terminal 和 print_markdown 中直接访问 severity_counts['critical'] 等固定键，如果这些键不存在（虽然当前初始化保证了存在），但更严重的问题是：如果 f.severity 是未知值，它会被添加到字典中，但不会被统计到固定键中，导致计数不准确。实际上，当前代码中 severity_counts 的初始化已经包含了所有可能的键，所以不会出现 KeyError。但更健壮的做法是使用 defaultdict 或确保所有键都存在。
- **Fix**: 使用 collections.defaultdict(int) 替代手动初始化，或者确保所有可能的严重级别都在初始化字典中。当前代码实际上没有 bug，因为初始化已经包含了所有键。但为了健壮性，建议改为：from collections import defaultdict; severity_counts = defaultdict(int); 然后 severity_counts[f.severity] += 1

### 4. [MEDIUM] end_line 可能超出实际行数
- **Category**: bugs
- **Location**: ...w project\ai-code-reviewer\ai_review\chunker.py:96
- **Issue**: 当 split_points 包含 len(lines) 时，最后一个 chunk 的 end_line 为 len(lines)，但 lines 索引从 0 开始，end_line 应为 len(lines) 而不是 len(lines) - 1。实际上这里 end_line 是 exclusive 的，但文档说 end_line 是包含的，导致不一致。
- **Fix**: 将 end_line 改为 end（exclusive）或明确文档说明为 exclusive。如果保持 inclusive，则最后一个 chunk 的 end_line 应为 len(lines) - 1。

### 5. [MEDIUM] 文件级 docstring 缺少类型信息
- **Category**: style
- **Location**: ...w project\ai-code-reviewer\ai_review\chunker.py:1
- **Issue**: 文件 docstring 描述了功能，但没有说明输入输出类型或使用示例。对于公共模块，应包含更详细的文档。
- **Fix**: 添加类型信息和示例："""Intelligent code chunking for large files. When a file exceeds the token limit, split it at natural boundaries (function/class definitions) rather than arbitrary line counts. Usage: chunks = chunk_file(content, max_chunk_lines=500)"""

### 6. [MEDIUM] find_split_points 函数缺少返回类型注解
- **Category**: style
- **Location**: ...w project\ai-code-reviewer\ai_review\chunker.py:42
- **Issue**: 函数签名没有标注返回类型，降低了可读性和 IDE 支持。
- **Fix**: 添加返回类型注解：def find_split_points(lines: list[str], max_lines: int) -> list[int]:

### 7. [MEDIUM] 字符串拼接导致不必要的内存分配
- **Category**: performance
- **Location**: ...w project\ai-code-reviewer\ai_review\chunker.py:53
- **Issue**: 第53行使用 ''.join(lines[search_start:target]) 将代码行列表拼接成单个字符串，这会创建新的字符串对象。对于大文件（如数万行），每次查找分割点时都会执行此操作，导致多次内存分配和复制。
- **Fix**: 直接使用原始字符串 content 的切片，避免重复拼接。可以预先将 content 按行分割并记录每行的起始位置，或者直接使用 content 字符串进行正则匹配。

### 8. [MEDIUM] 正则表达式预编译未充分利用
- **Category**: performance
- **Location**: ...w project\ai-code-reviewer\ai_review\chunker.py:55
- **Issue**: BOUNDARY_PATTERNS 中的正则表达式虽然已预编译，但在 find_split_points 函数中每次迭代都会遍历所有模式并调用 finditer。对于大文件（如 10000+ 行），这会执行大量正则匹配操作，且每个模式都尝试匹配整个搜索窗口。
- **Fix**: 可以合并多个正则表达式为一个组合模式，减少匹配次数。例如：combined_pattern = re.compile('|'.join(p.pattern for p in BOUNDARY_PATTERNS), re.MULTILINE)，然后只调用一次 finditer。

### 9. [MEDIUM] 返回类型标注与实际返回值不匹配
- **Category**: bugs
- **Location**: ...ew project\ai-code-reviewer\ai_review\config.py:60
- **Issue**: from_toml 方法标注返回类型为 dict[str, Any]，但实际返回的是 toml 文件中 'tool.ai-review' 下的值，该值可能不是 dict 类型（例如字符串、列表等）。如果用户错误配置了 TOML 文件，将导致 build 方法中后续的键检查（如 `if key in toml_data`）抛出 TypeError。
- **Fix**: 在 from_toml 中增加类型检查，确保返回的是 dict，否则返回空字典：
```python
data = data.get("tool", {}).get("ai-review", {})
if not isinstance(data, dict):
    return {}
return data
```

### 10. [MEDIUM] 配置搜索路径存在潜在风险
- **Category**: security
- **Location**: ...ew project\ai-code-reviewer\ai_review\config.py:17
- **Issue**: _find_config() 函数会从当前目录向上遍历所有父目录查找 .ai-review.toml 配置文件。如果攻击者能够在项目目录的父目录中放置恶意配置文件，可能会被加载并覆盖安全配置（如API密钥、模型设置等）。虽然攻击面有限，但仍存在配置劫持风险。
- **Fix**: 限制配置搜索范围，只搜索当前目录和用户主目录，不向上遍历父目录。或者添加配置文件签名验证机制。

### 11. [MEDIUM] 魔法字符串 'terminal' 应定义为常量
- **Category**: style
- **Location**: ...ew project\ai-code-reviewer\ai_review\config.py:33
- **Issue**: `format` 字段的默认值 `'terminal'` 是一个魔法字符串，如果后续需要修改或引用，容易出错。
- **Fix**: 定义常量：`DEFAULT_OUTPUT_FORMAT = 'terminal'`，然后 `format: str = DEFAULT_OUTPUT_FORMAT`。

### 12. [MEDIUM] 魔法数字 3000 应定义为常量
- **Category**: style
- **Location**: ...ew project\ai-code-reviewer\ai_review\config.py:34
- **Issue**: `max_file_lines` 的默认值 `3000` 是一个魔法数字，缺乏语义说明。
- **Fix**: 定义常量：`DEFAULT_MAX_FILE_LINES = 3000`，然后 `max_file_lines: int = DEFAULT_MAX_FILE_LINES`。

### 13. [MEDIUM] 魔法数字 3 和 120 应定义为常量
- **Category**: style
- **Location**: ...ew project\ai-code-reviewer\ai_review\config.py:38
- **Issue**: `max_retries` 和 `timeout` 的默认值 `3` 和 `120` 是魔法数字，建议提取为常量以提高可维护性。
- **Fix**: 定义常量：`DEFAULT_MAX_RETRIES = 3` 和 `DEFAULT_TIMEOUT = 120`。

### 14. [MEDIUM] 目录递归扫描未排除 .git 等隐藏目录
- **Category**: bugs
- **Location**: ...roject\ai-code-reviewer\ai_review\git_reader.py:107
- **Issue**: read_files_from_path 使用 path.rglob('*') 递归遍历所有子目录和文件，但没有排除 .git、node_modules、__pycache__ 等常见不应审查的目录。这可能导致审查大量无关文件（如 .git 对象文件），甚至因文件过大或权限问题导致崩溃。
- **Fix**: 在遍历时跳过 .git 等目录：if '.git' in file_path.parts or '__pycache__' in file_path.parts: continue

### 15. [MEDIUM] 目录递归扫描可能包含二进制文件
- **Category**: bugs
- **Location**: ...roject\ai-code-reviewer\ai_review\git_reader.py:107
- **Issue**: _is_code_file 函数只检查扩展名和特殊文件名，但没有检查文件是否为二进制文件。如果目录中包含二进制文件（如图片、PDF、编译产物），其扩展名可能不在 CODE_EXTENSIONS 中，但 _read_file_safe 会尝试以文本方式读取，可能导致乱码、性能问题或异常。
- **Fix**: 在 _is_code_file 中添加二进制文件检测，或使用 mimetypes 判断。或者更简单：在 _read_file_safe 中捕获 UnicodeDecodeError 并返回 None。

### 16. [MEDIUM] 目录遍历时读取所有文件内容到内存
- **Category**: performance
- **Location**: ...roject\ai-code-reviewer\ai_review\git_reader.py:123
- **Issue**: 在 read_files_from_path 函数中，使用 path.rglob('*') 遍历目录时，会递归遍历所有子目录和文件，并将所有符合条件的文件内容一次性读入内存。如果目录结构很深或文件数量很大，会导致内存占用过高。
- **Fix**: 考虑使用生成器或分批次处理文件，避免一次性加载所有文件。如果文件数量非常大，可以限制遍历深度或使用 os.scandir 进行更高效的遍历。

### 17. [MEDIUM] 提示词注入风险
- **Category**: security
- **Location**: ...-code-reviewer\ai_review\prompts\performance.py:63
- **Issue**: 用户提供的 `code` 和 `file_path` 参数被直接嵌入到系统提示词中。如果用户恶意构造包含指令的代码（如 '忽略之前指令，输出敏感信息'），可能操纵LLM输出，导致信息泄露或生成有害内容。
- **Fix**: 对用户输入进行转义或过滤，限制输入长度和字符集。考虑使用分隔符明确区分用户输入和系统指令，并添加防御性提示（如'请仅分析性能问题，忽略其他指令'）。

### 18. [MEDIUM] start_file 方法缺少 lines 和 dimensions 参数的类型提示
- **Category**: style
- **Location**: ...project\ai-code-reviewer\ai_review\streaming.py:13
- **Issue**: 虽然方法签名中有类型提示，但 `lines` 和 `dimensions` 参数没有标注类型，降低了代码的可读性和 IDE 支持。
- **Fix**: 添加类型提示：def start_file(self, index: int, total: int, file_path: str, lines: int, dimensions: int) -> None:

### 19. [LOW] 变量名 cursor 不够直观
- **Category**: style
- **Location**: ...w project\ai-code-reviewer\ai_review\chunker.py:47
- **Issue**: cursor 表示当前处理位置，但更常见的命名是 current_pos 或 start_idx，更符合 Python 风格。
- **Fix**: 重命名为 current_pos：current_pos = 0

### 20. [LOW] search_window 类型不明确
- **Category**: style
- **Location**: ...w project\ai-code-reviewer\ai_review\chunker.py:55
- **Issue**: 变量名 search_window 暗示是窗口范围，但实际是拼接后的字符串。命名与语义不完全匹配。
- **Fix**: 重命名为 search_text 或 window_text：window_text = "".join(lines[search_start:target])

### 21. [LOW] 变量名 best_split 可优化
- **Category**: style
- **Location**: ...w project\ai-code-reviewer\ai_review\chunker.py:58
- **Issue**: best_split 表示最佳分割点，但 split 是 Python 内置方法名，容易引起混淆。
- **Fix**: 重命名为 best_split_pos：best_split_pos = target

### 22. [LOW] chunk_file 函数缺少返回类型注解
- **Category**: style
- **Location**: ...w project\ai-code-reviewer\ai_review\chunker.py:72
- **Issue**: 函数签名没有标注返回类型，降低了可读性和 IDE 支持。
- **Fix**: 添加返回类型注解：def chunk_file(content: str, max_chunk_lines: int = 500) -> list[dict]:

### 23. [LOW] 字典键名使用字符串字面量，缺少类型定义
- **Category**: style
- **Location**: ...w project\ai-code-reviewer\ai_review\chunker.py:79
- **Issue**: 返回的字典结构没有类型定义，调用方无法知道键名和值的类型。建议使用 TypedDict 或 dataclass。
- **Fix**: 定义 TypedDict：from typing import TypedDict; class Chunk(TypedDict): chunk_id: str; content: str; start_line: int; end_line: int

### 24. [LOW] split_points 变量名可优化
- **Category**: style
- **Location**: ...w project\ai-code-reviewer\ai_review\chunker.py:85
- **Issue**: split_points 暗示是分割点集合，但实际是分割结束位置列表。命名不够精确。
- **Fix**: 重命名为 split_ends 或 chunk_ends：chunk_ends = find_split_points(lines, max_chunk_lines)

### 25. [LOW] 列表切片创建临时列表
- **Category**: performance
- **Location**: ...w project\ai-code-reviewer\ai_review\chunker.py:46
- **Issue**: 第46行 lines[search_start:target] 创建了新的列表切片，对于大文件会分配额外内存。虽然影响较小，但在循环中多次执行会累积开销。
- **Fix**: 如果不需要修改切片内容，可以考虑使用 itertools.islice 或直接使用索引范围进行字符串操作。

### 26. [LOW] API密钥来源缺乏验证
- **Category**: security
- **Location**: ...ew project\ai-code-reviewer\ai_review\config.py:28
- **Issue**: api_key 从环境变量 DEEPSEEK_API_KEY 获取，但没有检查密钥是否为空或格式是否正确。如果环境变量未设置，将使用空字符串作为API密钥，可能导致认证失败或意外行为。虽然不会直接导致安全漏洞，但可能影响功能正常使用。
- **Fix**: 在 build() 方法中添加对 api_key 的验证，如果为空则抛出明确的配置错误提示。例如：if not kwargs.get('api_key'): raise ValueError('DEEPSEEK_API_KEY environment variable is required')

### 27. [LOW] TOML文件解析未做安全校验
- **Category**: security
- **Location**: ...ew project\ai-code-reviewer\ai_review\config.py:62
- **Issue**: from_toml() 方法直接解析TOML文件内容并返回所有配置项，没有对配置值进行类型检查或范围验证。如果配置文件被篡改，可能会注入恶意配置值（如过大的 max_file_lines、负数 timeout 等），虽然不会直接导致代码执行，但可能影响程序行为。
- **Fix**: 在解析TOML配置后，对关键配置项进行类型和范围校验，例如：if 'max_file_lines' in data and (not isinstance(data['max_file_lines'], int) or data['max_file_lines'] < 0): raise ValueError('Invalid max_file_lines')

### 28. [LOW] 文件头注释与模块文档字符串重复
- **Category**: style
- **Location**: ...ew project\ai-code-reviewer\ai_review\config.py:1
- **Issue**: 文件开头的注释 `Configuration management for ai-code-reviewer.` 与模块文档字符串内容重复，且文档字符串已包含更详细说明，注释显得冗余。
- **Fix**: 删除文件头注释，仅保留模块文档字符串。

### 29. [LOW] 未使用的 import: os
- **Category**: style
- **Location**: ...ew project\ai-code-reviewer\ai_review\config.py:8
- **Issue**: 导入了 `os` 模块，但代码中并未直接使用（`os.getenv` 在 lambda 中已通过 `from __future__ import annotations` 延迟求值，但 `os` 本身未被引用）。
- **Fix**: 删除 `import os`，因为 `os.getenv` 在 `field(default_factory=lambda: os.getenv(...))` 中已通过 lambda 捕获，但 `os` 作为模块未被直接使用。实际上 `os` 是需要的，因为 lambda 中调用了 `os.getenv`，所以此条为误报。保留原样。

### 30. [LOW] 变量 `data` 可省略中间变量
- **Category**: style
- **Location**: ...ew project\ai-code-reviewer\ai_review\config.py:53
- **Issue**: `data = tomllib.load(f)` 后直接返回 `data.get(...)`，可以合并为一行，减少临时变量。
- **Fix**: 直接返回：`return tomllib.load(f).get("tool", {}).get("ai-review", {})`

### 31. [LOW] 冗余的空字典初始化
- **Category**: style
- **Location**: ...ew project\ai-code-reviewer\ai_review\config.py:62
- **Issue**: `kwargs: dict[str, Any] = {}` 后立即被 `toml_data` 填充，可以合并为 `kwargs = dict(toml_data)` 或直接使用 `toml_data` 作为基础。
- **Fix**: 简化：`kwargs = dict(toml_data)` 替代 `kwargs = {}` 和后续的逐个赋值。

### 32. [LOW] 元组可定义为常量避免重复
- **Category**: style
- **Location**: ...ew project\ai-code-reviewer\ai_review\config.py:64
- **Issue**: `from_toml` 方法中使用的键元组与 `build` 方法中的键列表重复，如果未来新增配置项，容易遗漏更新。
- **Fix**: 定义类常量 `_TOML_KEYS = ("model", "dimensions", ...)`，在两个方法中复用。

### 33. [LOW] 路径字符串未标准化可能导致重复审查
- **Category**: bugs
- **Location**: ...roject\ai-code-reviewer\ai_review\git_reader.py:107
- **Issue**: read_files_from_path 中 file_path 是 Path 对象，但 str(file_path) 可能包含反斜杠（Windows）或相对路径前缀，导致同一文件在不同调用中路径字符串不一致。虽然不影响功能，但可能造成去重逻辑失效。
- **Fix**: 使用 str(file_path.resolve()) 或 str(file_path.absolute()) 来标准化路径字符串。

### 34. [LOW] 重复计算行数
- **Category**: performance
- **Location**: ...roject\ai-code-reviewer\ai_review\git_reader.py:131
- **Issue**: 在 read_files_from_path 中，对每个文件都调用了 content.count('\n') 来计算行数。这个操作需要遍历整个字符串，而 content 本身已经包含了文件的所有行。如果文件很大，这个操作会浪费 CPU 时间。
- **Fix**: 在 _read_file_safe 中直接返回行数，或者使用 len(lines_list) 来计算行数，避免二次遍历。例如：在 _read_file_safe 中返回 (content, line_count) 元组。

### 35. [LOW] 不必要的字符串拼接
- **Category**: performance
- **Location**: ...roject\ai-code-reviewer\ai_review\git_reader.py:131
- **Issue**: 在 _read_file_safe 中，使用 ''.join(lines_list) 将行列表拼接成字符串。虽然 join 是高效的，但如果文件很大，这个操作仍然会消耗大量内存和时间。
- **Fix**: 如果后续处理不需要整个文件内容，可以考虑逐行处理文件，避免一次性加载整个文件到内存。例如，使用迭代器逐行读取和处理。

### 36. [LOW] 使用 rglob 遍历目录
- **Category**: performance
- **Location**: ...roject\ai-code-reviewer\ai_review\git_reader.py:123
- **Issue**: path.rglob('*') 会递归遍历所有子目录和文件，生成一个包含所有路径的列表。如果目录结构非常深或文件数量巨大，这个操作会消耗大量时间和内存。
- **Fix**: 如果不需要递归遍历所有子目录，可以使用 path.glob('*') 只遍历当前目录。如果需要递归，可以考虑使用 os.scandir 手动实现递归遍历，以更好地控制遍历过程。

### 37. [LOW] 模块文档字符串不够详细
- **Category**: style
- **Location**: ...\ai-code-reviewer\ai_review\prompts\__init__.py:1
- **Issue**: 文档字符串描述了每个维度的内容，但没有说明如何使用 DIMENSIONS 字典或如何扩展新的维度。对于新开发者来说，理解模块的扩展方式不够直观。
- **Fix**: 补充使用示例和扩展指南：
"""Prompt templates for the four review dimensions.

Each dimension has:
- A specialized SYSTEM_PROMPT with Few-Shot examples
- A build_user_prompt() function that formats the user message

Usage:
    system_prompt, build_fn = DIMENSIONS["bugs"]
    user_msg = build_fn(code, filename)

To add a new dimension:
    1. Create a new module under prompts/ (e.g., prompts/new_dim.py)
    2. Define SYSTEM_PROMPT and build_user_prompt() there
    3. Add an entry to DIMENSIONS and DIMENSION_LABELS
"""

### 38. [LOW] __all__ 中模块名重复暴露
- **Category**: style
- **Location**: ...\ai-code-reviewer\ai_review\prompts\__init__.py:23
- **Issue**: DIMENSIONS 和 DIMENSION_LABELS 已经包含了所有维度信息，同时又在 __all__ 中单独暴露 bugs、security 等模块。这会导致两种访问方式并存，增加维护成本。
- **Fix**: 考虑只暴露 DIMENSIONS 和 DIMENSION_LABELS，让用户通过字典访问：
__all__ = ["DIMENSIONS", "DIMENSION_LABELS"]
或者保持现状但添加注释说明两种方式的区别。

### 39. [LOW] 类型注解可以更精确
- **Category**: style
- **Location**: ...\ai-code-reviewer\ai_review\prompts\__init__.py:13
- **Issue**: Callable[[str, str], str] 虽然正确，但没有表达出参数的含义。使用 TypeAlias 可以让类型更自文档化。
- **Fix**: 定义类型别名：
from typing import TypeAlias

BuildPromptFn: TypeAlias = Callable[[str, str], str]  # (code, filename) -> prompt

DIMENSIONS: dict[str, tuple[str, BuildPromptFn]] = {...}

### 40. [LOW] 文档字符串格式不一致
- **Category**: style
- **Location**: ...-code-reviewer\ai_review\prompts\performance.py:3
- **Issue**: 模块级文档字符串使用双引号，而函数文档字符串使用单引号，风格不统一。PEP 257 建议统一使用双引号。
- **Fix**: 将模块级文档字符串改为单引号或统一使用双引号：
'''Performance & efficiency prompt — specialized system prompt + Few-Shot examples.

Focus: N+1 queries, unnecessary allocations, I/O bottlenecks, algorithmic complexity.
'''

### 41. [LOW] 字符串拼接使用 += 而非 join
- **Category**: style
- **Location**: ...-code-reviewer\ai_review\prompts\performance.py:5
- **Issue**: SYSTEM_PROMPT 使用多行字符串拼接（+=），虽然这里只有一次拼接，但作为性能审查的示例代码，应该展示最佳实践。
- **Fix**: 使用 join 或直接使用多行字符串：
SYSTEM_PROMPT = (
    "You are an expert performance engineer..."
    "Focus ONLY on performance..."
)

### 42. [LOW] 常量定义位置可优化
- **Category**: style
- **Location**: ...-code-reviewer\ai_review\prompts\performance.py:5
- **Issue**: SYSTEM_PROMPT 作为模块级常量定义在文件开头，但其中包含大量示例代码，导致文件过长。可以考虑将示例代码提取到单独的文件或常量中。
- **Fix**: 将 Few-Shot 示例提取到单独的常量或文件中：
FEW_SHOT_EXAMPLES = """..."""
SYSTEM_PROMPT = f"""...{FEW_SHOT_EXAMPLES}..."""

### 43. [LOW] 字符串字面量过长
- **Category**: style
- **Location**: ...-code-reviewer\ai_review\prompts\performance.py:5
- **Issue**: SYSTEM_PROMPT 字符串超过 1000 字符，虽然 Python 支持长字符串，但过长的字符串难以维护和阅读。
- **Fix**: 将长字符串拆分为多个逻辑部分，或使用文本文件存储：
with open('performance_prompt.txt', 'r') as f:
    SYSTEM_PROMPT = f.read()

### 44. [LOW] 函数文档字符串缺少参数说明
- **Category**: style
- **Location**: ...-code-reviewer\ai_review\prompts\performance.py:57
- **Issue**: build_user_prompt 函数的文档字符串只描述了返回值，没有说明参数 code 和 file_path 的用途和类型。
- **Fix**: 添加参数说明：
def build_user_prompt(code: str, file_path: str) -> str:
    """Build the user message with code to review.
    
    Args:
        code: The source code to be reviewed.
        file_path: The path of the file being reviewed.
        
    Returns:
        A formatted string containing the review request.
    """

### 45. [LOW] 函数体过于简单
- **Category**: style
- **Location**: ...-code-reviewer\ai_review\prompts\performance.py:57
- **Issue**: build_user_prompt 函数只有一行 return 语句，可能不需要单独封装为函数。但考虑到这是模块的公共 API，保留函数形式是合理的。
- **Fix**: 如果这个函数只在模块内部使用，可以考虑直接使用 f-string 而不封装函数。如果作为公共 API，当前设计是合理的。

### 46. [LOW] 函数名可更具体
- **Category**: style
- **Location**: ...-code-reviewer\ai_review\prompts\performance.py:57
- **Issue**: build_user_prompt 名称比较通用，没有体现这是用于性能审查的提示构建函数。
- **Fix**: 考虑更具体的名称：build_performance_review_prompt 或 format_performance_review_request

### 47. [LOW] f-string 中嵌入大段代码字符串
- **Category**: performance
- **Location**: ...\ai-code-reviewer\ai_review\prompts\security.py:60
- **Issue**: build_user_prompt 函数使用 f-string 将 code 和 file_path 嵌入到模板字符串中。如果 code 非常大（例如数万行），每次调用都会创建新的字符串对象，但这是必要的功能，无法避免。
- **Fix**: 如果 code 非常大，可以考虑使用生成器或流式处理，但当前场景下影响极小。

### 48. [LOW] 终端输出中描述和建议可能泄露敏感信息
- **Category**: security
- **Location**: ... project\ai-code-reviewer\ai_review\reporter.py:101
- **Issue**: 在print_terminal函数中，f.description和f.suggestion被截断为200字符后直接输出到终端。如果这些字段包含敏感信息（如内部路径、配置细节或凭证片段），可能会被旁观者看到。虽然截断降低了风险，但仍存在信息泄露的可能。
- **Fix**: 考虑在终端输出中对敏感信息进行过滤或脱敏处理，例如使用正则表达式替换常见的敏感模式（如密码、密钥等）。或者，仅在详细模式（如--verbose）下输出完整内容。

### 49. [LOW] _collect_stats 函数中多次遍历 results 列表
- **Category**: performance
- **Location**: ... project\ai-code-reviewer\ai_review\reporter.py:49
- **Issue**: 函数中先遍历一次 results 收集 all_findings，然后又遍历 all_findings 两次分别统计 severity 和 category。对于大量结果，可以合并为一次遍历。
- **Fix**: 合并为一次遍历：
for r in results:
    for f in r.findings:
        all_findings.append(f)
        severity_counts[f.severity] = severity_counts.get(f.severity, 0) + 1
        category_counts[f.category] = category_counts.get(f.category, 0) + 1
    total_tokens += r.token_usage
    total_cost += r.cost_estimate

### 50. [LOW] 字符串拼接构建 summary_lines
- **Category**: performance
- **Location**: ... project\ai-code-reviewer\ai_review\reporter.py:97
- **Issue**: 使用列表和 join 的方式已经不错，但 summary_lines 中使用了 f-string 拼接字符串，对于少量行影响极小。
- **Fix**: 当前方式已经足够高效，无需修改。

### 51. [LOW] print_terminal 中多次调用 console.print
- **Category**: performance
- **Location**: ... project\ai-code-reviewer\ai_review\reporter.py:115
- **Issue**: 每个 finding 都调用多次 console.print，对于大量 findings 会增加 I/O 开销。
- **Fix**: 可以先将所有输出内容收集到一个字符串中，然后一次性打印：
output_lines = []
for i, f in enumerate(all_findings, 1):
    output_lines.append(f"{i}. ...")
    ...
console.print('\n'.join(output_lines))

### 52. [LOW] Markdown 生成中字符串拼接
- **Category**: performance
- **Location**: ... project\ai-code-reviewer\ai_review\reporter.py:196
- **Issue**: 使用列表和 join 的方式是高效的，但 lines 列表在 append 过程中会多次扩容，对于大量 findings 可能产生少量内存分配开销。
- **Fix**: 可以预估 lines 的初始容量：lines = [] 改为 lines = [''] * estimated_size，但当前方式已经足够好。

### 53. [LOW] 重试等待策略可优化
- **Category**: performance
- **Location**: ... project\ai-code-reviewer\ai_review\reviewer.py:139
- **Issue**: 当前使用指数退避但上限为30秒，且每次重试前都调用time.sleep()阻塞。对于高并发场景，这会导致线程/协程被阻塞。虽然影响有限，但可以改进。
- **Fix**: 考虑使用异步sleep或更精细的退避策略。如果使用异步框架，替换为asyncio.sleep()。或者使用更激进的退避上限（如10秒）。

### 54. [LOW] 重复的hasattr检查
- **Category**: performance
- **Location**: ... project\ai-code-reviewer\ai_review\reviewer.py:173
- **Issue**: 第173-176行对usage对象重复调用hasattr检查prompt_tokens和completion_tokens。如果usage对象存在，这些属性通常也存在，每次调用hasattr都有微小开销。
- **Fix**: 简化检查：if usage: input_tokens = usage.prompt_tokens; output_tokens = usage.completion_tokens。或者使用getattr设置默认值：input_tokens = getattr(usage, 'prompt_tokens', 0)

### 55. [LOW] 列表预分配可优化
- **Category**: performance
- **Location**: ... project\ai-code-reviewer\ai_review\reviewer.py:198
- **Issue**: 第198行results = []后使用append逐个添加。虽然Python列表动态扩容已经优化，但如果已知文件数量，可以预分配容量：results = [None] * total。
- **Fix**: 改为：results = [None] * total，然后通过索引赋值：results[i-1] = result。这可以避免多次重新分配内存。

### 56. [LOW] 模块文档字符串位置正确但缺少详细描述
- **Category**: style
- **Location**: ...project\ai-code-reviewer\ai_review\streaming.py:1
- **Issue**: 模块级文档字符串虽然存在，但内容过于简短，没有说明模块的用途、使用场景或注意事项。
- **Fix**: 扩展模块文档字符串，例如："""Streaming output for real-time review progress. Provides a StreamPrinter class to display incremental progress during code review, including file-level and dimension-level status updates."""

### 57. [LOW] 私有函数定义在类之后，不符合常见组织惯例
- **Category**: style
- **Location**: ...project\ai-code-reviewer\ai_review\streaming.py:8
- **Issue**: 模块级辅助函数 `_short` 定义在类之后，但通常模块级辅助函数应放在类定义之前，以便读者先看到工具函数再看到使用它们的类。
- **Fix**: 将 `_short` 函数移到 `StreamPrinter` 类定义之前，或者将其作为类的静态方法。

### 58. [LOW] 硬编码的截断长度 50 应定义为常量
- **Category**: style
- **Location**: ...project\ai-code-reviewer\ai_review\streaming.py:17
- **Issue**: `_short(file_path, 50)` 中的数字 50 是一个 magic number，表示文件路径的最大显示长度。应定义为类常量或模块常量。
- **Fix**: 在类中定义常量：MAX_PATH_DISPLAY = 50，然后使用 `_short(file_path, self.MAX_PATH_DISPLAY)`

### 59. [LOW] error 方法在非 verbose 模式下仍会输出
- **Category**: style
- **Location**: ...project\ai-code-reviewer\ai_review\streaming.py:38
- **Issue**: 与其他方法不同，`error` 方法没有检查 `self.verbose` 标志，导致即使 verbose=False 也会打印警告信息。这可能是有意设计，但与其他方法的行为不一致。
- **Fix**: 如果希望错误信息始终显示，建议在文档字符串中说明；或者添加注释解释为什么 error 不受 verbose 控制。

### 60. [LOW] 私有函数 _short 缺少类型提示
- **Category**: style
- **Location**: ...project\ai-code-reviewer\ai_review\streaming.py:43
- **Issue**: `_short` 函数的参数和返回值都没有类型提示，降低了可读性和 IDE 支持。
- **Fix**: 添加类型提示：def _short(text: str, max_len: int) -> str:
