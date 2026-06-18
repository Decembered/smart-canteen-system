from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "智慧食堂数据库设计说明.docx"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in {"top": top, "start": start, "bottom": bottom, "end": end}.items():
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_table_width(table, widths):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:type"), "dxa")
    tbl_w.set(qn("w:w"), str(sum(widths)))
    tbl_grid = tbl.tblGrid
    for child in list(tbl_grid):
        tbl_grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        tbl_grid.append(col)
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.tcW
            tc_w.set(qn("w:type"), "dxa")
            tc_w.set(qn("w:w"), str(widths[idx]))
            set_cell_margins(cell)


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        run.font.name = "Calibri"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        run.font.color.rgb = RGBColor(46, 116, 181) if level <= 2 else RGBColor(31, 77, 120)
    return p


def add_para(doc, text, bold_prefix=None):
    p = doc.add_paragraph()
    if bold_prefix and text.startswith(bold_prefix):
        run = p.add_run(bold_prefix)
        run.bold = True
        p.add_run(text[len(bold_prefix):])
    else:
        p.add_run(text)
    return p


def add_schema_table(doc, rows):
    headers = ["字段名", "数据类型", "约束/默认值", "字段说明", "关系"]
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = h
        set_cell_shading(cell, "F2F4F7")
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.bold = True
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cells[i].paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i in (2, 3, 4) else WD_ALIGN_PARAGRAPH.CENTER
    set_table_width(table, [1500, 1550, 2350, 2550, 1410])
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                for r in p.runs:
                    r.font.size = Pt(8.5)
                    r.font.name = "Calibri"
                    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    doc.add_paragraph()


