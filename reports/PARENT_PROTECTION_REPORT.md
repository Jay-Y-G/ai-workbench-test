# V1.1.1 父版本保护报告

## 1. 检查点哈希

| 检查点 | SHA-256 | 结果 |
|---|---|---|
| 原始 V1.0 ZIP | `fcd24944959a11f855d389cf9b1d00104e13c4bd408cd4606149881b940c5095` | 与 V1.0 原 manifest 一致 |
| 原始 V1.1 ZIP | `32709d287bc22bf1c7196811ac689cd6919ff6df392609910a3cb050f75f884f` | V1.1.1 内检查点逐字节复制，与原始交付包一致 |

V1.0 检查点 ZIP 本体未重新打包或修改。V1.1 检查点是原始 V1.1 发布 ZIP 的逐字节副本；两个 ZIP 的 SHA-256 与各自 manifest 一致。

## 2. V1.0 活动树保护

将 V1.0 检查点内 18 个文件与 V1.1.1 活动树对应文件逐项 SHA-256 比对：

- 17/18 个文件逐字节一致。
- 唯一差异是根目录 `pyproject.toml`：为修复 D3，项目发行版本改为 1.1.1，并把 `knowledge_engine_v11` 纳入 wheel 包发现/打包配置。
- 该差异仅限发行构建元数据；V1.0 原始 `pyproject.toml` 仍完整保存在未修改的 V1.0 checkpoint ZIP 中。
- V1.0 原始 `README.md` 已恢复为与检查点逐字节一致。
- 无其他意外差异或缺失文件。

V1.0 源码、数据、原测试、独立验证器均逐字节一致。特别是 `src/knowledge_engine/` 下原始模块未改动，`examples/initial_kb.json` 未改动，`tests/independent_verify.py` 未改动。

## 3. V1.1 完整检查点与独立验证器

- 原始 V1.1 完整发布 ZIP 作为 `checkpoints/knowledge_dependency_system_v1.1.zip` 保留，字节级哈希与原始 ZIP 相同。
- `v1_1/tests/independent_v11_verify.py` 与原 V1.1 ZIP 中版本 SHA-256 一致，未修改。
- 原 `v1_1/tests/test_advanced.py` 未修改。
- V1.1 原始实现可从检查点 ZIP 中恢复；V1.1.1 活动树中的 `advanced.py` 和 `__init__.py` 是缺陷修复版本，不覆盖检查点内容。

## 4. V1.1.1 新增内容

新增/修改范围限定为：

- V1.1.1 修复后的高级 API 实现及版本元数据。
- 新增 `test_hardening.py` 回归测试。
- 新增发布说明、缺陷清单、实际测试报告与本父版本保护报告。
- 更新根项目构建元数据以生成完整的 1.1.1 wheel。

未删除或替换 V1.0/V1.1 检查点，未修改原有独立验证器。

## 5. 结论

**父版本保护通过（附带明确的构建元数据差异）。** 两个原始版本的完整 ZIP 检查点均保持原样；V1.0 活动树 17/18 文件逐字节一致，唯一有意修改项是根 `pyproject.toml`，用于完成 V1.1.1 正常打包。V1.0 与 V1.1 独立验证器均保持原样并在 V1.1.1 测试中实际运行通过。
