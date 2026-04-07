import json
import os
import sys

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 模拟Neo4j的Node和Relationship类
class Node:
    def __init__(self, label, **properties):
        self.label = label
        self.properties = properties
        self.id = id(self)

class Relationship:
    def __init__(self, start_node, type, end_node):
        self.start_node = start_node
        self.type = type
        self.end_node = end_node

# 模拟Graph类
class Graph:
    def __init__(self):
        self.nodes = []
        self.relationships = []
    
    def delete_all(self):
        self.nodes = []
        self.relationships = []
    
    def create(self, entity):
        if isinstance(entity, Node):
            self.nodes.append(entity)
        elif isinstance(entity, Relationship):
            self.relationships.append(entity)
    
    def push(self, node):
        # 模拟更新节点
        pass
    
    def nodes(self):
        return self
    
    def match(self, label, **properties):
        return NodeMatcher(self, label, properties)

class NodeMatcher:
    def __init__(self, graph, label, properties):
        self.graph = graph
        self.label = label
        self.properties = properties
    
    def first(self):
        for node in self.graph.nodes:
            if node.label == self.label:
                match = True
                for key, value in self.properties.items():
                    if node.properties.get(key) != value:
                        match = False
                        break
                if match:
                    return node
        return None
    
    def all(self):
        result = []
        for node in self.graph.nodes:
            if node.label == self.label:
                match = True
                for key, value in self.properties.items():
                    if node.properties.get(key) != value:
                        match = False
                        break
                if match:
                    result.append(node)
        return result

# 创建模拟图数据库
graph = Graph()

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
            if node.label == 'Person' and node.properties.get('name') == 'Alan Turing':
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
                    if node.label == 'Contribution' and node.properties.get('name') == contribution['name']:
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
                    if node.label == 'Person' and node.properties.get('name') == person['name']:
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
            if node.label == 'Person' and node.properties.get('name') == 'Alan Turing':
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
                    if node.label == entity_type and node.properties.get('name') == entity['name']:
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
            if node.label == 'Person':
                people.append(node)
        
        # 简单的消岐策略：检查同名实体
        name_count = {}
        for person in people:
            name = person.properties.get('name')
            if name in name_count:
                name_count[name] += 1
            else:
                name_count[name] = 1
        
        # 处理同名实体
        for name, count in name_count.items():
            if count > 1:
                entities = []
                for node in self.graph.nodes:
                    if node.label == 'Person' and node.properties.get('name') == name:
                        entities.append(node)
                for i, entity in enumerate(entities):
                    # 添加唯一标识
                    entity.properties['disambiguation_id'] = f"{name}_{i+1}"
        
        print("实体消岐完成！")
        # 打印消岐结果
        for name, count in name_count.items():
            if count > 1:
                print(f"为 {name} 创建了 {count} 个唯一标识")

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
        for i, node in enumerate(self.graph.nodes):
            node_id = f"n{i}"
            node_id_map[node] = node_id
            
            node_elem = ET.SubElement(graph, 'node', id=node_id)
            ET.SubElement(node_elem, 'data', key='node_label').text = node.label
            ET.SubElement(node_elem, 'data', key='node_name').text = node.properties.get('name', '')
            ET.SubElement(node_elem, 'data', key='node_description').text = node.properties.get('description', '')
        
        # 添加关系
        for i, rel in enumerate(self.graph.relationships):
            edge_id = f"e{i}"
            source_id = node_id_map[rel.start_node]
            target_id = node_id_map[rel.end_node]
            
            edge_elem = ET.SubElement(graph, 'edge', id=edge_id, source=source_id, target=target_id)
            ET.SubElement(edge_elem, 'data', key='edge_type').text = rel.type
        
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
    # 展示知识图谱统计信息
    print(f"\n知识图谱统计：")
    print(f"总节点数：{len(kg.graph.nodes)}")
    print(f"总关系数：{len(kg.graph.relationships)}")
    
    # 按类型统计节点
    node_types = {}
    for node in kg.graph.nodes:
        if node.label in node_types:
            node_types[node.label] += 1
        else:
            node_types[node.label] = 1
    
    print("\n节点类型分布：")
    for label, count in node_types.items():
        print(f"{label}: {count}")
    
    # 按类型统计关系
    rel_types = {}
    for rel in kg.graph.relationships:
        if rel.type in rel_types:
            rel_types[rel.type] += 1
        else:
            rel_types[rel.type] = 1
    
    print("\n关系类型分布：")
    for rel_type, count in rel_types.items():
        print(f"{rel_type}: {count}")
    
    # 导出知识图谱
    kg.export_to_graphml()