schema = {
    "canteen_info 食堂信息表": [
        ("canteen_id", "INT", "主键，IDENTITY(1,1)", "食堂编号", "被 window_info、traffic_monitoring、meal_prep_plan 引用"),
        ("canteen_name", "NVARCHAR(50)", "NOT NULL，UNIQUE", "食堂名称", "无"),
        ("area", "NVARCHAR(50)", "NOT NULL", "所在区域", "无"),
        ("max_capacity", "INT", "NOT NULL，CHECK > 0", "最大容纳人数", "用于拥挤度计算"),
        ("nearest_teaching_building", "NVARCHAR(50)", "NOT NULL", "最近教学楼", "与课程表教学楼形成业务关联"),
        ("latitude", "DECIMAL(10,6)", "NOT NULL，CHECK -90 到 90", "校区内近似纬度", "用于食堂与楼宇空间关系模拟"),
        ("longitude", "DECIMAL(10,6)", "NOT NULL，CHECK -180 到 180", "校区内近似经度", "用于食堂与楼宇空间关系模拟"),
    ],
    "window_info 窗口信息表": [
        ("window_id", "INT", "主键，IDENTITY(1,1)", "窗口编号", "被 dish_info、meal_prep_plan 引用"),
        ("canteen_id", "INT", "NOT NULL，外键", "所属食堂", "引用 canteen_info(canteen_id)"),
        ("window_name", "NVARCHAR(50)", "NOT NULL，联合唯一", "窗口名称", "与 canteen_id 组成唯一约束"),
        ("cuisine_type", "NVARCHAR(30)", "NOT NULL", "菜系/类型", "无"),
        ("floor_no", "INT", "DEFAULT 1，CHECK 1-5", "所在楼层", "无"),
        ("is_open", "BIT", "DEFAULT 1", "是否营业", "存储过程只为营业窗口生成计划"),
    ],
    "dish_info 菜品信息表": [
        ("dish_id", "INT", "主键，IDENTITY(1,1)", "菜品编号", "被 orders 引用"),
        ("dish_name", "NVARCHAR(80)", "NOT NULL，联合唯一", "菜品名称", "与 window_id 组成唯一约束"),
        ("window_id", "INT", "NOT NULL，外键", "所属窗口", "引用 window_info(window_id)"),
        ("price", "DECIMAL(8,2)", "NOT NULL，CHECK > 0", "菜品价格", "订单金额依据"),
        ("calories_kcal", "INT", "NOT NULL，CHECK >= 0", "热量", "用于营养统计视图"),
        ("protein_g", "DECIMAL(6,2)", "NOT NULL，CHECK >= 0", "蛋白质", "用于营养统计视图"),
        ("is_available", "BIT", "DEFAULT 1", "是否在售", "无"),
    ],
    "student_info 学生信息表": [
        ("student_id", "INT", "主键，IDENTITY(1,1)", "学生编号", "被 orders 引用"),
        ("student_no", "VARCHAR(20)", "NOT NULL，UNIQUE", "学号", "无"),
        ("student_name", "NVARCHAR(40)", "NOT NULL", "学生姓名", "无"),
        ("gender", "CHAR(1)", "CHECK M/F", "性别", "无"),
        ("major", "NVARCHAR(60)", "NOT NULL", "专业", "无"),
        ("grade_year", "INT", "CHECK 2020-2030", "年级", "无"),
    ],
    "course_schedule 课程表": [
        ("course_id", "INT", "主键，IDENTITY(1,1)", "课程编号", "无直接外键"),
        ("course_name", "NVARCHAR(80)", "NOT NULL", "课程名称", "无"),
        ("classroom", "NVARCHAR(50)", "NOT NULL", "教室", "无"),
        ("teaching_building", "NVARCHAR(50)", "NOT NULL", "教学楼", "与食堂最近教学楼形成业务关联"),
        ("start_time", "TIME(0)", "NOT NULL", "上课时间", "用于判断时段"),
        ("end_time", "TIME(0)", "NOT NULL，CHECK start < end", "下课时间", "备餐预测的课程人流依据"),
        ("student_count", "INT", "CHECK > 0", "上课人数", "预测客流的重要输入"),
        ("weekday", "TINYINT", "CHECK 1-7", "星期几，周一为 1", "存储过程按日期换算星期"),
    ],
    "weather_log 天气记录表": [
        ("weather_id", "INT", "主键，IDENTITY(1,1)", "天气编号", "被 orders 引用"),
        ("weather_date", "DATE", "NOT NULL，UNIQUE", "日期", "与订单日期、客流日期关联"),
        ("weather_type", "NVARCHAR(20)", "CHECK 枚举值", "天气类型", "预测时用于天气修正"),
        ("temperature_c", "DECIMAL(5,2)", "CHECK -30 到 50", "平均气温", "分析字段"),
        ("is_workday", "BIT", "NOT NULL", "是否工作日", "分析字段"),
    ],
    "traffic_monitoring 客流监测表": [
        ("traffic_id", "BIGINT", "主键，IDENTITY(1,1)", "客流记录编号", "无"),
        ("canteen_id", "INT", "NOT NULL，外键", "食堂编号", "引用 canteen_info(canteen_id)"),
        ("monitor_time", "DATETIME2(0)", "NOT NULL", "监测时间", "索引字段"),
        ("enter_count", "INT", "DEFAULT 0，CHECK >= 0", "进入人数", "用于客流分析"),
        ("leave_count", "INT", "DEFAULT 0，CHECK >= 0", "离开人数", "用于客流分析"),
        ("stay_count", "INT", "DEFAULT 0，CHECK >= 0", "滞留人数", "用于拥挤度视图"),
        ("avg_queue_seconds", "INT", "DEFAULT 0，CHECK >= 0", "平均排队秒数", "用于拥挤预警"),
    ],
    "orders 订单表": [
        ("order_id", "BIGINT", "主键，IDENTITY(1,1)", "订单编号", "无"),
        ("student_id", "INT", "NOT NULL，外键", "学生编号", "引用 student_info(student_id)"),
        ("dish_id", "INT", "NOT NULL，外键", "菜品编号", "引用 dish_info(dish_id)"),
        ("weather_id", "INT", "可空外键", "下单当天的天气", "引用 weather_log(weather_id)"),
        ("order_time", "DATETIME2(0)", "NOT NULL", "下单时间", "索引字段，用于高峰分析"),
        ("quantity", "INT", "DEFAULT 1，CHECK > 0", "购买数量", "销量统计依据"),
        ("paid_amount", "DECIMAL(10,2)", "CHECK >= 0", "实付金额", "销售额统计依据"),
    ],
    "meal_prep_plan 备餐计划表": [
        ("plan_id", "INT", "主键，IDENTITY(1,1)", "计划编号", "无"),
        ("canteen_id", "INT", "NOT NULL，外键", "食堂编号", "引用 canteen_info(canteen_id)"),
        ("window_id", "INT", "NOT NULL，外键", "窗口编号", "引用 window_info(window_id)"),
        ("plan_date", "DATE", "NOT NULL，联合唯一", "计划日期", "与 window_id、meal_period 组成唯一约束"),
        ("meal_period", "NVARCHAR(20)", "CHECK 早餐/午餐/晚餐", "计划时段", "触发器按订单时间映射"),
        ("predicted_traffic", "INT", "CHECK >= 0", "预测客流", "存储过程生成"),
        ("suggested_servings", "INT", "CHECK >= 0", "建议备餐份数", "存储过程生成"),
        ("actual_sales", "INT", "DEFAULT 0，CHECK >= 0", "实际销量", "订单触发器自动回填"),
        ("generated_at", "DATETIME2(0)", "DEFAULT SYSDATETIME()", "生成时间", "无"),
    ],
}


