import re
from pyecharts import options as opts
from pyecharts.charts import Graph
from pyecharts.globals import ThemeType

# ==================== 原始表格文本（从文档中复制）====================
table_text = """
第一层：典型工作任务（岗位端）   第二层：岗位综合能力    第三层：单项专项能力    第四层：核心技能点    第五层：基础知识点
1. 验配前检查与适应症评估    1.1 眼部健康检查能力\ 1.2 适应症与禁忌症判断能力    ①眼前节裂隙灯检查能力\ ②泪液功能评估能力（泪膜破裂时间、泪液分泌试验）\ ③角膜曲率与角膜地形图判读能力    1. 使用裂隙灯检查结膜、角膜、泪膜、睑缘健康状态\ 2. 测量泪膜破裂时间（TBUT）、进行Schirmer试验\ 3. 测量角膜曲率半径与角膜散光度数\ 4. 判断是否适合配戴接触镜及镜片类型选择    1. 眼前节解剖结构与常见疾病\ 2. 泪液功能与干眼症诊断标准\ 3. 角膜曲率计与角膜地形图原理\ 4. 接触镜配戴适应症与禁忌症
2. 接触镜参数选择与验配    2.1 镜片类型与参数选择能力\ 2.2 试戴评估与调整能力    ①软性接触镜基弧、直径、度数选择能力\ ②RGP镜片配适评估能力\ ③角膜塑形镜试戴与参数调整能力    1. 根据角膜曲率、验光度数选择软镜基弧、直径、度数\ 2. 选择RGP镜片直径、基弧、边翘设计并试戴\ 3. 进行角膜塑形镜试戴，评估荧光染色配适图（中心定位、活动度、泪液交换）\ 4. 根据配适状态调整镜片参数（陡峭/平坦）    1. 软性接触镜材料、含水量、透氧性参数\ 2. RGP镜片设计与配适原则\ 3. 角膜塑形镜逆几何设计原理\ 4. 荧光染色分析与配适评估标准
3. 接触镜配戴与摘取指导    3.1 镜片操作指导能力\ 3.2 患者教育与沟通能力    ①镜片摘戴手法示范与纠错能力\ ②患者心理疏导与依从性培养能力\ ③紧急情况处理（镜片移位、丢失、异物感）指导能力    1. 规范示范软镜/RGP镜片的洗手、清洗、戴入、取出操作\ 2. 现场指导患者完成独立摘戴并纠正错误手法\ 3. 教育患者识别异常症状（红、痛、畏光、分泌物）\ 4. 指导镜片移位、卡在上穹隆等紧急情况的处理    1. 无菌操作与手卫生规范\ 2. 接触镜摘戴标准流程（三指法、吸棒使用）\ 3. 常见并发症早期症状识别\ 4. 患者心理特点与沟通技巧
4. 接触镜护理与镜片维护    4.1 镜片清洁消毒能力\ 4.2 镜片质量检查与异常识别能力    ①多功能护理液、除蛋白液正确使用能力\ ②镜片沉淀物、划痕、变形识别能力\ ③镜片保存与更换周期管理能力    1. 指导患者遵循揉搓、冲洗、浸泡、除蛋白全流程\ 2. 使用裂隙灯或放大镜识别镜片蛋白沉淀、脂质沉着、霉菌污染\ 3. 判断镜片划痕、边缘破损、变形是否需更换\ 4. 记录镜片开封时间，提醒定期更换（软镜月抛/日抛、RGP年抛）    1. 各类护理液成分与作用（消毒、除蛋白、润滑）\ 2. 镜片沉淀物成因与危害（角膜感染风险）\ 3. 镜片有效期与配戴周期规范\ 4. 护理操作中常见错误与后果
5. 配戴后随访与并发症处理    5.1 配戴效果评估能力\ 5.2 并发症识别与初步处置能力    ①戴镜视力与屈光检查能力\ ②角膜荧光素染色与上皮损伤评估能力\ ③角膜新生血管、乳头性结膜炎等并发症识别能力    1. 测量戴镜视力和戴镜验光，判断矫正效果\ 2. 进行角膜荧光素染色，在裂隙灯钴蓝光下评估上皮点染、剥脱\ 3. 识别角膜新生血管、角膜浸润、巨乳头性结膜炎（GPC）\ 4. 根据并发症严重程度建议停戴、换镜片或转诊    1. 接触镜相关角膜并发症分级标准\ 2. 角膜上皮修复机制与处理方法\ 3. 角膜新生血管与缺氧关系\ 4. 紧急转诊指征（角膜溃疡、棘阿米巴角膜炎）
6. 特殊类型接触镜验配    6.1 特殊设计镜片验配能力\ 6.2 特殊人群验配能力    ①圆锥角膜RGP验配能力\ ②巩膜镜验配与填充液选择能力\ ③儿童角膜塑形镜验配能力    1. 为圆锥角膜患者选择大口径、陡峭设计的RGP并评估配适\ 2. 验配巩膜镜，选择合适的矢高和直径，填充无防腐剂生理盐水\ 3. 根据儿童角膜形态特点调整OK镜降幅与定位弧\ 4. 对术后（角膜移植、屈光手术）不规则散光患者选配特殊镜片    1. 圆锥角膜分期与RGP设计原理\ 2. 巩膜镜与全角膜镜的结构特点\ 3. 儿童近视防控与角膜塑形镜应用指南\ 4. 不规则角膜光学特性
7. 验配记录与患者档案管理    7.1 验配数据记录能力\ 7.2 随访追踪与依从性管理能力    ①验配参数与配适评估规范记录能力\ ②知情同意书签订与风险告知能力\ ③定期随访提醒与复诊记录管理能力    1. 完整记录验光度数、角膜曲率、镜片规格、配适评估结果\ 2. 向患者讲解配戴风险并签署知情同意书\ 3. 建立电子或纸质档案，制定复诊计划（1天、1周、1月、3月）\ 4. 电话或系统提醒患者复诊，记录每次随访数据    1. 接触镜验配病历书写规范\ 2. 医疗知情同意书内容与法规要求\ 3. 慢性病/长期配戴随访管理原则\ 4. 患者隐私保护与数据安全
"""

