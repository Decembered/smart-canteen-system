from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "智慧食堂数据库设计说明_新版.docx"
FLOW_IMAGE = Path(
    "/Users/yizhixiaoemo/Library/Containers/com.tencent.xinWeChat/Data/Documents/"
    "xwechat_files/wxid_fgdujqumeshv22_0b22/temp/RWTemp/2026-06/"
    "07f58e90e22399ef4e454136792b93f8/e602eedb00c060387b622339e9b633e1.png"
)
ER_IMAGE = ROOT / "docs" / "ER2.pdf.png"
FIG_DIR = ROOT / "docs" / "generated_figures"


ACCENT = RGBColor(31, 78, 121)
LIGHT = "EAF2F8"
MID = "D9EAF7"
GRAY = "F6F8FA"


def get_font(size=28, bold=False):
    candidates = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size=size)
            except Exception:
                pass
    return ImageFont.load_default()


def draw_centered(draw, box, text, font, fill=(30, 60, 90)):
    x1, y1, x2, y2 = box
    bbox = draw.multiline_textbbox((0, 0), text, font=font, spacing=5)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.multiline_text((x1 + (x2 - x1 - w) / 2, y1 + (y2 - y1 - h) / 2), text, font=font, fill=fill, align="center", spacing=5)


def arrow(draw, start, end, fill=(31, 78, 121), width=4):
    draw.line([start, end], fill=fill, width=width)
    ex, ey = end
    sx, sy = start
    if abs(ex - sx) >= abs(ey - sy):
        pts = [(ex, ey), (ex - 14 if ex > sx else ex + 14, ey - 8), (ex - 14 if ex > sx else ex + 14, ey + 8)]
    else:
        pts = [(ex, ey), (ex - 8, ey - 14 if ey > sy else ey + 14), (ex + 8, ey - 14 if ey > sy else ey + 14)]
    draw.polygon(pts, fill=fill)


def save_feature_flow(path):
    img = Image.new("RGB", (1500, 760), "white")
    d = ImageDraw.Draw(img)
    title_font = get_font(42, True)
    font = get_font(28)
    small = get_font(22)
    d.text((420, 35), "数据挖掘与备餐预测处理流程", font=title_font, fill=(11, 37, 69))
    boxes = [
        (70, 150, 340, 250, "订单数据\n销量/金额/时间"),
        (70, 330, 340, 430, "课程数据\n下课人数/教学楼"),
        (70, 510, 340, 610, "天气与客流\n温度/滞留/排队"),
        (520, 230, 820, 350, "数据清洗与聚合\n按日期/餐段/窗口"),
        (980, 150, 1280, 250, "特征构建\n时间/天气/课程/历史"),
        (980, 330, 1280, 430, "预测模型\n规则加权/时间序列"),
        (980, 510, 1280, 610, "结果输出\n备餐建议/风险提示"),
    ]
    for x1, y1, x2, y2, text in boxes:
        d.rounded_rectangle((x1, y1, x2, y2), radius=18, fill=(234, 242, 248), outline=(31, 78, 121), width=3)
        draw_centered(d, (x1, y1, x2, y2), text, font)
    arrow(d, (340, 200), (520, 275))
    arrow(d, (340, 380), (520, 290))
    arrow(d, (340, 560), (520, 305))
    arrow(d, (820, 290), (980, 200))
    arrow(d, (820, 290), (980, 380))
    arrow(d, (1130, 430), (1130, 510))
    d.text((105, 680), "说明：系统先将多源数据按统一粒度聚合，再构造特征并输出预测、误差和风险结果。", font=small, fill=(80, 80, 80))
    img.save(path)


def save_weather_factor_chart(path):
    img = Image.new("RGB", (1400, 760), "white")
    d = ImageDraw.Draw(img)
    title_font = get_font(42, True)
    font = get_font(26)
    small = get_font(22)
    d.text((420, 35), "天气修正系数示意图", font=title_font, fill=(11, 37, 69))
    data = [("晴/多云", 1.00), ("阴", 1.05), ("小雨", 1.12), ("大雨/雪", 1.20)]
    x0, y0, w, h = 170, 610, 1020, 430
    d.line((x0, y0, x0 + w, y0), fill=(80, 80, 80), width=3)
    d.line((x0, y0, x0, y0 - h), fill=(80, 80, 80), width=3)
    maxv = 1.25
    colors = [(122, 178, 211), (80, 170, 150), (245, 174, 90), (218, 88, 88)]
    bar_w = 150
    gap = 100
    for i, (label, val) in enumerate(data):
        x = x0 + 95 + i * (bar_w + gap)
        bh = int(h * val / maxv)
        d.rounded_rectangle((x, y0 - bh, x + bar_w, y0), radius=10, fill=colors[i])
        d.text((x + 28, y0 - bh - 38), f"{val:.2f}", font=font, fill=(30, 60, 90))
        d.text((x + 5, y0 + 20), label, font=font, fill=(40, 40, 40))
    for tick in [0.8, 1.0, 1.2]:
        y = y0 - int(h * tick / maxv)
        d.line((x0 - 8, y, x0 + w, y), fill=(225, 225, 225), width=1)
        d.text((x0 - 75, y - 14), f"{tick:.1f}", font=small, fill=(90, 90, 90))
    d.text((170, 690), "说明：雨雪天气通常提高就近食堂需求，系统在备餐预测中用该系数修正课程人流与历史销量。", font=small, fill=(80, 80, 80))
    img.save(path)


