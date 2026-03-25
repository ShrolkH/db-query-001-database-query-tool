# instructions

## code review command

帮我参照@.claude/commands/speckit.specify.md的结构，think ultra hard,构建一个对python和typescript代码进行代码深度审查的command，放在@.claude/commands下。
主要考虑以下方面：

- 架构和设计：是否考虑python和typescript的架构和设计的最佳实践？是否有清晰的接口设计？是否考虑一定程度的可扩展性？
- KISS原则
- 代码质量：DRY、YAGNI、SOLID, etc. 函数原则上不超过150行，参数原则上不超过7个。
- 使用builder模式