relationships = [
    ("canteen_info", "window_info", "1:N", "一个食堂包含多个窗口"),
    ("window_info", "dish_info", "1:N", "一个窗口销售多个菜品"),
    ("student_info", "orders", "1:N", "一个学生可以产生多笔订单"),
    ("dish_info", "orders", "1:N", "一个菜品可以出现在多笔订单中"),
    ("weather_log", "orders", "1:N", "订单记录关联下单日期的天气"),
    ("canteen_info", "traffic_monitoring", "1:N", "一个食堂有多条客流监测记录"),
    ("canteen_info", "meal_prep_plan", "1:N", "一个食堂有多条备餐计划"),
    ("window_info", "meal_prep_plan", "1:N", "一个窗口按日期和时段生成备餐计划"),
]


def main():
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run("智慧食堂备餐与膳食管理系统数据库设计说明")
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    run.font.size = Pt(22)
    run.bold = True
    run.font.color.rgb = RGBColor(11, 37, 69)

    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle.add_run("SQL Server 数据库系统大作业 | 2026-06-01").italic = True

    add_heading(doc, "一、系统概述", 1)
    add_para(doc, "本系统面向高校食堂备餐、拥挤预警、剩餐控制和膳食营养管理场景，使用课程表、天气、客流、订单和菜品营养等多源数据构建 SQL Server 数据库。")
    add_para(doc, "数据库实现包括 9 张核心表、完整主外键约束、检查约束、视图、存储过程、触发器和索引。")

    add_heading(doc, "二、数据来源与模拟规则", 1)
    add_para(doc, "食堂和楼宇名称按厦门大学翔安校区场景设置，包含思源餐厅、丰庭餐厅、竞丰餐厅，以及航空航天学院大楼、医学院大楼、学武楼、生命科学学院大楼、体育馆等教学生活节点。")
    add_para(doc, "食堂经纬度为参考公开校区地图和建筑相对位置整理的近似坐标，只用于课程项目中的空间关系模拟，不作为精确测绘数据。")
    add_para(doc, "天气数据参考 Open-Meteo Historical Weather API 的厦门翔安地区历史天气，并映射为晴、多云、阴、小雨、大雨等课程报告分类。")
    add_para(doc, "菜品营养数据参考 USDA FoodData Central 的热量和蛋白质范围，并结合厦门大学翔安校区常见食堂品类、闽南风味、砂锅、面食水饺、卤味烧腊、轻食简餐等进行合理折算。")
    add_para(doc, "订单、客流、课程和备餐计划为项目模拟数据，其中订单集中于早、中、晚餐时段，客流在午餐和晚餐高峰更高。")

    add_heading(doc, "三、核心表结构", 1)
    for table_name, rows in schema.items():
        add_heading(doc, table_name, 2)
        add_schema_table(doc, rows)

    add_heading(doc, "四、主要表关系", 1)
    rel_table = doc.add_table(rows=1, cols=4)
    rel_table.style = "Table Grid"
    rel_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(["主表", "从表", "关系", "说明"]):
        rel_table.rows[0].cells[i].text = h
        set_cell_shading(rel_table.rows[0].cells[i], "F2F4F7")
    for row in relationships:
        cells = rel_table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = val
    set_table_width(rel_table, [1900, 2200, 1100, 4160])
    for row in rel_table.rows:
        for cell in row.cells:
            set_cell_margins(cell)
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                for r in p.runs:
                    r.font.size = Pt(9)
                    r.font.name = "Calibri"
                    r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")

    add_heading(doc, "五、分析与实现功能", 1)
    features = [
        "当前食堂拥挤度视图：根据最新客流记录计算容量占用率和拥挤等级。",
        "学生每日营养摄入视图：按学生和日期汇总热量、蛋白质和消费金额。",
        "备餐计划生成存储过程：根据课程人数、历史销量和天气系数生成预测客流与建议备餐份数。",
        "订单触发器：插入订单后自动累加对应窗口、日期、餐段的实际销量。",
        "索引设计：对订单时间、学生订单、菜品订单、客流时间和备餐计划日期建立索引。",
    ]
    for item in features:
        doc.add_paragraph(item, style=None)

    add_heading(doc, "六、运行与验证结果", 1)
    add_para(doc, "已在 Docker Desktop + SQL Server 2022 容器中执行 01 到 08 脚本，建库、建表、插入数据、视图、存储过程、触发器和索引均执行成功。")
    add_para(doc, "执行分析脚本后，触发器演示会额外插入 1 条订单，因此完整演示后的订单数量为 721 条；原始模拟数据脚本插入订单数量为 720 条。")

    add_heading(doc, "七、参考资料", 1)
    add_para(doc, "厦门大学学生工作部：校内生活与食堂信息。")
    add_para(doc, "厦门大学海洋与地球学院学生手册：翔安校区餐厅和生活区信息。")
    add_para(doc, "Open-Meteo Historical Weather API: https://open-meteo.com/en/docs/historical-weather-api")
    add_para(doc, "USDA FoodData Central: https://fdc.nal.usda.gov/")
    add_para(doc, "SQL Server Docker Container Documentation: https://learn.microsoft.com/sql/linux/sql-server-linux-docker-container-deployment")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
