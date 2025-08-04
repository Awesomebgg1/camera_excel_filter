import pandas as pd
import json
import operator
import os
import sys
import logging
import shutil
import xlwings as xw

from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QHBoxLayout, QVBoxLayout, QScrollArea
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt

# ---------- 设置 logging：双写输出 ----------
def setup_logging(log_path="app.log"):
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)

    formatter = logging.Formatter('[%(asctime)s] %(levelname)s: %(message)s')

    if logger.hasHandlers():
        logger.handlers.clear()

    file_handler = logging.FileHandler(log_path, encoding='utf-8')
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

# ---------- 操作符映射 ----------
ops = {
    ">": operator.gt,
    "<": operator.lt,
    ">=": operator.ge,
    "<=": operator.le,
    "==": operator.eq,
    "!=": operator.ne,
    "in": lambda x, y: x in y,
    "not in": lambda x, y: x not in y
}

def resource_path(relative_path):
    if getattr(sys, 'frozen', False):
        base_path = os.path.dirname(sys.executable)
    else:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def load_config(config_path):
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def apply_filter(df, config):
    logic = config["filter"].get("logic", "and")
    conditions = config["filter"].get("conditions", [])
    bool_series = pd.Series([True] * len(df)) if logic == "and" else pd.Series([False] * len(df))

    for cond in conditions:
        field = cond["field"]
        op = cond["op"]
        value = cond["value"]

        if op == "range":
            if not (isinstance(value, list) and len(value) == 2):
                raise ValueError(f"Range operator requires a list of two values: {value}")
            lower, upper = value
            current = df[field].between(lower, upper)
        elif op in ops:
            if op in ["in", "not in"]:
                current = df[field].apply(lambda x: ops[op](x, value))
            else:
                current = ops[op](df[field], value)
        else:
            raise ValueError(f"Unsupported operator: {op}")

        if logic == "and":
            bool_series &= current
        else:
            bool_series |= current

    return bool_series

# PyQt 显示控件
class DataDisplayWidget(QWidget):
    def __init__(self, df):
        super().__init__()
        self.setWindowTitle("筛选结果显示（含图片）")
        self.resize(900, 600)

        main_layout = QVBoxLayout(self)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        scroll.setWidget(container)
        v_layout = QVBoxLayout(container)

        for _, row in df.iterrows():
            h_layout = QHBoxLayout()

            # 拼接除最后一列外文本字段
            text_fields = []
            for col in df.columns[:-1]:
                text_fields.append(f"{col}: {row[col]}")
            label_text = QLabel(" | ".join(text_fields))
            label_text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            label_text.setFixedWidth(600)
            h_layout.addWidget(label_text)

            # 最后一列作为图片路径显示图片
            img_path = row[df.columns[-1]]
            if isinstance(img_path, str) and os.path.exists(img_path):
                pixmap = QPixmap(img_path)
                if not pixmap.isNull():
                    label_img = QLabel()
                    label_img.setPixmap(pixmap.scaledToHeight(60, Qt.TransformationMode.SmoothTransformation))
                    h_layout.addWidget(label_img)
                else:
                    h_layout.addWidget(QLabel("(图片加载失败)"))
            else:
                h_layout.addWidget(QLabel("(无图片或路径无效)"))

            v_layout.addLayout(h_layout)

        main_layout.addWidget(scroll)

def run_qt_display(df):
    app = QApplication(sys.argv)
    w = DataDisplayWidget(df)
    w.show()
    sys.exit(app.exec())

def main():
    setup_logging("app123.log")
    logging.info("程序启动")

    excel_path = resource_path('data.xlsx')
    config_path = resource_path('config.json')
    output_path = resource_path('output.xlsx')

    if not os.path.exists(excel_path):
        logging.error(f"未找到 Excel 文件：{excel_path}")
        input("按回车退出")
        return
    if not os.path.exists(config_path):
        logging.error(f"未找到配置文件：{config_path}")
        input("按回车退出")
        return

    try:
        # Step 1: 读取数据并筛选
        df = pd.read_excel(excel_path)
        config = load_config(config_path)
        filter_mask = apply_filter(df, config)
        kept_indices = df.index[filter_mask].tolist()
        logging.info(f"筛选完成，保留 {len(kept_indices)} 条记录")

        # Step 2: 复制 Excel 文件（保留图片等格式）
        shutil.copyfile(excel_path, output_path)

        # Step 3: 使用 xlwings 删除未保留的行（保留图片）
        app_xw = xw.App(visible=False)
        wb = app_xw.books.open(output_path)
        sht = wb.sheets[0]

        all_indices = df.index.tolist()
        delete_indices = [i for i in all_indices if i not in kept_indices]
        print(f"删除行索引: {delete_indices}")

        for i in sorted(delete_indices, reverse=True):
            sht.api.Rows(i + 2).Delete()  # Excel数据从第2行开始

        wb.save()
        wb.close()
        app_xw.quit()

        logging.info(f"已保存至 {output_path}")

        # 筛选后数据
        df_kept = df.loc[kept_indices].reset_index(drop=True)

        # 启动 PyQt 显示
        run_qt_display(df_kept)

    except Exception as e:
        logging.exception("处理过程中发生错误")
    finally:
        input("按回车退出...")

if __name__ == "__main__":
    print("程序开始执行")
    logging.info("程序开始执行")
    main()
