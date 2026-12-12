# Python 数学知识依赖分析系统 V1.0
零第三方依赖，Python 3.9+。运行：
\`\`\`bash
PYTHONPATH=src python -m knowledge_engine examples/initial_kb.json
PYTHONPATH=src python -m knowledge_engine examples/initial_kb.json -o reports/result.json
PYTHONPATH=src python -m knowledge_engine examples/initial_kb.json --explain G
python -m unittest discover -s tests -v
python tests/independent_verify.py examples/initial_kb.json
\`\`\`
输出路径必须不存在，拒绝覆盖。原始输入与派生输出分离。
核心语义、架构、测试说明见 \`docs/\`。