def parse_table(table_str: str):
    """解析markdown表格，返回每行的5层列表（每层是一个子项列表）"""
    lines = [line.strip() for line in table_str.strip().split('\n') if line.strip() and not line.startswith('-')]
    # 第一行是表头，跳过
    data_lines = lines[1:]  # 跳过表头
    rows = []
    for line in data_lines:
        # 按竖线分割，去除首尾空
        cells = [cell.strip() for cell in line.split('|')]
        # 典型任务是第1列，岗位综合能力第2列，单项专项能力第3列，核心技能点第4列，基础知识点第5列
        if len(cells) >= 6:  # 因为有前后空，实际cells长度为列数+2
            # 取索引1到5
            row = []
            for i in range(1, 6):
                cell = cells[i]
                # 拆分单元格内的子项：按反斜杠\或换行分割，再清洗序号和空白
                # 原文本中用\ 分隔多个子项，也可能有数字序号
                items = re.split(r'[\\\n]+', cell)
                clean_items = []
                for it in items:
                    it = it.strip()
                    if not it:
                        continue
                    # 去除开头的序号符号如 "1.", "①", "1.1"
                    it = re.sub(r'^[\d①-⑩]+[\.\s]*', '', it).strip()
                    if it:
                        clean_items.append(it)
                row.append(clean_items)
            rows.append(row)
    return rows

# 解析得到每行的五层内容
rows = parse_table(table_text)

# 构建节点集合（字典，name -> node_info）
nodes_dict = {}
# 定义层级颜色
level_colors = {
    1: '#5470c6',  # 第一层蓝
    2: '#fac858',  # 第二层橙
    3: '#ee6666',  # 第三层红
    4: '#73c0de',  # 第四层浅蓝
    5: '#3ba272'   # 第五层绿
}

# 用于记录边
edges = []

# 遍历每一行，添加节点和边
for row in rows:
    level1_items = row[0]  # 第一层
    level2_items = row[1]
    level3_items = row[2]
    level4_items = row[3]
    level5_items = row[4]

    # 添加节点（如果不存在）
    def add_node(name, level):
        if name not in nodes_dict:
            nodes_dict[name] = {"name": name, "level": level, "symbolSize": 12 + (5-level)*2}
        else:
            # 如果已存在，但层级更低（比如相同知识点出现在不同位置），保留较高层级（数字小）
            existing_level = nodes_dict[name]["level"]
            if level < existing_level:
                nodes_dict[name]["level"] = level

    for it in level1_items:
        add_node(it, 1)
    for it in level2_items:
        add_node(it, 2)
    for it in level3_items:
        add_node(it, 3)
    for it in level4_items:
        add_node(it, 4)
    for it in level5_items:
        add_node(it, 5)

    # 建立跨层全连接边 (本行内)
    # 第一层 -> 第二层
    for l1 in level1_items:
        for l2 in level2_items:
            edges.append({"source": l1, "target": l2})
    # 第二层 -> 第三层
    for l2 in level2_items:
        for l3 in level3_items:
            edges.append({"source": l2, "target": l3})
    # 第三层 -> 第四层
    for l3 in level3_items:
        for l4 in level4_items:
            edges.append({"source": l3, "target": l4})
    # 第四层 -> 第五层
    for l4 in level4_items:
        for l5 in level5_items:
            edges.append({"source": l4, "target": l5})

# 去重边（基于source+target）
unique_edges = []
edge_set = set()
for e in edges:
    key = (e["source"], e["target"])
    if key not in edge_set:
        edge_set.add(key)
        unique_edges.append(e)

# 准备Graph需要的节点格式，包含category（按层级）
categories = [{"name": f"第{i}层", "itemStyle": {"color": level_colors[i]}} for i in range(1,6)]
node_list = []
for name, info in nodes_dict.items():
    node_list.append({
        "name": name,
        "category": info["level"] - 1,  # category索引从0开始
        "symbolSize": info["symbolSize"],
        "itemStyle": {"color": level_colors[info["level"]]}
    })

# 绘制Graph
graph = (
    Graph(init_opts=opts.InitOpts(theme=ThemeType.LIGHT, width="1400px", height="800px"))
    .add(
        series_name="能力图谱",
        nodes=node_list,
        links=unique_edges,
        categories=categories,
        layout="force",  # 力导向布局
        is_roam=True,    # 允许缩放拖拽
        is_focusnode=True,
        label_opts=opts.LabelOpts(position="right", font_size=10, is_show=True),
        linestyle_opts=opts.LineStyleOpts(width=1, color="source", opacity=0.5, curve=0.3),
        edge_symbol=["none", "arrow"],  # 箭头表示方向（从源到目标）
        edge_label_opts=opts.LabelOpts(is_show=False),
    )
    .set_global_opts(
        title_opts=opts.TitleOpts(title="《接触镜验配技术》课程岗位能力图谱", subtitle="交互式知识图谱 | 层级颜色区分 | 可拖拽缩放"),
        legend_opts=opts.LegendOpts(orient="vertical", pos_left="left"),
        tooltip_opts=opts.TooltipOpts(trigger="item", trigger_on="mousemove|click"),
    )
)

# 生成HTML文件
output_file = "contact_lens_kg.html"
graph.render(output_file)
print(f"✅ 知识图谱已生成：{output_file}")