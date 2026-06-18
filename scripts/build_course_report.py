from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from build_database_design_doc import (
    add_heading,
    add_para,
    add_schema_table,
    relationships,
    schema,
    set_cell_margins,
    set_cell_shading,
    set_table_width,
)


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "智慧食堂数据库设计说明.docx"


def set_run_font(run, size=10.5, bold=False, color=None, font="Calibri"):
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style=None)
        p.paragraph_format.left_indent = Inches(0.24)
        p.paragraph_format.first_line_indent = Inches(-0.12)
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run("• ")
        set_run_font(run, 10.5, bold=True, color=(46, 116, 181))
        run = p.add_run(item)
        set_run_font(run, 10.5)


def add_numbered_items(doc, items):
    for index, item in enumerate(items, 1):
        p = doc.add_paragraph(style=None)
        p.paragraph_format.left_indent = Inches(0.28)
        p.paragraph_format.first_line_indent = Inches(-0.18)
        p.paragraph_format.space_after = Pt(3)
        run = p.add_run(f"{index}. ")
        set_run_font(run, 10.5, bold=True, color=(46, 116, 181))
        run = p.add_run(item)
        set_run_font(run, 10.5)


def add_simple_table(doc, headers, rows, widths=None, font_size=9):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        set_cell_shading(cell, "F2F4F7")
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                set_run_font(run, font_size, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cells[i].paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if len(str(value)) <= 12 else WD_ALIGN_PARAGRAPH.LEFT
    if widths:
        set_table_width(table, widths)
    for row in table.rows:
        for cell in row.cells:
            set_cell_margins(cell)
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                for run in p.runs:
                    set_run_font(run, font_size)
    doc.add_paragraph()
    return table


def add_code_block(doc, code):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    cell = table.rows[0].cells[0]
    set_cell_shading(cell, "F7F7F7")
    set_cell_margins(cell, top=100, bottom=100, start=140, end=140)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    for line_index, line in enumerate(code.strip().splitlines()):
        if line_index:
            p.add_run("\n")
        run = p.add_run(line)
        run.font.name = "Menlo"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        run.font.size = Pt(8.5)
    set_table_width(table, [9360])
    doc.add_paragraph()


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_run_font(run, 9, color=(85, 85, 85))


def add_manual_toc(doc):
    add_heading(doc, "目录", 1)
    entries = [
        "1. 绪论",
        "2. 需求分析",
        "3. 系统总体设计",
        "4. 数据库概念结构设计",
        "5. 数据库逻辑结构设计",
        "6. SQL Server 数据库实现",
        "7. 核心功能实现与查询分析",
        "8. 数据库高级对象设计",
        "9. 系统测试与结果展示",
        "10. 总结与展望",
    ]
    for entry in entries:
        p = doc.add_paragraph(entry)
        p.paragraph_format.left_indent = Inches(0.18)
        p.paragraph_format.space_after = Pt(2)


def add_cover(doc):
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_before = Pt(80)
    run = title.add_run("多源数据融合的智慧食堂备餐与膳食管理系统")
    set_run_font(run, 22, bold=True, color=(11, 37, 69))

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = subtitle.add_run("数据库系统课程实验报告")
    set_run_font(run, 16, bold=True, color=(46, 116, 181))

    meta = [
        "项目场景：厦门大学翔安校区",
        "数据库平台：SQL Server 2022",
        "开发方式：VS Code + Docker Desktop + T-SQL",
        "完成日期：2026-06-01",
    ]
    for item in meta:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(item)
        set_run_font(run, 11)


def setup_doc():
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.85)
    section.bottom_margin = Inches(0.85)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)
    section.header_distance = Inches(0.45)
    section.footer_distance = Inches(0.45)

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.12
    return doc