def save_prediction_error_chart(path):
    img = Image.new("RGB", (1450, 780), "white")
    d = ImageDraw.Draw(img)
    title_font = get_font(42, True)
    font = get_font(24)
    small = get_font(20)
    d.text((390, 35), "备餐预测误差与风险判断示意图", font=title_font, fill=(11, 37, 69))
    windows = ["闽南风味", "砂锅粉面", "轻食简餐", "家常盖饭", "卤味烧腊", "快餐窗口"]
    suggested = [92, 85, 64, 108, 76, 118]
    actual = [80, 91, 58, 104, 95, 110]
    x0, y0, w, h = 140, 620, 1120, 430
    d.line((x0, y0, x0 + w, y0), fill=(80, 80, 80), width=3)
    d.line((x0, y0, x0, y0 - h), fill=(80, 80, 80), width=3)
    maxv = 130
    group_w = 145
    for i, name in enumerate(windows):
        x = x0 + 65 + i * 175
        for j, (val, color) in enumerate([(suggested[i], (72, 126, 176)), (actual[i], (80, 170, 150))]):
            bh = int(h * val / maxv)
            bx = x + j * 45
            d.rounded_rectangle((bx, y0 - bh, bx + 38, y0), radius=5, fill=color)
        d.text((x - 15, y0 + 18), name, font=small, fill=(40, 40, 40))
        diff = suggested[i] - actual[i]
        risk = "剩餐" if diff > 10 else "不足" if diff < -10 else "合理"
        risk_color = (200, 70, 70) if risk != "合理" else (50, 140, 90)
        d.text((x + 5, y0 - max(int(h * max(suggested[i], actual[i]) / maxv), 20) - 35), risk, font=small, fill=risk_color)
    d.rectangle((1090, 120, 1125, 145), fill=(72, 126, 176))
    d.text((1135, 116), "建议备餐份数", font=font, fill=(40, 40, 40))
    d.rectangle((1090, 165, 1125, 190), fill=(80, 170, 150))
    d.text((1135, 161), "实际销量", font=font, fill=(40, 40, 40))
    d.text((140, 700), "说明：备餐差距 = suggested_servings - actual_sales；正值偏大可能剩餐，负值偏大可能供给不足。", font=small, fill=(80, 80, 80))
    img.save(path)


def generate_analysis_figures():
    FIG_DIR.mkdir(exist_ok=True)
    paths = {
        "flow": FIG_DIR / "chapter6_feature_flow.png",
        "weather": FIG_DIR / "chapter6_weather_factor.png",
        "error": FIG_DIR / "chapter6_prediction_error.png",
    }
    save_feature_flow(paths["flow"])
    save_weather_factor_chart(paths["weather"])
    save_prediction_error_chart(paths["error"])
    return paths


def set_run_font(run, size=10.5, bold=False, color=None, font="Calibri"):
    run.font.name = font
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    run.font.size = Pt(size)
    run.bold = bold
    if color:
        run.font.color.rgb = color


