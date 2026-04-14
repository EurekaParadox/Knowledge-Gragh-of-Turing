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
- NetworkX (可选，用于可视化)
- Matplotlib (可选，用于可视化)

## 核心功能

1. 知识表示：将图灵相关数据表示为图结构，包括人物、事件、贡献、概念等实体及其关系
2. 知识融合：融合额外的知识数据，扩展知识图谱
3. 实体扩展：扩展指定类型的实体，丰富知识图谱内容
4. 实体消岐：解决实体歧义问题，提高知识图谱的准确性
5. 关系抽取：从文本中自动抽取实体和关系
6. 可视化：提供知识图谱的可视化展示

## 安装指南

### 1. 安装Python

从[Python官网](https://www.python.org/downloads/)下载并安装Python 3.8或更高版本。

### 2. 安装Neo4j

#### 方法一：使用Neo4j Desktop (推荐)

1. 从[Neo4j官网](https://neo4j.com/download/)下载Neo4j Desktop
2. 安装并启动Neo4j Desktop
3. 创建一个新的数据库实例
4. 设置密码为 `password` (或在config/config.py中修改配置)
5. 启动数据库实例

#### 方法二：使用Neo4j Community Edition

1. 从[Neo4j官网](https://neo4j.com/download-center/#community)下载Neo4j Community Edition
2. 解压到本地目录
3. 进入bin目录，运行以下命令启动数据库：
   - Windows: `neo4j console`
   - Linux/Mac: `./neo4j console`
4. 打开浏览器访问 http://localhost:7474
5. 登录（默认用户名：neo4j，默认密码：neo4j）
6. 修改密码为 `password`

### 3. 安装项目依赖

```bash
pip install -r requirements.txt
```

### 4. 运行项目

```bash
python src/app.py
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

### 5. 关系抽取

可以通过调用`relationship_extraction`方法从文本中抽取实体和关系：

```python
kg = KnowledgeGraph()
text = "Alan Turing developed the Turing Machine."
kg.relationship_extraction(text)
```

### 6. 可视化

运行脚本时会自动生成知识图谱的可视化窗口，展示实体和关系。