def main():
    doc = setup_doc()
    add_cover(doc)
    add_manual_toc(doc)

    add_heading(doc, "1. 绪论", 1)
    add_heading(doc, "1.1 项目背景", 2)
    add_para(doc, "高校食堂具有明显的时段性和集中性。以厦门大学翔安校区为例，学生在上午课程结束、下午课程结束以及体育活动结束后，会在较短时间内集中进入思源餐厅、丰庭餐厅、竞丰餐厅等餐饮场所。传统食堂备餐往往依赖工作人员经验，缺少对课程表、天气、历史订单、实时客流等数据的综合分析，因此容易出现两类问题：一是热门窗口在高峰期排队严重，学生就餐体验下降；二是部分窗口备餐量与实际需求不匹配，导致剩餐浪费或临时缺餐。")
    add_para(doc, "另一方面，学生日常饮食消费已经在订单系统中留下数据，但这些数据通常只用于结算，没有进一步和菜品热量、蛋白质等营养信息结合，因而难以支持学生膳食结构分析。基于数据库系统课程的要求，本项目尝试构建一个多源数据融合的智慧食堂备餐与膳食管理数据库系统，把分散在课程安排、天气记录、食堂客流、菜品信息和订单记录中的数据统一组织起来，为备餐预测、拥挤预警、销量分析和膳食营养统计提供数据基础。")

    add_heading(doc, "1.2 项目意义", 2)
    add_para(doc, "本系统的意义在于将数据库设计与真实校园生活场景结合起来。课程表能够反映学生集中下课的人流释放时间，天气能够影响学生外出意愿和就近就餐选择，客流监测能够反映食堂实时拥挤情况，订单数据能够反映不同窗口和菜品的真实需求，菜品营养数据则能够支持学生个人或群体的膳食分析。通过这些数据之间的关联，系统不只是保存数据，而是能够支持食堂管理决策。")
    add_bullets(doc, [
        "对学生而言，系统可以提供食堂拥挤度和个人膳食营养统计，帮助学生选择就餐时间与地点。",
        "对食堂管理人员而言，系统可以根据历史销量、课程人数和天气情况生成备餐建议，减少剩餐和缺餐。",
        "对系统管理员而言，系统提供统一的数据模型，可以维护食堂、窗口、菜品、课程、天气等基础数据。",
        "对课程设计而言，系统覆盖表设计、约束设计、视图、存储过程、触发器、索引和复杂查询，能够体现数据库系统知识点。",
    ])

    add_heading(doc, "1.3 系统建设目标", 2)
    add_para(doc, "系统建设目标是围绕“从数据记录到决策支持”的路径，建立一个可运行、可查询、可分析的 SQL Server 数据库。具体目标包括：")
    add_bullets(doc, [
        "预测不同日期、不同餐段、不同食堂窗口的就餐需求。",
        "辅助食堂制定备餐计划，记录预测客流、建议备餐份数和实际销量。",
        "监测食堂拥挤情况，根据滞留人数和排队时间判断拥挤等级。",
        "统计学生每日热量、蛋白质和消费金额，支持膳食营养分析。",
        "分析菜品销量、窗口销量和备餐误差，为后续优化提供依据。",
    ])

    add_heading(doc, "2. 需求分析", 1)
    add_heading(doc, "2.1 用户角色分析", 2)
    add_simple_table(doc, ["用户角色", "主要关注点", "可使用功能"], [
        ("学生用户", "食堂是否拥挤、个人饮食是否均衡", "查看拥挤度、查看每日营养摄入统计"),
        ("食堂管理人员", "窗口销量、备餐数量、剩餐或缺餐情况", "查看销量排行、生成备餐计划、分析预测误差"),
        ("系统管理员", "基础数据准确性和系统运行状态", "维护课程表、食堂、窗口、菜品、天气和测试数据"),
    ], [1700, 3350, 4310])

    add_heading(doc, "2.2 功能需求分析", 2)
    add_bullets(doc, [
        "基础信息管理：维护食堂、窗口、菜品、学生等基础信息，保证订单和统计分析有稳定主数据。",
        "课程表与天气数据管理：记录教学楼、课程时间、课程人数和每日天气，为客流预测提供外部影响因素。",
        "订单数据管理：记录学生、菜品、下单时间、数量和实付金额，用于销量统计和营养统计。",
        "客流监测管理：记录各食堂不同时间点的进入人数、离开人数、滞留人数和平均排队时间。",
        "备餐计划管理：按日期、食堂、窗口和餐段记录预测客流、建议备餐份数和实际销量。",
        "膳食营养统计：通过订单关联菜品营养信息，汇总学生每日热量和蛋白质摄入。",
        "查询统计与决策分析：提供拥挤度、销量排行、天气影响、预测误差、剩餐风险等分析查询。",
    ])

    add_heading(doc, "2.3 数据需求分析", 2)
    add_simple_table(doc, ["数据源", "主要字段", "用途"], [
        ("课程表数据", "教学楼、上课时间、下课时间、上课人数、星期", "预测下课后潜在就餐人流"),
        ("天气数据", "日期、天气类型、平均气温、是否工作日", "修正客流和订单需求"),
        ("客流数据", "食堂、监测时间、进入人数、离开人数、滞留人数、排队时长", "判断拥挤度和验证预测"),
        ("订单数据", "学生、菜品、天气、下单时间、数量、金额", "统计销量、营养和实际销量"),
        ("菜品营养数据", "菜名、窗口、价格、热量、蛋白质、在售状态", "支持营养统计和菜单分析"),
        ("食堂窗口数据", "食堂名称、区域、坐标、窗口名称、菜系类型", "支持空间关系和窗口维度分析"),
    ], [1700, 3650, 4010])

    add_heading(doc, "2.4 业务流程分析", 2)
    add_para(doc, "系统业务流程可以概括为：课程表、天气和历史订单共同形成预测依据；系统根据预测结果生成备餐计划；实际订单和客流监测数据在就餐过程中持续产生；实际销量回填到备餐计划后，可以计算预测误差和剩餐风险；这些误差又用于下一轮备餐计划调整。")
    add_code_block(doc, "课程表 / 天气 / 历史订单\n        ↓\n客流与销量预测\n        ↓\n生成备餐计划\n        ↓\n实际订单与客流回填\n        ↓\n误差分析与剩餐分析\n        ↓\n优化下一次备餐")
    add_caption(doc, "图2-1 业务流程图占位：后续可根据上述流程绘制正式流程图")

    add_heading(doc, "3. 系统总体设计", 1)
    add_heading(doc, "3.1 系统功能模块设计", 2)
    add_simple_table(doc, ["模块", "输入数据", "输出结果"], [
        ("基础数据管理模块", "食堂、窗口、菜品、学生、课程、天气", "规范化基础数据"),
        ("客流监测与拥挤预警模块", "客流监测表、食堂容量", "容量占比、排队时长、拥挤等级"),
        ("订单与销量统计模块", "订单表、菜品表、窗口表", "窗口销量、菜品销量、销售额"),
        ("备餐计划生成模块", "课程人数、天气、历史销量", "预测客流、建议备餐份数"),
        ("膳食营养分析模块", "订单表、菜品营养字段", "学生每日热量和蛋白质摄入"),
    ], [2250, 3300, 3810])

    add_heading(doc, "3.2 系统数据流设计", 2)
    add_para(doc, "系统中的数据流不是单向保存，而是围绕业务目标形成闭环。课程表数据提供“什么时候可能集中下课”的确定性信息；天气数据提供“当天就餐行为可能如何变化”的外部修正信息；客流监测数据提供“食堂当前是否拥挤”的实时反馈；订单数据提供“窗口和菜品实际需求”的消费结果；备餐计划表则把预测和实际销量放在同一张表中，便于比较偏差。")
    add_para(doc, "例如，某天 11:50 学武楼和航空航天学院大楼有大量课程下课，系统会将该时段学生人数作为午餐客流基数；如果当天为小雨或大雨，系统提高客流修正系数；再结合窗口历史销量，生成每个窗口的建议备餐份数。午餐结束后，订单触发器把实际销量回填到备餐计划，从而形成预测与实际的对照。")

    add_heading(doc, "3.3 系统技术路线", 2)
    add_para(doc, "本项目采用 SQL Server 2022 作为数据库平台，使用 VS Code 的 SQL Server 插件编写和执行 T-SQL 脚本，并通过 Docker Desktop 在本机运行 SQL Server 容器。系统不开发完整前端界面，重点放在数据库层面的建模和实现。")
    add_bullets(doc, [
        "使用 DDL 语句创建数据库、数据表、主键、外键、唯一约束和 CHECK 约束。",
        "使用 DML 语句插入模拟数据，包括 3 个食堂、12 个窗口、36 个菜品、80 名学生、30 天天气、360 条客流、720 条基础订单和 360 条备餐计划。",
        "使用视图封装常用统计逻辑，例如当前拥挤度、学生每日营养和窗口每日销量。",
        "使用存储过程封设备餐计划生成逻辑，体现课程人数、历史销量和天气系数的综合作用。",
        "使用触发器在订单插入后自动更新备餐计划实际销量，体现数据联动。",
        "使用索引优化订单时间、客流时间、学生订单和备餐计划等常见查询。",
    ])

    add_heading(doc, "4. 数据库概念结构设计", 1)
    add_heading(doc, "4.1 实体分析", 2)
    add_para(doc, "根据需求分析，系统抽象出 9 个核心实体：学生、食堂、窗口、菜品、订单、课程表、天气、客流记录和备餐计划。这些实体覆盖了智慧食堂场景中的基础对象、业务行为和分析结果。")
    add_simple_table(doc, ["实体", "含义"], [
        ("学生", "产生订单并形成个人营养摄入统计的主体"),
        ("食堂", "校园内提供餐饮服务的空间节点，如思源餐厅、丰庭餐厅、竞丰餐厅"),
        ("窗口", "食堂内部售卖菜品的业务单元"),
        ("菜品", "订单消费和营养统计的基本对象"),
        ("订单", "学生购买菜品的消费行为记录"),
        ("课程表", "预测下课人流的确定性数据源"),
        ("天气", "影响就餐选择和客流变化的外部因素"),
        ("客流记录", "食堂进入、离开、滞留和排队情况的监测数据"),
        ("备餐计划", "连接预测客流、建议份数和实际销量的决策支持记录"),
    ], [1800, 7560])

    add_heading(doc, "4.2 实体属性设计", 2)
    add_para(doc, "各实体属性围绕标识、描述、业务状态和分析指标展开。例如，食堂实体包含食堂名称、所在区域、最大容纳人数、最近教学楼和近似经纬度；菜品实体包含价格、热量、蛋白质和在售状态；订单实体包含学生、菜品、天气、下单时间、数量和金额。属性设计既要满足业务记录，也要便于后续统计分析。")

    add_heading(doc, "4.3 实体关系分析", 2)
    add_simple_table(doc, ["主实体", "从实体", "关系", "说明"], relationships, [1900, 2200, 1100, 4160])
    add_para(doc, "从关系上看，系统以订单为核心事实数据之一。订单向上关联学生、菜品和天气，菜品再关联窗口和食堂，因此可以从学生维度分析营养，从窗口维度分析销量，从天气维度分析就餐行为变化。备餐计划与食堂、窗口关联，并通过触发器接收订单实际销量回填，是预测和反馈之间的连接点。")

    add_heading(doc, "4.4 E-R 图设计", 2)
    add_para(doc, "完整 E-R 图可根据 4.3 节关系绘制。由于当前版本先完成文字部分，报告中暂不插入图片。正式制图时，应以 canteen_info、window_info、dish_info、orders、student_info、weather_log、traffic_monitoring、meal_prep_plan、course_schedule 为实体，标注 1:N 关系和各实体主键。")
    add_caption(doc, "图4-1 E-R 图占位：食堂-窗口-菜品-订单-学生-天气-客流-备餐计划关系图")

    add_heading(doc, "5. 数据库逻辑结构设计", 1)
    add_heading(doc, "5.1 关系模式设计", 2)
    add_code_block(doc, """
canteen_info(canteen_id, canteen_name, area, max_capacity, nearest_teaching_building, latitude, longitude)
window_info(window_id, canteen_id, window_name, cuisine_type, floor_no, is_open)
dish_info(dish_id, dish_name, window_id, price, calories_kcal, protein_g, is_available)
student_info(student_id, student_no, student_name, gender, major, grade_year)
course_schedule(course_id, course_name, classroom, teaching_building, start_time, end_time, student_count, weekday)
weather_log(weather_id, weather_date, weather_type, temperature_c, is_workday)
traffic_monitoring(traffic_id, canteen_id, monitor_time, enter_count, leave_count, stay_count, avg_queue_seconds)
orders(order_id, student_id, dish_id, weather_id, order_time, quantity, paid_amount)
meal_prep_plan(plan_id, canteen_id, window_id, plan_date, meal_period, predicted_traffic, suggested_servings, actual_sales, generated_at)
""")

    add_heading(doc, "5.2 数据表结构设计", 2)
    add_para(doc, "本节列出系统 9 张核心表的字段、数据类型、约束、字段说明和表间关系。")
    for table_name, rows in schema.items():
        add_heading(doc, table_name, 3)
        add_schema_table(doc, rows)

    add_heading(doc, "5.3 完整性约束设计", 2)
    add_bullets(doc, [
        "实体完整性：每张核心表均设置主键，例如 canteen_id、window_id、dish_id、student_id、order_id 等，保证记录唯一。",
        "参照完整性：窗口表引用食堂表，菜品表引用窗口表，订单表引用学生、菜品和天气表，备餐计划引用食堂和窗口表。",
        "用户自定义完整性：价格必须大于 0，人数和销量不能小于 0，天气类型限定为晴、多云、阴、小雨、大雨、雪，餐段限定为早餐、午餐、晚餐。",
        "唯一约束：食堂名称唯一，同一食堂下窗口名称唯一，同一窗口下菜品名称唯一，同一窗口同一天同一餐段只能有一条备餐计划。",
    ])

    add_heading(doc, "5.4 规范化分析", 2)
    add_para(doc, "系统表结构基本满足第三范式。每张表围绕单一主题设计，非主属性依赖于主键而不是依赖其他非主属性。例如，菜品价格、热量和蛋白质存放在 dish_info 中，不重复存入 orders；订单只保存 dish_id 和 paid_amount，从而避免菜品营养信息在多笔订单中重复存储。窗口与食堂分表设计，避免在每个菜品中重复保存食堂名称。备餐计划单独成表，避免将预测字段混入订单或客流记录。通过规范化设计，系统减少了数据冗余和更新异常，也让查询分析更加清晰。")

    add_heading(doc, "6. SQL Server 数据库实现", 1)
    add_heading(doc, "6.1 数据库创建", 2)
    add_para(doc, "数据库创建脚本位于 sql/01_create_database.sql，执行后创建 SmartCanteenDB，并切换到该数据库。")
    add_code_block(doc, """
IF DB_ID(N'SmartCanteenDB') IS NULL
BEGIN
    CREATE DATABASE SmartCanteenDB;
END;
GO

USE SmartCanteenDB;
GO
""")

    add_heading(doc, "6.2 数据表创建", 2)
    add_para(doc, "数据表创建脚本位于 sql/02_create_tables.sql。脚本先按依赖顺序删除旧表，再创建 9 张核心表。下面以订单表为例展示主键、外键和 CHECK 约束的实现方式。")
    add_code_block(doc, """
CREATE TABLE dbo.orders (
    order_id BIGINT IDENTITY(1,1) NOT NULL,
    student_id INT NOT NULL,
    dish_id INT NOT NULL,
    weather_id INT NULL,
    order_time DATETIME2(0) NOT NULL,
    quantity INT NOT NULL DEFAULT 1,
    paid_amount DECIMAL(10,2) NOT NULL,
    CONSTRAINT PK_orders PRIMARY KEY (order_id),
    CONSTRAINT FK_orders_student FOREIGN KEY (student_id) REFERENCES dbo.student_info(student_id),
    CONSTRAINT FK_orders_dish FOREIGN KEY (dish_id) REFERENCES dbo.dish_info(dish_id),
    CONSTRAINT FK_orders_weather FOREIGN KEY (weather_id) REFERENCES dbo.weather_log(weather_id),
    CONSTRAINT CK_orders_quantity CHECK (quantity > 0),
    CONSTRAINT CK_orders_amount CHECK (paid_amount >= 0)
);
""")

    add_heading(doc, "6.3 索引设计", 2)
    add_para(doc, "索引设计脚本位于 sql/07_indexes.sql。系统主要围绕时间查询、订单统计、学生营养统计和备餐计划查询建立索引。")
    add_simple_table(doc, ["索引名称", "对应表", "索引字段", "用途"], [
        ("IX_orders_order_time", "orders", "order_time", "加快按时间段统计订单"),
        ("IX_orders_dish_time", "orders", "dish_id, order_time", "加快菜品销量和窗口销量统计"),
        ("IX_orders_student_time", "orders", "student_id, order_time", "加快学生每日营养统计"),
        ("IX_traffic_monitor_time", "traffic_monitoring", "canteen_id, monitor_time DESC", "加快查询每个食堂最新客流记录"),
        ("IX_plan_date_period", "meal_prep_plan", "plan_date, meal_period, canteen_id", "加快备餐计划查询和对比分析"),
    ], [2200, 1900, 2600, 2660])

    add_heading(doc, "6.4 数据插入", 2)
    add_para(doc, "测试数据插入脚本位于 sql/03_insert_sample_data.sql。数据包括翔安校区 3 个餐厅、12 个窗口、36 个菜品、80 名学生、20 条课程安排、30 天天气、360 条客流记录、720 条基础订单和 360 条备餐计划。")
    add_simple_table(doc, ["数据表", "记录数", "说明"], [
        ("canteen_info", 3, "思源餐厅、丰庭餐厅、竞丰餐厅"),
        ("window_info", 12, "每个餐厅 4 个窗口"),
        ("dish_info", 36, "每个窗口 3 个菜品"),
        ("student_info", 80, "模拟学生数据"),
        ("course_schedule", 20, "周一至周五课程安排"),
        ("weather_log", 30, "厦门翔安历史天气样本"),
        ("traffic_monitoring", 360, "30 天 × 3 食堂 × 4 时段"),
        ("orders", 720, "30 天 × 每天 24 条基础订单"),
        ("meal_prep_plan", 360, "30 天 × 12 窗口午餐计划"),
    ], [2200, 1300, 5860])

    add_heading(doc, "7. 核心功能实现与查询分析", 1)
    add_heading(doc, "7.1 食堂拥挤度查询", 2)
    add_para(doc, "拥挤度查询基于 v_current_canteen_crowding 视图实现。该视图对每个食堂选取最新一条客流监测记录，计算滞留人数占最大容量的比例，并结合平均排队时间给出“正常、较忙、拥挤”等级。")
    add_para(doc, "该查询能够帮助学生选择就餐地点，也能帮助食堂管理人员判断是否需要临时加开窗口或引导分流。")

    add_heading(doc, "7.2 高峰时段订单统计", 2)
    add_para(doc, "高峰订单统计通过订单表关联菜品表、窗口表和食堂表实现。系统将 10:30 至 13:30 作为午餐高峰，统计每个窗口的订单数量、销售份数和销售金额。测试结果中，2026-06-01 当天总订单为 25 条，其中午餐时段销量为 14 份，销量靠前窗口包括思源闽南风味窗口、思源家常盖饭窗口和丰庭家常菜窗口。")

    add_heading(doc, "7.3 菜品销量分析", 2)
    add_para(doc, "菜品销量分析使用窗口函数 RANK() 对每个窗口内菜品销量排序，找出各窗口最受欢迎菜品。该结果可以用于窗口备货和菜单优化。例如，沙茶面、卤肉饭、姜母鸭饭、砂锅类菜品属于正餐需求较稳定的菜品，适合作为午餐备餐重点。")

    add_heading(doc, "7.4 天气对就餐行为的影响分析", 2)
    add_para(doc, "天气影响分析将 weather_log 与 traffic_monitoring 按日期关联，比较不同天气类型下各食堂平均进入人数、滞留人数和排队时间。系统在数据生成和备餐计划中都设置了天气修正系数：大雨和小雨会提高客流预测值。这种设计反映了雨天学生更倾向于就近食堂、排队时间可能增加的业务假设。")

    add_heading(doc, "7.5 学生膳食营养统计", 2)
    add_para(doc, "学生每日营养统计由 v_student_daily_nutrition 视图实现。订单表关联菜品表后，按学生和日期汇总菜品份数、总热量、总蛋白质和总消费金额。该功能体现了订单数据和菜品营养数据的融合，后续可以扩展为个人饮食报告或膳食推荐。")

    add_heading(doc, "7.6 备餐计划与实际销量对比", 2)
    add_para(doc, "备餐计划表同时保存 predicted_traffic、suggested_servings 和 actual_sales。系统可以计算预测客流与实际销量的绝对误差，也可以计算建议备餐份数与实际销量的差值。当建议份数明显高于实际销量时，说明可能存在剩餐风险；当建议份数低于实际销量时，则说明可能供给不足。")

    add_heading(doc, "8. 数据库高级对象设计", 1)
    add_heading(doc, "8.1 视图设计", 2)
    add_simple_table(doc, ["视图名称", "功能", "主要来源表"], [
        ("v_current_canteen_crowding", "计算当前食堂拥挤度", "traffic_monitoring, canteen_info"),
        ("v_student_daily_nutrition", "统计学生每日营养摄入", "orders, student_info, dish_info"),
        ("v_window_daily_sales", "统计窗口每日分餐段销量", "orders, dish_info, window_info, canteen_info"),
    ], [2600, 3300, 3460])

    add_heading(doc, "8.2 存储过程设计", 2)
    add_para(doc, "系统实现了 sp_generate_meal_prep_plan 存储过程，用于生成某日某食堂某餐段的备餐计划。该过程先校验餐段参数，再计算目标日期星期、获取天气类型和天气系数，然后统计对应餐段下课课程总人数，并结合窗口历史平均销量生成预测客流和建议备餐份数。最后通过 MERGE 语句实现存在则更新、不存在则插入。")
    add_code_block(doc, "EXEC dbo.sp_generate_meal_prep_plan\n    @plan_date = '2026-06-01',\n    @canteen_id = 1,\n    @meal_period = N'午餐';")

    add_heading(doc, "8.3 触发器设计", 2)
    add_para(doc, "系统实现了 trg_orders_update_meal_prep_actual_sales 触发器。当 orders 表新增订单后，触发器根据订单时间判断早餐、午餐或晚餐，再按窗口、日期和餐段汇总新增销量，并累加到 meal_prep_plan.actual_sales 字段。该设计保证实际销量能够随订单自动回填，减少人工维护。")
    add_para(doc, "本项目还预留了后续扩展方向，例如菜品下架后限制继续下单、客流超过容量阈值后生成拥挤预警记录等。由于当前课程项目以核心数据库对象为主，这些扩展功能暂未单独建表实现。")

    add_heading(doc, "9. 系统测试与结果展示", 1)
    add_heading(doc, "9.1 测试数据说明", 2)
    add_para(doc, "测试数据由公开资料参考数据和项目模拟数据共同构成。食堂和楼宇名称按厦门大学翔安校区设置，天气样本参考 Open-Meteo 厦门翔安地区历史天气，菜品营养参考 USDA FoodData Central 的营养范围并结合中式食堂份量折算。订单、客流、课程和备餐计划为模拟数据，用于验证数据库功能。")

    add_heading(doc, "9.2 功能测试", 2)
    add_simple_table(doc, ["测试项", "执行对象", "预期结果", "测试结论"], [
        ("建库建表", "01_create_database.sql, 02_create_tables.sql", "数据库和 9 张核心表创建成功", "通过"),
        ("模拟数据插入", "03_insert_sample_data.sql", "基础数据、订单、客流、备餐计划插入成功", "通过"),
        ("视图查询", "04_views.sql", "拥挤度、营养、销量视图可返回结果", "通过"),
        ("存储过程", "sp_generate_meal_prep_plan", "可生成/更新指定日期食堂备餐计划", "通过"),
        ("触发器", "trg_orders_update_meal_prep_actual_sales", "新增订单后 actual_sales 自动增加", "通过"),
        ("索引脚本", "07_indexes.sql", "常用索引创建成功", "通过"),
        ("分析查询", "08_analysis_queries.sql", "输出拥挤度、销量、营养和备餐误差分析", "通过"),
    ], [1700, 2500, 3460, 1700])
    add_para(doc, "在 SQL Server 2022 Docker 容器中，01 到 08 脚本已经按顺序执行通过。执行完整演示脚本后，触发器演示会额外插入 1 条订单，因此订单表由 720 条变为 721 条。")

    add_heading(doc, "9.3 测试结果分析", 2)
    add_para(doc, "测试结果表明，系统能够完成基础数据维护、订单统计、客流分析、营养统计、备餐计划生成和实际销量回填等核心功能。2026-06-01 的午餐高峰测试中，系统统计出午餐销量靠前窗口，说明订单数据能够支持窗口备餐压力分析。触发器测试中，插入一条午餐订单后，对应窗口备餐计划 actual_sales 自动增加，说明订单与备餐计划之间的数据联动生效。")
    add_para(doc, "从分析角度看，系统已经形成从需求到建模、从实现到测试、从查询到决策分析的完整链条。虽然当前数据以模拟为主，但数据库结构和 SQL 对象已经具备接入真实数据的基础。")

    add_heading(doc, "10. 总结与展望", 1)
    add_heading(doc, "10.1 系统完成情况", 2)
    add_para(doc, "本项目完成了一个面向高校智慧食堂场景的 SQL Server 数据库系统。系统设计了 9 张核心表，建立了主键、外键、唯一约束和 CHECK 约束；插入了中等规模测试数据；实现了拥挤度、营养摄入和窗口销量视图；实现了备餐计划生成存储过程；实现了订单插入后自动回填实际销量的触发器；建立了常用查询索引；并提供了多类统计查询用于结果分析。")

    add_heading(doc, "10.2 系统不足", 2)
    add_bullets(doc, [
        "数据主要为模拟数据，尚未接入学校真实刷卡、门禁或食堂订单系统。",
        "预测算法较简单，主要使用课程人数、天气系数和历史平均销量，未引入复杂机器学习模型。",
        "当前项目重点在数据库层，没有开发完整前端界面，展示方式主要依赖 SQL 查询结果。",
        "实时客流数据未接入真实传感器或摄像头统计设备，客流记录由脚本模拟生成。",
        "食堂和楼宇坐标为近似模拟坐标，不作为精确地图测绘数据。",
    ])

    add_heading(doc, "10.3 后续改进方向", 2)
    add_bullets(doc, [
        "接入真实刷卡、校园卡、食堂 POS 和门禁数据，提高订单与客流数据真实性。",
        "引入机器学习或时间序列模型，结合课程安排、天气、节假日和历史销量预测客流。",
        "增加学生个性化膳食推荐，根据热量、蛋白质和个人偏好给出饮食建议。",
        "开发 Web 可视化界面，展示食堂拥挤度、窗口销量、备餐计划和营养统计图表。",
        "增加拥挤预警表和剩餐处理记录表，使系统从分析扩展到完整业务闭环。",
    ])

    add_heading(doc, "参考资料", 1)
    add_bullets(doc, [
        "XMU Food Guide: Xiang'an Campus：https://en.xmu.edu.cn/info/1226/19342.htm",
        "厦门大学翔安校区餐饮与购物信息：https://oec.xmu.edu.cn/info/2493/91833.htm",
        "厦门大学翔安校区竞丰餐厅轻食窗口介绍：https://xaxq.xmu.edu.cn/info/1032/6827.htm",
        "Open-Meteo Historical Weather API：https://open-meteo.com/en/docs/historical-weather-api",
        "USDA FoodData Central：https://fdc.nal.usda.gov/",
        "SQL Server Docker Container Documentation：https://learn.microsoft.com/sql/linux/sql-server-linux-docker-container-deployment",
    ])

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