def shade(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=90, start=120, bottom=90, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for name, value in {"top": top, "start": start, "bottom": bottom, "end": end}.items():
        node = tc_mar.find(qn(f"w:{name}"))
        if node is None:
            node = OxmlElement(f"w:{name}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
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
    grid = tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            tc_w = cell._tc.get_or_add_tcPr().tcW
            tc_w.set(qn("w:type"), "dxa")
            tc_w.set(qn("w:w"), str(widths[idx]))
            set_cell_margins(cell)


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    if text in {"目录", "1 绪论"}:
        p.paragraph_format.page_break_before = True
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(14 if level == 1 else 8)
    p.paragraph_format.space_after = Pt(6 if level == 1 else 4)
    for run in p.runs:
        set_run_font(run, 16 if level == 1 else 13 if level == 2 else 11.5, True, ACCENT)
    return p


def add_para(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Inches(0.28)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.12
    run = p.add_run(text)
    set_run_font(run, 10.5)
    return p


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.34)
        p.paragraph_format.first_line_indent = Inches(-0.16)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run("• ")
        set_run_font(r, 10.5, True, ACCENT)
        r = p.add_run(item)
        set_run_font(r, 10.5)


def add_table(doc, headers, rows, widths=None, font_size=8.8):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = str(header)
        shade(cell, MID)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for p in cell.paragraphs:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in p.runs:
                set_run_font(run, font_size, True)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cells[i].paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if len(str(value)) <= 14 else WD_ALIGN_PARAGRAPH.LEFT
    if widths:
        set_table_width(table, widths)
    for row in table.rows:
        for cell in row.cells:
            set_cell_margins(cell)
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(0)
                for run in p.runs:
                    set_run_font(run, font_size, run.bold)
    doc.add_paragraph()
    return table


def add_code(doc, code):
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.rows[0].cells[0]
    shade(cell, GRAY)
    set_cell_margins(cell, 110, 150, 110, 150)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    for idx, line in enumerate(code.strip("\n").splitlines()):
        if idx:
            p.add_run("\n")
        run = p.add_run(line.rstrip())
        set_run_font(run, 8.2, False, None, "Menlo")
    set_table_width(table, [9360])
    doc.add_paragraph()


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(text)
    set_run_font(run, 9, False, RGBColor(90, 90, 90))


def add_image(doc, path, caption, width=6.5):
    if path.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(str(path), width=Inches(width))
        add_caption(doc, caption)
    else:
        add_para(doc, f"【图位：{caption}。待补充图片文件：{path}】")


def setup_doc():
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.85)
    section.bottom_margin = Inches(0.85)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(5)
    normal.paragraph_format.line_spacing = 1.12
    return doc


SCHEMA = {
    "canteen_info 食堂信息表": [
        ("canteen_id", "INT", "PK, IDENTITY", "食堂唯一编号"),
        ("canteen_name", "NVARCHAR(50)", "NOT NULL, UNIQUE", "食堂名称"),
        ("area", "NVARCHAR(50)", "NOT NULL", "所在区域"),
        ("max_capacity", "INT", "CHECK > 0", "最大容纳人数"),
        ("nearest_teaching_building", "NVARCHAR(50)", "NOT NULL", "最近教学楼"),
        ("latitude", "DECIMAL(10,6)", "CHECK -90~90", "近似纬度"),
        ("longitude", "DECIMAL(10,6)", "CHECK -180~180", "近似经度"),
    ],
    "window_info 窗口信息表": [
        ("window_id", "INT", "PK, IDENTITY", "窗口编号"),
        ("canteen_id", "INT", "FK", "所属食堂"),
        ("window_name", "NVARCHAR(50)", "联合唯一", "窗口名称"),
        ("cuisine_type", "NVARCHAR(30)", "NOT NULL", "菜系类型"),
        ("floor_no", "INT", "DEFAULT 1, CHECK 1~5", "所在楼层"),
        ("is_open", "BIT", "DEFAULT 1", "是否营业"),
    ],
    "dish_info 菜品信息表": [
        ("dish_id", "INT", "PK, IDENTITY", "菜品编号"),
        ("dish_name", "NVARCHAR(80)", "联合唯一", "菜品名称"),
        ("window_id", "INT", "FK", "所属窗口"),
        ("price", "DECIMAL(8,2)", "CHECK > 0", "价格"),
        ("calories_kcal", "INT", "CHECK >= 0", "热量"),
        ("protein_g", "DECIMAL(6,2)", "CHECK >= 0", "蛋白质"),
        ("is_available", "BIT", "DEFAULT 1", "是否在售"),
    ],
    "student_info 学生信息表": [
        ("student_id", "INT", "PK, IDENTITY", "学生编号"),
        ("student_no", "VARCHAR(20)", "UNIQUE", "学号"),
        ("student_name", "NVARCHAR(40)", "NOT NULL", "姓名"),
        ("gender", "CHAR(1)", "CHECK M/F", "性别"),
        ("major", "NVARCHAR(60)", "NOT NULL", "专业"),
        ("grade_year", "INT", "CHECK 2020~2030", "入学年份"),
    ],
    "course_schedule 课程表": [
        ("course_id", "INT", "PK, IDENTITY", "课程编号"),
        ("course_name", "NVARCHAR(80)", "NOT NULL", "课程名称"),
        ("classroom", "NVARCHAR(50)", "NOT NULL", "教室"),
        ("teaching_building", "NVARCHAR(50)", "NOT NULL", "教学楼"),
        ("start_time", "TIME(0)", "CHECK start < end", "上课时间"),
        ("end_time", "TIME(0)", "CHECK start < end", "下课时间"),
        ("student_count", "INT", "CHECK > 0", "上课人数"),
        ("weekday", "TINYINT", "CHECK 1~7", "星期"),
    ],
    "weather_log 天气记录表": [
        ("weather_id", "INT", "PK, IDENTITY", "天气编号"),
        ("weather_date", "DATE", "UNIQUE", "日期"),
        ("weather_type", "NVARCHAR(20)", "CHECK 枚举", "天气类型"),
        ("temperature_c", "DECIMAL(5,2)", "CHECK -30~50", "平均气温"),
        ("is_workday", "BIT", "NOT NULL", "是否工作日"),
    ],
    "traffic_monitoring 客流监测表": [
        ("traffic_id", "BIGINT", "PK, IDENTITY", "监测记录编号"),
        ("canteen_id", "INT", "FK", "食堂编号"),
        ("monitor_time", "DATETIME2(0)", "NOT NULL", "监测时间"),
        ("enter_count", "INT", "DEFAULT 0", "进入人数"),
        ("leave_count", "INT", "DEFAULT 0", "离开人数"),
        ("stay_count", "INT", "DEFAULT 0", "滞留人数"),
        ("avg_queue_seconds", "INT", "DEFAULT 0", "平均排队秒数"),
    ],
    "orders 订单表": [
        ("order_id", "BIGINT", "PK, IDENTITY", "订单编号"),
        ("student_id", "INT", "FK", "学生编号"),
        ("dish_id", "INT", "FK", "菜品编号"),
        ("weather_id", "INT", "FK, NULL", "天气编号"),
        ("order_time", "DATETIME2(0)", "NOT NULL", "下单时间"),
        ("quantity", "INT", "CHECK > 0", "数量"),
        ("paid_amount", "DECIMAL(10,2)", "CHECK >= 0", "实付金额"),
    ],
    "meal_prep_plan 备餐计划表": [
        ("plan_id", "INT", "PK, IDENTITY", "计划编号"),
        ("canteen_id", "INT", "FK", "食堂编号"),
        ("window_id", "INT", "FK", "窗口编号"),
        ("plan_date", "DATE", "联合唯一", "计划日期"),
        ("meal_period", "NVARCHAR(20)", "CHECK 早餐/午餐/晚餐", "餐段"),
        ("predicted_traffic", "INT", "CHECK >= 0", "预测客流"),
        ("suggested_servings", "INT", "CHECK >= 0", "建议备餐份数"),
        ("actual_sales", "INT", "DEFAULT 0", "实际销量"),
        ("generated_at", "DATETIME2(0)", "DEFAULT SYSDATETIME()", "生成时间"),
    ],
}


def main():
    analysis_figs = generate_analysis_figures()
    doc = setup_doc()

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_before = Pt(70)
    r = title.add_run("多源数据融合的智慧食堂备餐与膳食管理系统")
    set_run_font(r, 22, True, RGBColor(11, 37, 69))
    subtitle = doc.add_paragraph()
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = subtitle.add_run("数据库系统课程实验报告")
    set_run_font(r, 16, True, ACCENT)
    for item in ["数据库平台：SQL Server 2022", "前端展示：Streamlit + Plotly", "分析模块：pandas + scipy + statsmodels", "项目场景：厦门大学翔安校区"]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_run_font(p.add_run(item), 11)

    add_heading(doc, "目录", 1)
    for item in [
        "1 绪论", "2 需求分析", "3 系统总体设计", "4 数据库结构设计",
        "5 SQL Server 数据库实现", "6 数据挖掘与备餐预测分析",
        "7 查询分析与前端结果展示", "8 总结与展望",
    ]:
        p = doc.add_paragraph(item)
        p.paragraph_format.left_indent = Inches(0.2)
        set_run_font(p.runs[0], 10.5)

    add_heading(doc, "1 绪论", 1)
    add_heading(doc, "1.1 项目背景与意义", 2)
    for text in [
        "高校食堂具有明显的时段集中性。上午课程结束、下午课程结束以及晚间活动结束后，大量学生会在较短时间内进入食堂，热门窗口容易排队，冷门窗口又可能出现备餐过量。传统备餐依赖经验，难以及时综合课程人数、天气变化、历史销量和实时客流等因素。",
        "课程表、天气、订单、客流、菜品营养等数据原本分散在不同业务场景中。如果将这些数据统一进入数据库，并围绕食堂、窗口、菜品、学生、订单和备餐计划建立关系，就可以把零散记录转化为可查询、可分析、可展示的管理依据。",
        "从数据库课程角度看，本项目覆盖概念结构设计、逻辑结构设计、完整性约束、索引、视图、存储过程、触发器、复杂查询与分析应用，能够体现数据库系统从设计到实现再到应用展示的完整过程。",
        "系统服务对象包括学生、食堂管理人员和系统管理员。学生关注拥挤度和饮食营养，管理人员关注销量、备餐误差和剩餐风险，管理员负责基础数据维护和系统运行管理。",
    ]:
        add_para(doc, text)

    add_heading(doc, "1.2 系统建设目标", 2)
    add_para(doc, "本系统旨在构建一个集数据存储、数据管理、数据挖掘、备餐预测和前端可视化展示于一体的智慧食堂管理系统。底层使用 SQL Server 组织食堂、窗口、菜品、学生、课程、天气、订单、客流和备餐计划等数据；上层通过 Streamlit 页面展示食堂拥挤度、窗口销量、学生营养统计、天气影响和备餐预测结果。")
    add_bullets(doc, [
        "建立规范化的智慧食堂数据库，完成 9 张核心表及主键、外键、唯一约束、检查约束设计。",
        "统一管理订单、客流、天气、课程和菜品营养数据，支撑跨表查询和统计分析。",
        "通过数据挖掘方法分析销量规律、天气影响、就餐高峰和客流异常。",
        "根据课程人数、天气因素和历史销量生成备餐预测，记录建议备餐份数和实际销量。",
        "通过前端页面展示数据库查询结果和分析图表，使学生、管理人员和管理员能够直接理解数据结果。",
        "支持学生查看食堂拥挤度和个人营养统计，支持管理人员查看销量排行、备餐计划与预测误差。",
    ])

    add_heading(doc, "2 需求分析", 1)
    add_heading(doc, "2.1 用户角色分析", 2)
    add_table(doc, ["用户角色", "主要关注点", "前端功能"], [
        ("学生用户", "哪个食堂拥挤、个人饮食是否均衡", "查看食堂拥挤度、查看每日营养摄入"),
        ("食堂管理人员", "窗口销量、备餐数量、剩餐风险", "查看销量排行、备餐计划、预测误差"),
        ("系统管理员", "基础数据维护、系统运行状态", "管理学生、菜品、窗口、天气、课程数据"),
    ], [1700, 3500, 4160])

    add_heading(doc, "2.2 功能需求分析", 2)
    add_bullets(doc, [
        "基础信息管理：维护食堂、窗口、菜品、学生等主数据。",
        "课程表与天气数据管理：记录课程时间、下课人数、天气类型、温度和工作日信息。",
        "订单数据管理：记录学生下单、菜品、数量、金额和下单时间。",
        "客流监测管理：记录各食堂进入人数、离开人数、滞留人数和平均排队时间。",
        "备餐计划管理：按日期、食堂、窗口和餐段记录预测客流、建议备餐份数、实际销量。",
        "膳食营养统计：基于订单和菜品营养字段统计学生每日热量、蛋白质和消费金额。",
        "查询统计与前端展示：将 SQL 查询和视图结果以统计卡片、表格、折线图、柱状图、饼图、热力图等形式展示。",
        "数据挖掘与预测分析：实现销量预测、What-if 模拟、趋势分解、相关性分析和异常检测。",
    ])

    add_heading(doc, "2.3 数据需求分析", 2)
    add_table(doc, ["数据源", "主要字段", "用途"], [
        ("课程表数据", "教学楼、上课时间、下课时间、课程人数、星期", "估计下课后潜在就餐人流"),
        ("天气数据", "日期、天气类型、温度、是否工作日", "分析天气影响并修正需求预测"),
        ("客流数据", "食堂、监测时间、进入人数、离开人数、滞留人数、排队时长", "计算拥挤度和客流趋势"),
        ("订单数据", "学生、菜品、天气、时间、数量、金额", "统计销量、营养摄入和实际销售"),
        ("菜品营养数据", "窗口、菜名、价格、热量、蛋白质、在售状态", "支持营养统计和菜品分析"),
        ("食堂窗口数据", "食堂名称、容量、区域、窗口名称、菜系类型", "支撑窗口维度和食堂维度分析"),
    ], [1700, 3900, 3760])

    add_heading(doc, "2.4 业务流程分析", 2)
    add_image(doc, FLOW_IMAGE, "图2-1 智慧食堂备餐与膳食管理系统业务流程图", 6.7)
    add_para(doc, "系统首先采集课程表、天气、历史订单和实时客流数据，经过数据库统一存储和预处理后，进行客流与销量预测，并生成备餐计划。就餐过程中，实际订单和客流数据持续更新，系统通过触发器和查询分析回填实际销量，计算预测误差和剩餐风险，并将结果展示在前端页面中，为下一轮备餐优化提供依据。")

    add_heading(doc, "3 系统总体设计", 1)
    add_heading(doc, "3.1 系统功能模块设计", 2)
    add_table(doc, ["模块", "输入数据", "输出结果"], [
        ("基础数据管理模块", "食堂、窗口、菜品、学生、课程、天气", "规范化基础数据"),
        ("订单与销量统计模块", "订单、菜品、窗口、食堂", "菜品销量、窗口销量、销售额"),
        ("客流监测与拥挤预警模块", "客流记录、食堂容量", "容量占比、排队时长、拥挤等级"),
        ("膳食营养分析模块", "订单、菜品营养字段", "学生日热量、蛋白质、消费金额"),
        ("数据挖掘与预测模块", "历史订单、课程人数、天气、客流", "预测客流、建议备餐份数、剩餐风险"),
        ("前端可视化展示模块", "查询结果、视图结果、预测结果", "图表、表格、统计卡片、分析页面"),
    ], [2250, 3550, 3560])

    add_heading(doc, "3.2 系统数据流设计", 2)
    add_para(doc, "系统数据流可以分为四层：数据来源层包括课程表、天气、订单、客流、菜品营养、食堂窗口；数据库存储层包括 SQL Server 中的 9 张核心表；分析处理层包括视图、存储过程、触发器和 Python 分析算法；前端展示层包括拥挤度页面、销量页面、天气影响页面、营养页面、备餐预测页面和预测分析页面。")
    add_code(doc, """flowchart LR
    A[课程表/天气/订单/客流/菜品数据] --> B[SQL Server 数据库]
    B --> C[视图查询]
    B --> D[存储过程生成备餐计划]
    B --> E[触发器回填实际销量]
    B --> F[数据挖掘与预测算法]
    C --> G[Streamlit 前端页面]
    D --> G
    E --> G
    F --> G""")
    add_caption(doc, "图3-1 系统数据流图（Mermaid 源码，可后期替换为正式图片）")

    add_heading(doc, "3.3 系统技术路线", 2)
    add_heading(doc, "3.3.1 数据库技术路线", 3)
    add_para(doc, "数据库层使用 SQL Server 2022。项目脚本按 01_create_database、02_create_tables、03_insert_sample_data、04_views、05_procedures、06_triggers、07_indexes、08_analysis_queries 的顺序组织，覆盖数据库创建、建表、插数、视图、存储过程、触发器、索引和分析查询。")
    add_heading(doc, "3.3.2 前端技术路线", 3)
    add_para(doc, "前端采用 Streamlit 多页面应用，图表使用 Plotly 生成。系统通过 pymssql 连接 SQL Server，并在 app/queries.py 中封装查询函数；页面通过统计卡片、仪表盘、折线图、柱状图、饼图、热力图、散点图和数据表展示数据库查询结果。")
    add_heading(doc, "3.3.3 数据挖掘与预测技术路线", 3)
    add_para(doc, "分析层使用 pandas、scipy、statsmodels 等库，结合 SQL 统计结果进行需求预测、相关性分析、趋势分解和异常检测。备餐计划存储过程采用课程人数、天气修正因子和窗口历史平均销量进行规则加权预测；前端预测分析页面提供 Holt-Winters、线性趋势和 What-if 需求模拟。")
    add_heading(doc, "3.3.4 模拟数据更新路线", 3)
    add_para(doc, "基础模拟数据由 SQL 脚本插入，扩展数据由 data_gen/generate_all.py 生成。扩展脚本会生成 500 名学生、182 天天气、35 条课程、2184 条客流、5046 条订单和 6552 条备餐计划。订单插入后，触发器可以将新增销量自动累计到 meal_prep_plan.actual_sales，前端刷新后即可展示最新查询结果。")

    add_heading(doc, "4 数据库结构设计", 1)
    add_heading(doc, "4.1 实体分析", 2)
    add_para(doc, "系统核心实体包括学生、食堂、窗口、菜品、订单、课程表、天气、客流记录和备餐计划。食堂、窗口、菜品和学生属于基础实体，订单和客流属于业务过程数据，课程表与天气属于外部影响数据，备餐计划属于预测与管理结果数据。")

    add_heading(doc, "4.2 数据表结构设计", 2)
    for name, rows in SCHEMA.items():
        add_heading(doc, name, 3)
        add_table(doc, ["字段名", "数据类型", "约束/默认值", "字段说明"], rows, [1800, 1900, 2750, 2910], 8.2)

    add_heading(doc, "4.3 实体关系分析", 2)
    add_table(doc, ["主实体", "从实体", "关系", "说明"], [
        ("canteen_info", "window_info", "1:N", "一个食堂包含多个窗口"),
        ("window_info", "dish_info", "1:N", "一个窗口销售多个菜品"),
        ("student_info", "orders", "1:N", "一个学生可以产生多笔订单"),
        ("dish_info", "orders", "1:N", "一个菜品可以出现在多笔订单中"),
        ("weather_log", "orders", "1:N", "订单可关联下单日期的天气"),
        ("canteen_info", "traffic_monitoring", "1:N", "一个食堂有多条客流监测记录"),
        ("canteen_info", "meal_prep_plan", "1:N", "一个食堂有多条备餐计划"),
        ("window_info", "meal_prep_plan", "1:N", "一个窗口按日期和餐段生成计划"),
    ], [1900, 2300, 1000, 4160])

    add_heading(doc, "4.4 E-R 图设计", 2)
    add_image(doc, ER_IMAGE, "图4-1 智慧食堂系统 E-R 图", 6.5)
    add_code(doc, """erDiagram
    CANTEEN_INFO ||--o{ WINDOW_INFO : contains
    WINDOW_INFO ||--o{ DISH_INFO : sells
    STUDENT_INFO ||--o{ ORDERS : places
    DISH_INFO ||--o{ ORDERS : included_in
    WEATHER_LOG ||--o{ ORDERS : affects
    CANTEEN_INFO ||--o{ TRAFFIC_MONITORING : records
    CANTEEN_INFO ||--o{ MEAL_PREP_PLAN : has
    WINDOW_INFO ||--o{ MEAL_PREP_PLAN : plans""")
    add_para(doc, "上图表现了系统的主要实体和关系。订单表连接学生、菜品和天气，是销量统计和营养统计的核心事实表；备餐计划表连接食堂和窗口，用于保存预测客流、建议备餐份数和实际销量。")

    add_heading(doc, "4.5 完整性约束设计", 2)
    add_bullets(doc, [
        "实体完整性：所有核心表均设置主键，canteen_id、window_id、dish_id、student_id、weather_id、traffic_id、order_id、plan_id 等字段唯一标识记录。",
        "参照完整性：窗口引用食堂，菜品引用窗口，订单引用学生、菜品和天气，客流引用食堂，备餐计划引用食堂和窗口。",
        "用户自定义完整性：容量、价格、热量、蛋白质、数量、金额、客流人数和备餐数量等字段均设置非负或大于零检查约束。",
        "唯一约束：食堂名称唯一，学生学号唯一，天气日期唯一，窗口在同一食堂内名称唯一，菜品在同一窗口内名称唯一，备餐计划按窗口、日期、餐段唯一。",
    ])

    add_heading(doc, "4.6 规范化分析", 2)
    add_para(doc, "系统表结构基本满足第三范式。食堂和窗口分表保存，避免在菜品和订单中重复保存食堂信息；订单表只保存学生、菜品、天气、时间、数量和金额，不重复保存菜品价格、热量、蛋白质等可由菜品表获得的信息；备餐计划单独成表，避免将预测字段混入订单事实表。这样的设计减少了冗余和更新异常，也便于后续扩展更多分析维度。")

    add_heading(doc, "5 SQL Server 数据库实现", 1)
    add_heading(doc, "5.1 数据库创建", 2)
    add_code(doc, """CREATE DATABASE SmartCanteenDB;
GO
USE SmartCanteenDB;
GO""")

    add_heading(doc, "5.2 数据表创建", 2)
    add_para(doc, "数据表创建脚本位于 sql/02_create_tables.sql。下面以 orders 表为例，可以看到主键、外键和 CHECK 约束同时存在，既保证订单记录唯一，也保证学生、菜品和天气引用合法。")
    add_code(doc, """CREATE TABLE dbo.orders (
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
);""")

    add_heading(doc, "5.3 数据插入与模拟数据说明", 2)
    add_table(doc, ["数据表", "基础脚本记录数", "扩展后记录数", "说明"], [
        ("canteen_info", "3", "3", "食堂基础数据"),
        ("window_info", "12", "12", "窗口基础数据"),
        ("dish_info", "36", "36", "菜品与营养数据"),
        ("student_info", "80", "500", "学生模拟数据"),
        ("course_schedule", "20", "35", "课程安排"),
        ("weather_log", "30", "182", "天气数据"),
        ("traffic_monitoring", "360", "2184", "客流监测数据"),
        ("orders", "720", "5046", "模拟订单数据"),
        ("meal_prep_plan", "360", "6552", "备餐计划数据"),
    ], [2100, 1700, 1700, 3860])

    add_heading(doc, "5.4 模拟数据更新设计", 2)
    add_para(doc, "系统通过 SQL 脚本和 Python 扩展脚本对订单、客流和备餐计划进行动态模拟。订单数据模拟学生在不同日期、餐段和窗口的消费行为；客流数据模拟食堂在不同时段的进入、离开、滞留和排队情况；备餐计划根据课程人数、天气和历史销量生成。当前端页面刷新时，系统读取数据库最新数据，展示实时或准实时的拥挤度、销量和备餐分析结果。")

    add_heading(doc, "5.5 索引设计", 2)
    add_table(doc, ["索引名称", "所在表", "字段", "用途"], [
        ("IX_orders_order_time", "orders", "order_time", "按日期范围筛选订单"),
        ("IX_orders_dish_time", "orders", "dish_id, order_time INCLUDE quantity, paid_amount", "菜品销量统计"),
        ("IX_orders_student_time", "orders", "student_id, order_time INCLUDE quantity, paid_amount", "学生消费和营养分析"),
        ("IX_traffic_monitor_time", "traffic_monitoring", "canteen_id, monitor_time DESC", "查询最新客流记录"),
        ("IX_plan_date_period", "meal_prep_plan", "plan_date, meal_period, canteen_id", "备餐计划查询与更新"),
    ], [2200, 1900, 3300, 1960])

    add_heading(doc, "5.6 视图设计", 2)
    add_bullets(doc, [
        "v_current_canteen_crowding：取每个食堂最新客流记录，计算容量使用率和拥挤等级。",
        "v_student_daily_nutrition：按学生和日期汇总用餐份数、总热量、总蛋白质、总消费金额。",
        "v_window_daily_sales：按窗口、日期和餐段汇总销售份数与销售额。",
    ])
    add_code(doc, """CREATE OR ALTER VIEW dbo.v_current_canteen_crowding AS
WITH latest AS (
    SELECT tm.*, ROW_NUMBER() OVER (
        PARTITION BY tm.canteen_id ORDER BY tm.monitor_time DESC
    ) AS rn
    FROM dbo.traffic_monitoring AS tm
)
SELECT c.canteen_name, latest.stay_count, c.max_capacity,
       latest.avg_queue_seconds,
       CAST(latest.stay_count * 1.0 / c.max_capacity AS DECIMAL(8,4)) AS capacity_usage_rate,
       CASE
           WHEN latest.stay_count >= c.max_capacity * 0.90 OR latest.avg_queue_seconds >= 420 THEN N'拥挤'
           WHEN latest.stay_count >= c.max_capacity * 0.65 OR latest.avg_queue_seconds >= 240 THEN N'较忙'
           ELSE N'正常'
       END AS crowding_level
FROM latest
JOIN dbo.canteen_info AS c ON latest.canteen_id = c.canteen_id
WHERE latest.rn = 1;""")

    add_heading(doc, "5.7 存储过程设计", 2)
    add_para(doc, "sp_generate_meal_prep_plan 根据计划日期、食堂和餐段生成或更新备餐计划。其核心逻辑是：根据日期换算星期，统计对应餐段下课课程人数；读取天气类型设置天气修正系数；计算窗口历史平均销量；最后使用 MERGE 将预测客流和建议备餐份数写入 meal_prep_plan。")
    add_code(doc, """predicted_traffic =
    ROUND((course_people / 12.0 + avg_sales) * weather_factor, 0)

suggested_servings =
    ROUND((course_people / 12.0 + avg_sales) * weather_factor * 1.12, 0)""")

    add_heading(doc, "5.8 触发器设计", 2)
    add_para(doc, "trg_orders_update_meal_prep_actual_sales 是订单插入后的触发器。系统根据订单时间判断餐段，按窗口、日期和餐段汇总新增销量，再累加到备餐计划表的 actual_sales 字段。")
    add_code(doc, """CREATE OR ALTER TRIGGER dbo.trg_orders_update_meal_prep_actual_sales
ON dbo.orders
AFTER INSERT
AS
BEGIN
    ;WITH inserted_sales AS (
        SELECT w.window_id, CAST(i.order_time AS DATE) AS plan_date,
               CASE WHEN CAST(i.order_time AS TIME) < '10:30' THEN N'早餐'
                    WHEN CAST(i.order_time AS TIME) < '14:00' THEN N'午餐'
                    ELSE N'晚餐' END AS meal_period,
               SUM(i.quantity) AS added_quantity
        FROM inserted AS i
        JOIN dbo.dish_info AS d ON i.dish_id = d.dish_id
        JOIN dbo.window_info AS w ON d.window_id = w.window_id
        GROUP BY w.window_id, CAST(i.order_time AS DATE),
                 CASE WHEN CAST(i.order_time AS TIME) < '10:30' THEN N'早餐'
                      WHEN CAST(i.order_time AS TIME) < '14:00' THEN N'午餐'
                      ELSE N'晚餐' END
    )
    UPDATE p
    SET actual_sales = p.actual_sales + s.added_quantity
    FROM dbo.meal_prep_plan AS p
    JOIN inserted_sales AS s
      ON p.window_id = s.window_id
     AND p.plan_date = s.plan_date
     AND p.meal_period = s.meal_period;
END;""")

    add_heading(doc, "6 数据挖掘与备餐预测分析", 1)
    add_heading(doc, "6.1 数据挖掘目标", 2)
    add_para(doc, "数据挖掘部分的目标不是单独展示算法，而是把数据库中的多源记录转化为可解释的管理结论。系统围绕“谁在什么时间到哪个食堂买了什么、当时天气和客流如何、备餐计划与实际销量差多少”这一问题链条展开分析。")
    add_bullets(doc, [
        "发现不同窗口和菜品的销量规律。",
        "分析天气、温度、工作日对客流和订单的影响。",
        "识别午餐、晚餐等高峰时段以及异常订单或异常客流。",
        "预测不同窗口未来销量和备餐需求。",
        "判断剩餐风险和供给不足风险。",
    ])
    add_table(doc, ["分析任务", "使用数据表", "输出结果", "前端展示位置"], [
        ("拥挤度识别", "traffic_monitoring, canteen_info", "容量占比、排队时间、拥挤等级", "食堂拥挤度页面"),
        ("销量规律分析", "orders, dish_info, window_info", "菜品排行、窗口销量、餐段分布", "订单与销量分析页面"),
        ("天气影响分析", "weather_log, orders, traffic_monitoring", "温度相关性、天气分组统计", "天气影响分析页面"),
        ("营养摄入统计", "orders, student_info, dish_info", "热量、蛋白质、消费金额", "学生营养分析页面"),
        ("备餐预测分析", "course_schedule, weather_log, orders, meal_prep_plan", "预测客流、建议备餐、误差风险", "备餐计划与预测页面"),
        ("趋势与异常检测", "orders, traffic_monitoring", "未来销量、趋势方向、异常日期", "预测分析页面"),
    ], [1800, 2900, 2500, 2160])

    add_heading(doc, "6.2 数据预处理", 2)
    add_para(doc, "系统从 orders 提取订单时间、菜品、数量和金额；从 dish_info 与 window_info 获得菜品所属窗口；从 weather_log 获得天气类型、温度和工作日信息；从 course_schedule 获得下课时间和课程人数；从 traffic_monitoring 获得进入人数、滞留人数和排队时间；最后按日期、餐段、食堂和窗口聚合。")
    add_para(doc, "预处理的第一步是统一时间粒度。订单表中的 order_time 是 DATETIME2 类型，客流表中的 monitor_time 也是 DATETIME2 类型，天气表以 weather_date 按天记录。系统在查询时通过 CAST(order_time AS DATE) 和 CAST(monitor_time AS DATE) 将订单、客流与天气对齐；同时根据订单小时划分早餐、午餐、晚餐，其中 10:30 之前为早餐，10:30 至 14:00 为午餐，14:00 之后为晚餐。")
    add_para(doc, "第二步是建立分析维度。订单本身只记录 dish_id，但销量分析需要窗口和食堂维度，因此需要通过 dish_info 连接 window_info，再连接 canteen_info；营养分析需要热量和蛋白质，因此订单需要连接 dish_info；天气分析需要订单日期与天气日期匹配；备餐误差分析需要把 meal_prep_plan 中的 plan_date、meal_period、window_id 与订单聚合结果对齐。")
    add_para(doc, "第三步是处理缺失和默认值。存储过程在目标日期没有天气记录时默认按晴天处理；窗口没有历史销量时默认平均销量为 30；课程人数没有匹配记录时默认课程人流基数为 120。这样可以避免演示数据不完整时预测过程无法运行。")
    add_image(doc, analysis_figs["flow"], "图6-1 数据挖掘与备餐预测处理流程", 6.6)

    add_heading(doc, "6.3 特征构建", 2)
    add_table(doc, ["特征类型", "示例字段", "作用"], [
        ("时间特征", "日期、星期、餐段、小时", "区分午餐、晚餐和工作日规律"),
        ("天气特征", "天气类型、温度、是否工作日", "修正客流和订单需求"),
        ("课程特征", "下课时间、课程人数、教学楼", "估计潜在就餐人流"),
        ("历史销量特征", "窗口历史销量、菜品历史销量", "预测备餐需求"),
        ("客流特征", "进入人数、滞留人数、排队时间", "判断拥挤程度和实际需求"),
    ], [1700, 3400, 4260])
    add_para(doc, "时间特征主要解决“什么时候吃饭”的问题。订单分析按日、按小时、按餐段聚合，前端的订单热力图使用 weekday 与 hour 形成二维矩阵，能够直观看到午餐和晚餐高峰。备餐计划存储过程则根据 plan_date 换算 weekday，再用课程表中 end_time 所在区间匹配早餐、午餐或晚餐潜在人流。")
    add_para(doc, "天气特征主要解决“外部环境如何改变需求”的问题。系统将 weather_type 映射为天气修正系数，大雨和雪对应 1.20，小雨对应 1.12，阴天对应 1.05，晴天或多云对应 1.00。温度字段还用于前端 What-if 模拟：低温会适当提高需求，高温会降低需求，休息日和考试周则进一步调整需求。")
    add_image(doc, analysis_figs["weather"], "图6-2 天气修正系数示意图", 6.4)
    add_para(doc, "历史销量特征主要解决“窗口平时能卖多少”的问题。系统使用 v_window_daily_sales 视图按窗口、日期、餐段统计销量，在生成计划时读取目标日期之前同餐段的历史平均销量。相比只看课程人数，这种做法能体现不同窗口本身的受欢迎程度差异。")

    add_heading(doc, "6.4 备餐预测方法", 2)
    add_para(doc, "数据库存储过程采用基于规则和加权统计的预测模型。系统先统计目标餐段相关课程的下课人数，作为基础潜在人流；再根据天气类型设置修正系数，例如大雨和雪按 1.20、小雨按 1.12、阴天按 1.05；之后结合窗口历史平均销量计算预测客流，并乘以安全冗余系数 1.12 得到建议备餐份数。")
    add_para(doc, "前端预测分析页面进一步提供 Holt-Winters 季节性预测和线性趋势预测。若历史序列不足两个季节周期，系统自动退化为线性趋势预测，保证页面在数据量较小时仍然可用。")
    add_code(doc, """def what_if_demand(base_demand, temperature, is_workday, is_exam_period=False):
    factor = 1.0
    if temperature < 15:
        factor *= 1.08
    elif temperature > 30:
        factor *= 0.92
    if not is_workday:
        factor *= 0.6
    if is_exam_period:
        factor *= 0.85
    return round(base_demand * factor, 1)""")
    add_para(doc, "Holt-Winters 方法适合处理带有周周期的窗口销量序列。系统在 app/analytics/forecasting.py 中维护 level、trend 和 seasonal 三类分量，并输出未来 7 天预测值以及上下界。若历史数据长度小于两个季节周期，系统调用 linear_trend_forecast，用一次线性拟合生成未来需求，降低小样本场景下的运行风险。")
    add_para(doc, "What-if 模拟用于解释不同条件对需求的影响。页面提供基础需求量、温度、是否工作日、是否考试周等控制项，用户调整参数后可以立即看到预测需求变化。这类模型虽然简单，但可解释性强，适合课程项目中说明影响因素和管理决策之间的关系。")

    add_heading(doc, "6.5 预测误差与剩餐风险分析", 2)
    add_para(doc, "系统使用 suggested_servings - actual_sales 表示备餐差距。如果结果大于 0，说明建议备餐份数高于实际销量，可能存在剩餐；如果结果小于 0，说明实际销量超过建议备餐份数，可能供给不足；如果误差接近 0，说明备餐较合理。前端页面用散点图、误差趋势图和窗口供需差距图展示该结果。")
    add_table(doc, ["误差区间", "含义", "风险判断", "管理建议"], [
        ("-10 ~ 20", "建议备餐与实际销量接近", "供需较匹配", "保持当前备餐策略"),
        ("> 20", "建议备餐明显高于实际销量", "可能剩餐", "下调该窗口下一轮备餐量"),
        ("< -10", "实际销量明显高于建议备餐", "可能供给不足", "上调该窗口下一轮备餐量"),
    ], [1500, 3100, 2100, 2660])
    add_image(doc, analysis_figs["error"], "图6-3 备餐预测误差与风险判断示意图", 6.5)
    add_para(doc, "在前端实现中，备餐计划页面会计算 average absolute error、供需匹配率和计划总数，并通过“预测客流 vs 实际销量”散点图观察预测偏差，通过“各窗口供需差距分析”柱状图判断哪个窗口更容易剩餐或不足，通过“预测误差趋势”折线图观察模型是否逐渐稳定。")

    add_heading(doc, "6.6 数据挖掘结果输出", 2)
    add_bullets(doc, [
        "窗口销量排行与菜品销量排行。",
        "天气类型、温度与客流、订单之间的相关性统计。",
        "学生每日热量、蛋白质和消费金额统计。",
        "备餐计划、实际销量、绝对误差和供需差距。",
        "未来 7 天窗口销量预测、What-if 场景模拟、趋势分解和异常检测结果。",
    ])
    add_para(doc, "这些结果一部分来自 SQL Server 视图和存储过程，例如 v_current_canteen_crowding、v_student_daily_nutrition、v_window_daily_sales 和 sp_generate_meal_prep_plan；另一部分来自前端分析模块，例如 app/analytics/correlation.py 中的 Pearson 相关分析，app/analytics/timeseries.py 中的移动平均和趋势分解，app/analytics/anomaly.py 中的滚动 Z-score 异常检测。数据库负责保证数据结构和查询基础，Python 分析模块负责把查询结果进一步转化为图表和判断结论。")

    add_heading(doc, "7 查询分析与前端结果展示", 1)
    display_sections = [
        ("7.1 食堂拥挤度查询与前端展示", "【图位：食堂拥挤度页面截图。建议包含食堂名称、当前滞留人数、最大容量、容量占比、平均排队时间、拥挤等级和仪表盘。】", "学生可以根据拥挤等级选择食堂，管理者可以根据排队时间和容量占比判断是否需要分流。"),
        ("7.2 高峰时段订单统计与前端展示", "【图位：订单与销量分析页面截图。建议包含日期选择、餐段筛选、订单数、销售份数、销售额、销售趋势图和订单热力图。】", "该页面用于识别早中晚餐销量差异和星期-小时高峰分布，为窗口排班和备餐提供依据。"),
        ("7.3 菜品销量排行与前端展示", "【图位：热销菜品排行截图。建议包含菜品名称、所属食堂、所属窗口、销售数量、销售金额和排名柱状图。】", "排行榜可以帮助管理人员识别热门菜品和低需求菜品，调整菜单供应。"),
        ("7.4 天气对就餐行为的影响分析与前端展示", "【图位：天气影响分析页面截图。建议包含温度-订单散点图、天气分组柱状图、温度与客流叠加趋势和相关性矩阵。】", "该页面将 weather_log 与订单、客流记录关联，展示不同天气类型下的平均客流、订单数量和排队时间差异。"),
        ("7.5 学生膳食营养统计与前端展示", "【图位：学生营养分析页面截图。建议包含学生选择框、每日热量趋势、蛋白质趋势、热量分布和专业对比图。】", "学生可查看个人膳食摄入情况，管理员也可观察群体营养分布，为健康饮食建议提供依据。"),
        ("7.6 备餐计划与实际销量对比展示", "【图位：备餐计划与预测页面截图。建议包含 predicted_traffic、suggested_servings、actual_sales、absolute_error、surplus_or_shortage、预测精度散点图和误差趋势图。】", "管理人员可直观看到每个窗口的预测客流、建议备餐和实际销售差距，从而判断剩餐风险或供给不足风险。"),
    ]
    for title_text, fig_note, analysis in display_sections:
        add_heading(doc, title_text, 2)
        add_para(doc, fig_note)
        add_para(doc, analysis)
    add_heading(doc, "7.7 综合分析", 2)
    add_para(doc, "通过前端页面，数据库中的订单、客流、天气、课程和备餐计划数据不再只是后台表格，而是转化为面向用户的可视化结果。学生可以查看拥挤度和营养统计，食堂管理人员可以查看销量排行和备餐误差，系统管理员可以根据数据变化维护基础信息和优化预测参数。")

    add_heading(doc, "8 总结与展望", 1)
    add_para(doc, "本项目完成了智慧食堂数据库系统的主要设计与实现工作，包括 9 张核心数据表、完整性约束、索引、视图、存储过程、触发器、模拟数据生成、查询分析、数据挖掘和 Streamlit 前端展示。系统能够围绕课程表、天气、订单、客流和菜品营养等多源数据，完成食堂拥挤度分析、销量统计、学生营养统计、备餐计划生成和预测误差展示。")
    add_para(doc, "目前系统数据仍以模拟数据为主，预测模型以规则加权和时间序列方法为主，尚未接入真实校园卡、POS、门禁和传感器数据。后续可进一步接入真实数据源，引入更复杂的机器学习模型，完善学生个性化膳食推荐、管理端预警和备餐策略自动优化功能。")

    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
