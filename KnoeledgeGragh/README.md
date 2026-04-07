# 图灵知识图谱

关于阿兰·图灵（Alan Turing）的知识图谱项目。

## 项目结构

- `data/` - 数据文件
- `src/` - 源代码
- `config/` - 配置文件
- `docs/` - 文档

## 技术栈

- Python 3.8+
- Neo4j - 图数据库
- PyNeo4j - Python驱动

## 核心功能

1. 知识表示：将图灵相关数据表示为图结构，包括人物、事件、贡献、概念等实体及其关系
2. 知识融合：融合额外的知识数据，扩展知识图谱
3. 实体扩展：扩展指定类型的实体，丰富知识图谱内容
4. 实体消岐：解决实体歧义问题，提高知识图谱的准确性

```

## 使用方法

### 1. 知识表示

运行脚本时会自动执行知识表示，将data/turing_data.json中的数据导入到Neo4j数据库中。

### 2. 知识融合

可以通过调用`knowledge_fusion`方法融合额外的知识数据：

```python
kg = KnowledgeGraph()
kg.knowledge_fusion('data/additional_data.json')
```

### 3. 实体扩展

可以通过调用`entity_expansion`方法扩展指定类型的实体：

```python
kg = KnowledgeGraph()
kg.entity_expansion('Concept', 'data/concept_expansion.json')
```

### 4. 实体消岐

运行脚本时会自动执行实体消岐，处理可能存在的同名实体歧义。
