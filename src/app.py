import json
import os
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 尝试导入可视化库
try:
    import networkx as nx
    import matplotlib.pyplot as plt
    from matplotlib.widgets import Button
    VISUALIZATION_AVAILABLE = True
except ImportError:
    VISUALIZATION_AVAILABLE = False
    print("警告：未安装networkx和matplotlib，可视化功能将不可用")
    print("请运行: pip install networkx matplotlib 来安装可视化库")

# 尝试导入Neo4j相关库
try:
    from py2neo import Graph, Node, Relationship
    from config.config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD
    
    # 尝试连接到Neo4j数据库
    try:
        graph = Graph(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        print("成功连接到Neo4j数据库")
        USING_REAL_NEO4J = True
    except Exception as e:
        print(f"无法连接到Neo4j数据库: {e}")
        print("使用模拟的图数据库实现")
        USING_REAL_NEO4J = False
except ImportError:
    print("未安装py2neo，使用模拟的图数据库实现")
    USING_REAL_NEO4J = False

# 模拟的图数据库实现
class MockGraph:
    def __init__(self):
        self.nodes = []
        self.relationships = []
        self.next_node_id = 1
    
    def delete_all(self):
        self.nodes = []
        self.relationships = []
        self.next_node_id = 1
    
    def create(self, obj):
        if hasattr(obj, 'labels'):
            # 是节点
            if not hasattr(obj, 'identity'):
                obj.identity = self.next_node_id
                self.next_node_id += 1
            self.nodes.append(obj)
        else:
            # 是关系
            self.relationships.append(obj)
    
    def push(self, node):
        # 模拟更新节点
        pass
    
    def run(self, query, **parameters):
        # 模拟Cypher查询
        if "MATCH (n) RETURN n" in query:
            return MockResult([{'n': node} for node in self.nodes])
        elif "MATCH (a)-[r]->(b) RETURN a, r, b" in query:
            return MockResult([{'a': rel.start_node, 'r': rel, 'b': rel.end_node} for rel in self.relationships])
        elif "MATCH (a)-[r]->(b) RETURN a, type(r) as rel_type, b" in query:
            return MockResult([{'a': rel.start_node, 'rel_type': rel.type, 'b': rel.end_node} for rel in self.relationships])
        return MockResult([])

class MockResult:
    def __init__(self, data):
        self._data = data
    
    def data(self):
        return self._data

# 如果没有Neo4j，使用模拟实现
if not USING_REAL_NEO4J:
    # 模拟Node和Relationship类
    class MockNode:
        def __init__(self, *labels, **properties):
            self.labels = set(labels)
            self._properties = properties
            self.identity = None
        
        def get(self, key, default=None):
            return self._properties.get(key, default)
        
        def __getitem__(self, key):
            return self._properties[key]
        
        def __setitem__(self, key, value):
            self._properties[key] = value
    
    class MockRelationship:
        def __init__(self, start_node, rel_type, end_node):
            self.start_node = start_node
            self.type = rel_type
            self.end_node = end_node
    
    # 替换真实的类
    Node = MockNode
    Relationship = MockRelationship
    graph = MockGraph()
    print("使用模拟的图数据库实现")

class KnowledgeGraph:
    def __init__(self):
        self.graph = graph
    
    def knowledge_representation(self):
        """知识表示：将图灵相关数据表示为图结构"""
        # 清空数据库
        self.graph.delete_all()
        
        # 读取数据
        with open('data/turing_data.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # 创建图灵节点
        turing = Node('Person', 
                      name=data['person']['name'],
                      birth_date=data['person']['birth_date'],
                      death_date=data['person']['death_date'],
                      birth_place=data['person']['birth_place'],
                      nationality=data['person']['nationality'],
                      occupation=', '.join(data['person']['occupation']),
                      description=data['person']['description'])
        self.graph.create(turing)
        
        # 创建时间线节点和关系
        for event in data['timeline']:
            event_node = Node('Event', 
                             name=event['event'],
                             year=event['year'])
            self.graph.create(event_node)
            relationship = Relationship(turing, 'PART_OF', event_node)
            self.graph.create(relationship)
        
        # 创建贡献节点和关系
        for contribution in data['contributions']:
            contribution_node = Node('Contribution', 
                                   name=contribution['name'],
                                   description=contribution['description'],
                                   year=contribution['year'])
            self.graph.create(contribution_node)
            relationship = Relationship(turing, 'MADE', contribution_node)
            self.graph.create(relationship)
        
        # 创建相关人物节点和关系
        for person in data['related_people']:
            person_node = Node('Person', 
                              name=person['name'],
                              description=person['description'])
            self.graph.create(person_node)
            relationship = Relationship(turing, person['relationship'], person_node)
            self.graph.create(relationship)
        
        # 创建相关事件节点和关系
        for event in data['related_events']:
            event_node = Node('Event', 
                             name=event['name'],
                             year=event['year'],
                             description=event['description'])
            self.graph.create(event_node)
            relationship = Relationship(turing, 'RELATED_TO', event_node)
            self.graph.create(relationship)
        
        # 创建概念节点和关系
        for concept in data['concepts']:
            concept_node = Node('Concept', 
                               name=concept['name'],
                               description=concept['description'])
            self.graph.create(concept_node)
            relationship = Relationship(turing, 'ASSOCIATED_WITH', concept_node)
            self.graph.create(relationship)
        
        print("知识表示完成！")
        print(f"创建了 {len(self.graph.nodes)} 个节点和 {len(self.graph.relationships)} 个关系")
    
    def knowledge_fusion(self, additional_data):
        """知识融合：融合额外的知识数据"""
        # 读取额外数据
        try:
            with open(additional_data, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except FileNotFoundError:
            print(f"文件 {additional_data} 不存在")
            return
        
        # 找到图灵节点
        turing = None
        for node in self.graph.nodes:
            if isinstance(node, Node) and 'Person' in node.labels and node.get('name') == 'Alan Turing':
                turing = node
                break
        
        if not turing:
            print("未找到图灵节点")
            return
        
        # 融合新的贡献
        if 'contributions' in data:
            for contribution in data['contributions']:
                # 检查是否已存在
                existing = None
                for node in self.graph.nodes:
                    if isinstance(node, Node) and 'Contribution' in node.labels and node.get('name') == contribution['name']:
                        existing = node
                        break
                if not existing:
                    contribution_node = Node('Contribution', 
                                           name=contribution['name'],
                                           description=contribution['description'],
                                           year=contribution['year'])
                    self.graph.create(contribution_node)
                    relationship = Relationship(turing, 'MADE', contribution_node)
                    self.graph.create(relationship)
        
        # 融合新的相关人物
        if 'related_people' in data:
            for person in data['related_people']:
                # 检查是否已存在
                existing = None
                for node in self.graph.nodes:
                    if isinstance(node, Node) and 'Person' in node.labels and node.get('name') == person['name']:
                        existing = node
                        break
                if not existing:
                    person_node = Node('Person', 
                                      name=person['name'],
                                      description=person['description'])
                    self.graph.create(person_node)
                    relationship = Relationship(turing, person['relationship'], person_node)
                    self.graph.create(relationship)
        
        print("知识融合完成！")
        print(f"现在有 {len(self.graph.nodes)} 个节点和 {len(self.graph.relationships)} 个关系")
    
    def entity_expansion(self, entity_type, expansion_data):
        """实体扩展：扩展指定类型的实体"""
        try:
            with open(expansion_data, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except FileNotFoundError:
            print(f"文件 {expansion_data} 不存在")
            return
        
        # 找到图灵节点
        turing = None
        for node in self.graph.nodes:
            if isinstance(node, Node) and 'Person' in node.labels and node.get('name') == 'Alan Turing':
                turing = node
                break
        
        if not turing:
            print("未找到图灵节点")
            return
        
        if 'entities' in data:
            for entity in data['entities']:
                # 检查是否已存在
                existing = None
                for node in self.graph.nodes:
                    if isinstance(node, Node) and entity_type in node.labels and node.get('name') == entity['name']:
                        existing = node
                        break
                if not existing:
                    entity_node = Node(entity_type, **entity)
                    self.graph.create(entity_node)
                    relationship = Relationship(turing, 'RELATED_TO', entity_node)
                    self.graph.create(relationship)
        
        print("实体扩展完成！")
        print(f"现在有 {len(self.graph.nodes)} 个节点和 {len(self.graph.relationships)} 个关系")
    
    def entity_disambiguation(self):
        """实体消岐：解决实体歧义问题"""
        # 查找可能存在歧义的人物实体
        people = []
        for node in self.graph.nodes:
            if isinstance(node, Node) and 'Person' in node.labels:
                people.append(node)
        
        # 简单的消岐策略：检查同名实体
        name_count = {}
        for person in people:
            name = person.get('name')
            if name in name_count:
                name_count[name] += 1
            else:
                name_count[name] = 1
        
        # 处理同名实体
        for name, count in name_count.items():
            if count > 1:
                entities = []
                for node in self.graph.nodes:
                    if isinstance(node, Node) and 'Person' in node.labels and node.get('name') == name:
                        entities.append(node)
                for i, entity in enumerate(entities):
                    # 添加唯一标识
                    entity['disambiguation_id'] = f"{name}_{i+1}"
                    self.graph.push(entity)
        
        print("实体消岐完成！")
        # 打印消岐结果
        for name, count in name_count.items():
            if count > 1:
                print(f"为 {name} 创建了 {count} 个唯一标识")

    def relationship_extraction(self, text):
        """关系抽取：从文本中抽取实体和关系"""
        print("\n开始关系抽取...")
        
        # 增强的关系抽取规则
        # 支持更复杂的实体名称和更多的关系类型
        
        # 预定义的实体和关系模式
        patterns = [
            # 人物-关系-人物（支持全名）
            (r'(\w+\s+\w+|\w+)\s+(was|is|worked with|collaborated with|worked alongside|teamed with)\s+(\w+\s+\w+|\w+)', 'Person', 'Relationship', 'Person'),
            # 人物-关系-贡献（支持复杂名称）
            (r'(\w+\s+\w+|\w+)\s+(invented|developed|created|made|designed|built)\s+(\w+\s+\w+|\w+)(?:\s+\w+)*', 'Person', 'MADE', 'Contribution'),
            # 人物-关系-事件（支持复杂名称）
            (r'(\w+\s+\w+|\w+)\s+(participated in|was part of|joined|took part in|was involved in)\s+(\w+\s+\w+|\w+)(?:\s+\w+)*', 'Person', 'PART_OF', 'Event'),
            # 人物-关系-概念（支持复杂名称）
            (r'(\w+\s+\w+|\w+)\s+(is associated with|worked on|studied|researched)\s+(\w+\s+\w+|\w+)(?:\s+\w+)*', 'Person', 'ASSOCIATED_WITH', 'Concept'),
            # 人物-关系-时间
            (r'(\w+\s+\w+|\w+)\s+(was born in|died in|lived in)\s+(\d{4})', 'Person', 'LIVED_IN', 'Event'),
            # 人物-关系-地点
            (r'(\w+\s+\w+|\w+)\s+(was born in|lived in|worked in)\s+(\w+\s+\w+|\w+)(?:\s+\w+)*', 'Person', 'LOCATED_IN', 'Event')
        ]
        
        import re
        extracted_relationships = []
        
        # 找到图灵节点
        turing = None
        try:
            # 尝试使用Cypher查询找到图灵节点
            from py2neo import NodeMatcher
            matcher = NodeMatcher(self.graph)
            turing = matcher.match('Person', name='Alan Turing').first()
        except Exception as e:
            # 如果Cypher查询失败，使用遍历方式
            for node in self.graph.nodes:
                if hasattr(node, 'labels') and 'Person' in node.labels and hasattr(node, 'get') and node.get('name') == 'Alan Turing':
                    turing = node
                    break
        
        if not turing:
            print("未找到图灵节点")
            return
        
        # 标准化实体名称
        def normalize_entity_name(name):
            """标准化实体名称"""
            return name.title().strip()
        
        # 应用模式匹配
        for pattern, source_type, rel_type, target_type in patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                source_name, _, target_name = match.groups()
                source_name = normalize_entity_name(source_name)
                target_name = normalize_entity_name(target_name)
                
                # 检查源节点是否为图灵
                if source_name.lower() in ['alan', 'turing', 'alan turing']:
                    source_node = turing
                else:
                    # 检查源节点是否已存在
                    source_node = None
                    try:
                        # 尝试使用Cypher查询
                        from py2neo import NodeMatcher
                        matcher = NodeMatcher(self.graph)
                        source_node = matcher.match(source_type).where(f"_.name =~ '(?i).*{source_name}.*'").first()
                    except Exception as e:
                        # 如果Cypher查询失败，使用遍历方式
                        for node in self.graph.nodes:
                            if hasattr(node, 'labels') and source_type in node.labels and hasattr(node, 'get'):
                                node_name = node.get('name', '').lower()
                                if source_name.lower() in node_name or node_name in source_name.lower():
                                    source_node = node
                                    break
                    # 如果不存在，创建新节点
                    if not source_node:
                        source_node = Node(source_type, name=source_name)
                        self.graph.create(source_node)
                
                # 检查目标节点是否已存在
                target_node = None
                try:
                    # 尝试使用Cypher查询
                    from py2neo import NodeMatcher
                    matcher = NodeMatcher(self.graph)
                    target_node = matcher.match(target_type).where(f"_.name =~ '(?i).*{target_name}.*'").first()
                except Exception as e:
                    # 如果Cypher查询失败，使用遍历方式
                    for node in self.graph.nodes:
                        if hasattr(node, 'labels') and target_type in node.labels and hasattr(node, 'get'):
                            node_name = node.get('name', '').lower()
                            if target_name.lower() in node_name or node_name in target_name.lower():
                                target_node = node
                                break
                # 如果不存在，创建新节点
                if not target_node:
                    target_node = Node(target_type, name=target_name)
                    self.graph.create(target_node)
                
                # 检查关系是否已存在
                relationship_exists = False
                try:
                    # 尝试使用Cypher查询
                    from py2neo import RelationshipMatcher
                    rel_matcher = RelationshipMatcher(self.graph)
                    relationships = list(rel_matcher.match(nodes=[source_node, target_node], r_type=rel_type))
                    relationship_exists = len(relationships) > 0
                except Exception as e:
                    # 如果Cypher查询失败，使用遍历方式
                    for rel in self.graph.relationships:
                        if (hasattr(rel, 'start_node') and rel.start_node == source_node and 
                            hasattr(rel, 'end_node') and rel.end_node == target_node and 
                            hasattr(rel, 'type') and rel.type == rel_type):
                            relationship_exists = True
                            break
                
                # 如果关系不存在，创建新关系
                if not relationship_exists:
                    relationship = Relationship(source_node, rel_type, target_node)
                    self.graph.create(relationship)
                    extracted_relationships.append((source_name, rel_type, target_name))
        
        print(f"关系抽取完成！从文本中抽取了 {len(extracted_relationships)} 个关系")
        for source, rel, target in extracted_relationships:
            print(f"{source} -[{rel}]-> {target}")
        
        return extracted_relationships
    
    def visualize(self, show_labels=True):
        """可视化知识图谱"""
        if not VISUALIZATION_AVAILABLE:
            print("可视化功能不可用，请安装networkx和matplotlib")
            return
        
        print("\n正在生成知识图谱可视化...")
        
        # 创建NetworkX图
        G = nx.DiGraph()
        
        # 添加节点
        node_colors = {}
        node_size = {}
        node_name_map = {}
        node_counter = 0
        
        # 统计节点数量
        node_count = 0
        try:
            # 尝试使用Cypher查询获取所有节点
            print("尝试使用Cypher查询获取节点...")
            nodes = self.graph.run("MATCH (n) RETURN n").data()
            print(f"Cypher查询获取到 {len(nodes)} 个节点")
            
            for record in nodes:
                node = record['n']
                node_count += 1
                # 获取节点名称和标签
                name = getattr(node, 'get', lambda x, y: y)("name", f"Node_{node_counter}")
                labels = list(getattr(node, 'labels', []))
                
                # 确保节点名称唯一
                if name in node_name_map:
                    unique_name = f"{name}_{node_counter}"
                    node_counter += 1
                else:
                    unique_name = name
                node_name_map[unique_name] = True
                G.add_node(unique_name)
                
                # 根据节点类型设置颜色
                if 'Person' in labels:
                    node_colors[unique_name] = '#3498db'  # 蓝色
                    node_size[unique_name] = 3000
                elif 'Event' in labels:
                    node_colors[unique_name] = '#e74c3c'  # 红色
                    node_size[unique_name] = 2000
                elif 'Contribution' in labels:
                    node_colors[unique_name] = '#27ae60'  # 绿色
                    node_size[unique_name] = 2500
                elif 'Concept' in labels:
                    node_colors[unique_name] = '#f39c12'  # 橙色
                    node_size[unique_name] = 2000
                else:
                    node_colors[unique_name] = '#95a5a6'  # 灰色
                    node_size[unique_name] = 1500
        except Exception as e:
            # 如果Cypher查询失败，使用遍历方式
            print(f"使用Cypher查询节点失败: {e}")
            print("使用遍历方式获取节点")
            
            for node in self.graph.nodes:
                if hasattr(node, 'labels') and hasattr(node, 'get'):
                    node_count += 1
                    name = node.get('name', f"Node_{node_counter}")
                    labels = list(node.labels) if node.labels else []
                    
                    # 确保节点名称唯一
                    if name in node_name_map:
                        unique_name = f"{name}_{node_counter}"
                        node_counter += 1
                    else:
                        unique_name = name
                    node_name_map[unique_name] = True
                    G.add_node(unique_name)
                    
                    # 根据节点类型设置颜色
                    if 'Person' in labels:
                        node_colors[unique_name] = '#3498db'  # 蓝色
                        node_size[unique_name] = 3000
                    elif 'Event' in labels:
                        node_colors[unique_name] = '#e74c3c'  # 红色
                        node_size[unique_name] = 2000
                    elif 'Contribution' in labels:
                        node_colors[unique_name] = '#27ae60'  # 绿色
                        node_size[unique_name] = 2500
                    elif 'Concept' in labels:
                        node_colors[unique_name] = '#f39c12'  # 橙色
                        node_size[unique_name] = 2000
                    else:
                        node_colors[unique_name] = '#95a5a6'  # 灰色
                        node_size[unique_name] = 1500
        
        print(f"添加了 {node_count} 个节点到可视化图中")
        
        # 添加关系
        edge_labels = {}
        edge_count = 0
        try:
            # 尝试使用Cypher查询获取所有关系，直接返回关系类型
            print("尝试使用Cypher查询获取关系...")
            # 修改Cypher查询，直接返回关系类型
            relationships = self.graph.run("MATCH (a)-[r]->(b) RETURN a, type(r) as rel_type, b").data()
            print(f"Cypher查询获取到 {len(relationships)} 个关系")
            
            for record in relationships:
                a = record['a']
                rel_type = record.get('rel_type', 'UNKNOWN')
                b = record['b']
                
                try:
                    source_name = getattr(a, 'get', lambda x, y: y)("name", f"Node_{id(a)}")
                    target_name = getattr(b, 'get', lambda x, y: y)("name", f"Node_{id(b)}")
                    
                    # 确保使用唯一的节点名称
                    source_unique = source_name if source_name in node_name_map else f"{source_name}_{node_counter}"
                    target_unique = target_name if target_name in node_name_map else f"{target_name}_{node_counter}"
                    
                    if source_unique in G.nodes() and target_unique in G.nodes():
                        G.add_edge(source_unique, target_unique)
                        # 确保关系类型是字符串
                        rel_type = str(rel_type) if rel_type else 'UNKNOWN'
                        edge_labels[(source_unique, target_unique)] = rel_type
                        edge_count += 1
                except Exception as e:
                    print(f"添加关系时出错: {e}")
        except Exception as e:
            # 如果Cypher查询失败，使用遍历方式
            print(f"使用Cypher查询关系失败: {e}")
            print("使用遍历方式获取关系")
            
            for rel in self.graph.relationships:
                if hasattr(rel, 'start_node') and hasattr(rel, 'end_node'):
                    try:
                        source_name = rel.start_node.get('name', f"Node_{id(rel.start_node)}") if hasattr(rel.start_node, 'get') else f"Node_{id(rel.start_node)}"
                        target_name = rel.end_node.get('name', f"Node_{id(rel.end_node)}") if hasattr(rel.end_node, 'get') else f"Node_{id(rel.end_node)}"
                        
                        # 确保使用唯一的节点名称
                        source_unique = source_name if source_name in node_name_map else f"{source_name}_{node_counter}"
                        target_unique = target_name if target_name in node_name_map else f"{target_name}_{node_counter}"
                        
                        if source_unique in G.nodes() and target_unique in G.nodes():
                            G.add_edge(source_unique, target_unique)
                            # 尝试获取关系类型
                            rel_type = 'UNKNOWN'
                            try:
                                # 对于模拟关系对象，直接获取type属性
                                if hasattr(rel, 'type'):
                                    rel_type = rel.type
                                    # 如果是字符串，直接使用
                                    if isinstance(rel_type, str):
                                        pass
                                    # 如果是可调用对象，尝试调用
                                    elif callable(rel_type):
                                        try:
                                            rel_type = rel_type()
                                        except Exception:
                                            pass
                                    # 转换为字符串
                                    rel_type = str(rel_type)
                            except Exception as e:
                                print(f"获取关系类型时出错: {e}")
                            # 确保关系类型是字符串
                            rel_type = str(rel_type) if rel_type else 'UNKNOWN'
                            edge_labels[(source_unique, target_unique)] = rel_type
                            edge_count += 1
                    except Exception as e:
                        print(f"添加关系时出错: {e}")
        
        print(f"添加了 {edge_count} 个关系到可视化图中")
        
        # 检查图是否为空
        if G.number_of_nodes() == 0:
            print("警告：可视化图为空，没有节点被添加")
            return
        
        # 绘制图形
        plt.figure(figsize=(20, 16))  # 增加图形大小
        
        # 使用Spring布局算法，调整参数减少节点重合
        try:
            # 增加k值以增大节点间距，增加iterations以获得更好的布局
            pos = nx.spring_layout(G, k=0.5, iterations=100)
        except Exception:
            try:
                pos = nx.kamada_kawai_layout(G)
            except Exception:
                pos = nx.circular_layout(G)
        
        # 减小节点大小，避免重合
        scaled_node_sizes = [node_size.get(node, 1500) * 0.7 for node in G.nodes()]
        
        # 绘制节点
        nx.draw_networkx_nodes(G, pos, 
                             node_color=[node_colors.get(node, '#95a5a6') for node in G.nodes()],
                             node_size=scaled_node_sizes,
                             alpha=0.8)
        
        # 绘制边，增加可见性
        nx.draw_networkx_edges(G, pos, 
                             edge_color='#333333',  # 使用深色，增加对比度
                             width=2.5,  # 增加边的宽度
                             arrows=True,
                             arrowstyle='->',
                             alpha=0.8,  # 增加透明度
                             edge_cmap=plt.cm.Blues)
        
        # 绘制节点标签，调整字体大小和位置以避免重叠
        if show_labels:
            nx.draw_networkx_labels(G, pos, 
                                  font_size=8,  # 减小字体大小
                                  font_weight='normal',
                                  verticalalignment='center',
                                  horizontalalignment='center',
                                  bbox=dict(facecolor='white', alpha=0.5, boxstyle='round,pad=0.3'))  # 添加背景框
        
        # 绘制边标签，只显示部分重要关系的标签
        if show_labels:
            # 只显示频率较高的关系类型标签，减少标签数量
            important_edges = {}
            edge_type_count = {}
            
            # 统计每种关系类型的出现次数
            for (u, v), rel_type in edge_labels.items():
                edge_type_count[rel_type] = edge_type_count.get(rel_type, 0) + 1
            
            # 只显示出现次数大于1的关系类型，或者关键关系类型
            for (u, v), rel_type in edge_labels.items():
                if edge_type_count.get(rel_type, 0) > 1 or rel_type in ['PART_OF', 'MADE', 'ASSOCIATED_WITH']:
                    important_edges[(u, v)] = rel_type
            
            # 绘制重要边的标签
            if important_edges:
                nx.draw_networkx_edge_labels(G, pos, 
                                           edge_labels=important_edges,
                                           font_size=6,  # 减小字体大小
                                           font_color='#333333',
                                           bbox=dict(facecolor='white', alpha=0.5, boxstyle='round,pad=0.2'))
        
        # 添加图例
        legend_elements = [
            plt.Line2D([0], [0], marker='o', color='w', label='Person', 
                      markerfacecolor='#3498db', markersize=15),
            plt.Line2D([0], [0], marker='o', color='w', label='Event', 
                      markerfacecolor='#e74c3c', markersize=15),
            plt.Line2D([0], [0], marker='o', color='w', label='Contribution', 
                      markerfacecolor='#27ae60', markersize=15),
            plt.Line2D([0], [0], marker='o', color='w', label='Concept', 
                      markerfacecolor='#f39c12', markersize=15)
        ]
        plt.legend(handles=legend_elements, loc='upper right')
        
        # 添加标题
        plt.title('图灵知识图谱', fontsize=16, fontweight='bold')
        
        # 调整布局
        plt.tight_layout()
        
        # 显示图形
        plt.show()
    
    def export_to_graphml(self, filename='knowledge_graph.graphml'):
        """导出知识图谱为GraphML格式"""
        import xml.etree.ElementTree as ET
        
        # 创建根元素
        graphml = ET.Element('graphml', xmlns='http://graphml.graphdrawing.org/xmlns')
        
        # 添加节点类型属性
        node_label_key = ET.SubElement(graphml, 'key', {
            'id': 'node_label',
            'for': 'node',
            'attr.name': 'label',
            'attr.type': 'string'
        })
        node_name_key = ET.SubElement(graphml, 'key', {
            'id': 'node_name',
            'for': 'node',
            'attr.name': 'name',
            'attr.type': 'string'
        })
        node_description_key = ET.SubElement(graphml, 'key', {
            'id': 'node_description',
            'for': 'node',
            'attr.name': 'description',
            'attr.type': 'string'
        })
        
        # 添加关系类型属性
        edge_type_key = ET.SubElement(graphml, 'key', {
            'id': 'edge_type',
            'for': 'edge',
            'attr.name': 'type',
            'attr.type': 'string'
        })
        
        # 创建图元素
        graph = ET.SubElement(graphml, 'graph', id='G', edgedefault='directed')
        
        # 添加节点
        node_id_map = {}
        node_counter = 0
        
        try:
            # 尝试使用Cypher查询获取所有节点
            nodes = self.graph.run("MATCH (n) RETURN n").data()
            print(f"查询到 {len(nodes)} 个节点")
            
            for record in nodes:
                node = record['n']
                node_id = f"n{node_counter}"
                node_id_map[node.identity] = node_id
                node_counter += 1
                
                node_elem = ET.SubElement(graph, 'node', id=node_id)
                labels = list(node.labels) if node.labels else []
                ET.SubElement(node_elem, 'data', key='node_label').text = labels[0] if labels else 'Unknown'
                ET.SubElement(node_elem, 'data', key='node_name').text = node.get('name', '')
                ET.SubElement(node_elem, 'data', key='node_description').text = node.get('description', '')
        except Exception as e:
            # 如果Cypher查询失败，使用遍历方式
            print(f"使用Cypher查询节点失败: {e}")
            print("使用遍历方式获取节点")
            for node in self.graph.nodes:
                if hasattr(node, 'labels') and hasattr(node, 'get'):
                    node_id = f"n{node_counter}"
                    # 使用节点的id或哈希值作为唯一标识
                    node_key = getattr(node, 'identity', id(node))
                    node_id_map[node_key] = node_id
                    node_counter += 1
                    
                    node_elem = ET.SubElement(graph, 'node', id=node_id)
                    labels = list(node.labels) if node.labels else []
                    ET.SubElement(node_elem, 'data', key='node_label').text = labels[0] if labels else 'Unknown'
                    ET.SubElement(node_elem, 'data', key='node_name').text = node.get('name', '')
                    ET.SubElement(node_elem, 'data', key='node_description').text = node.get('description', '')
        
        # 添加关系
        edge_counter = 0
        try:
            # 尝试使用Cypher查询获取所有关系
            relationships = self.graph.run("MATCH (a)-[r]->(b) RETURN a, r, b").data()
            print(f"查询到 {len(relationships)} 个关系")
            
            for record in relationships:
                a = record['a']
                r = record['r']
                b = record['b']
                
                if a.identity in node_id_map and b.identity in node_id_map:
                    edge_id = f"e{edge_counter}"
                    source_id = node_id_map[a.identity]
                    target_id = node_id_map[b.identity]
                    
                    edge_elem = ET.SubElement(graph, 'edge', id=edge_id, source=source_id, target=target_id)
                    # 确保关系类型是字符串
                    rel_type = str(r.type) if callable(getattr(r, 'type', None)) else getattr(r, 'type', 'UNKNOWN')
                    ET.SubElement(edge_elem, 'data', key='edge_type').text = rel_type
                    edge_counter += 1
        except Exception as e:
            # 如果Cypher查询失败，使用遍历方式
            print(f"使用Cypher查询关系失败: {e}")
            print("使用遍历方式获取关系")
            for rel in self.graph.relationships:
                if hasattr(rel, 'start_node') and hasattr(rel, 'end_node'):
                    # 获取源节点和目标节点的标识
                    start_key = getattr(rel.start_node, 'identity', id(rel.start_node))
                    end_key = getattr(rel.end_node, 'identity', id(rel.end_node))
                    
                    if start_key in node_id_map and end_key in node_id_map:
                        edge_id = f"e{edge_counter}"
                        source_id = node_id_map[start_key]
                        target_id = node_id_map[end_key]
                        
                        edge_elem = ET.SubElement(graph, 'edge', id=edge_id, source=source_id, target=target_id)
                        # 确保关系类型是字符串
                        rel_type = str(rel.type) if callable(getattr(rel, 'type', None)) else getattr(rel, 'type', 'UNKNOWN')
                        ET.SubElement(edge_elem, 'data', key='edge_type').text = rel_type
                        edge_counter += 1
        
        # 写入文件
        tree = ET.ElementTree(graphml)
        tree.write(filename, encoding='utf-8', xml_declaration=True)
        
        print(f"\n知识图谱已导出为 {filename}")
        print("你可以使用Gephi等工具打开此文件进行可视化查看")

if __name__ == '__main__':
    kg = KnowledgeGraph()
    # 执行知识表示
    kg.knowledge_representation()
    # 执行实体消岐
    kg.entity_disambiguation()
    
    # 执行关系抽取
    sample_text = """
    Alan Turing developed the Turing Machine. He worked with Joan Clarke at Bletchley Park.
    Turing was part of World War II. He is associated with Artificial Intelligence.
    """
    kg.relationship_extraction(sample_text)
    
    # 展示知识图谱统计信息
    print(f"\n知识图谱统计：")
    print(f"总节点数：{len(kg.graph.nodes)}")
    print(f"总关系数：{len(kg.graph.relationships)}")
    
    # 按类型统计节点
    node_types = {}
    for node in kg.graph.nodes:
        if isinstance(node, Node):
            labels = list(node.labels) if node.labels else []
            if labels:
                label = labels[0]
                if label in node_types:
                    node_types[label] += 1
                else:
                    node_types[label] = 1
    
    print("\n节点类型分布：")
    for label, count in node_types.items():
        print(f"{label}: {count}")
    
    # 按类型统计关系
    rel_types = {}
    for rel in kg.graph.relationships:
        if isinstance(rel, Relationship):
            rel_type = rel.type
            if rel_type in rel_types:
                rel_types[rel_type] += 1
            else:
                rel_types[rel_type] = 1
    
    print("\n关系类型分布：")
    for rel_type, count in rel_types.items():
        print(f"{rel_type}: {count}")
    
    # 可视化知识图谱
    kg.visualize()

