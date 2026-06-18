# -*- coding: utf-8 -*-
"""生成 500+ 学生数据"""
import random

random.seed(42)

SURNAMES = [
    "王", "李", "张", "刘", "陈", "杨", "黄", "赵", "周", "吴",
    "徐", "孙", "胡", "朱", "高", "林", "何", "郭", "马", "罗",
    "梁", "宋", "郑", "谢", "韩", "唐", "冯", "于", "董", "萧",
    "程", "曹", "袁", "邓", "许", "傅", "沈", "曾", "彭", "吕",
    "苏", "卢", "蒋", "蔡", "贾", "丁", "魏", "薛", "叶", "阎",
]
GIVEN_NAMES_M = [
    "伟", "强", "磊", "洋", "勇", "军", "杰", "涛", "明", "辉",
    "鹏", "华", "飞", "刚", "波", "宇", "超", "浩", "凯", "斌",
    "志远", "天翔", "文博", "俊杰", "思源", "子轩", "浩然", "宇航", "明哲", "嘉豪",
]
GIVEN_NAMES_F = [
    "芳", "娜", "敏", "静", "丽", "婷", "艳", "慧", "玲", "霞",
    "秀英", "淑芬", "雅婷", "梦瑶", "思琪", "欣怡", "雨薇", "诗涵", "佳琪", "紫萱",
    "心怡", "晓彤", "雅静", "婉婷", "梦洁", "雪芳", "美琳", "莉娜", "小燕", "婷婷",
]
MAJORS = [
    "计算机科学与技术", "软件工程", "数据科学与大数据技术", "人工智能", "信息管理与信息系统",
    "电子工程", "通信工程", "化学", "物理学", "数学",
    "会计学", "金融学", "工商管理", "法学", "新闻传播",
    "生物科学", "海洋科学", "环境科学", "临床医学", "药学",
]


def generate_students(n=500):
    students = []
    for i in range(1, n + 1):
        year = 2022 + (i % 4)
        gender = "M" if random.random() < 0.5 else "F"
        surname = random.choice(SURNAMES)
        given = random.choice(GIVEN_NAMES_M if gender == "M" else GIVEN_NAMES_F)
        name = surname + given
        student_no = f"{year}{i:04d}"
        major = random.choice(MAJORS)
        students.append({
            "student_no": student_no,
            "student_name": name,
            "gender": gender,
            "major": major,
            "grade_year": year,
        })
    return students


def insert_students(conn, students):
    cursor = conn.cursor()
    cursor.execute("DELETE FROM orders")
    cursor.execute("DELETE FROM student_info")
    cursor.execute("DBCC CHECKIDENT ('student_info', RESEED, 0)")
    conn.commit()

    for s in students:
        cursor.execute(
            "INSERT INTO student_info (student_no, student_name, gender, major, grade_year) VALUES (%s,%s,%s,%s,%s)",
            (s["student_no"], s["student_name"], s["gender"], s["major"], s["grade_year"])
        )
    conn.commit()
    print(f"  学生数据: 插入 {len(students)} 条")
    return students


if __name__ == "__main__":
    import pymssql
    conn = pymssql.connect(server="localhost", user="sa", password="YourStrongPassw0rd!",
                           database="SmartCanteenDB", port=1433, autocommit=True)
    students = generate_students(500)
    insert_students(conn, students)
    conn.close()
