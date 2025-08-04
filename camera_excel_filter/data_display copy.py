#data_display.py
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QHBoxLayout, QVBoxLayout, QScrollArea, QFrame
)
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt
import os

class DataDisplayWidget(QWidget):
    def __init__(self, df):
        super().__init__()
        self.setWindowTitle("筛选结果显示（含图片）")
        self.resize(1100, 750)

        main_layout = QVBoxLayout(self)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        container = QWidget()
        scroll.setWidget(container)
        v_layout = QVBoxLayout(container)

        # 设置通用字体
        text_font = QFont()
        text_font.setPointSize(12)

        image_font = QFont()
        image_font.setPointSize(10)

        for idx, (_, row) in enumerate(df.iterrows(), start=1):
            row_layout = QVBoxLayout()  # 每一行单独一个垂直 layout

            # -- 顶部：行号 + 文字信息
            top_layout = QHBoxLayout()

            # 行号
            label_index = QLabel(f"{idx}.")
            label_index.setFont(text_font)
            label_index.setFixedWidth(40)
            label_index.setAlignment(Qt.AlignmentFlag.AlignTop)
            top_layout.addWidget(label_index)

            # 文本字段（除最后一列）
            text_fields = [f"{col}: {row[col]}" for col in df.columns[:-1]]
            label_text = QLabel(" | ".join(text_fields))
            label_text.setFont(text_font)
            label_text.setWordWrap(True)
            label_text.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            label_text.setFixedWidth(700)
            top_layout.addWidget(label_text)

            # 最后一列作为图片路径显示图片及名称
            img_path = row[df.columns[-1]]
            v_img_layout = QVBoxLayout()

            if isinstance(img_path, str) and os.path.exists(img_path):
                pixmap = QPixmap(img_path)
                if not pixmap.isNull():
                    label_img = QLabel()
                    label_img.setPixmap(pixmap.scaledToHeight(120, Qt.TransformationMode.SmoothTransformation))
                    v_img_layout.addWidget(label_img)
                else:
                    v_img_layout.addWidget(QLabel("(图片加载失败)"))
            else:
                v_img_layout.addWidget(QLabel("(无图片或路径无效)"))

            # 显示图片文件名
            base_name = os.path.basename(img_path) if isinstance(img_path, str) else ""
            label_name = QLabel(base_name)
            label_name.setFont(image_font)
            label_name.setAlignment(Qt.AlignmentFlag.AlignHCenter)
            v_img_layout.addWidget(label_name)

            top_layout.addLayout(v_img_layout)
            row_layout.addLayout(top_layout)

            # -- 添加横线分隔符
            line = QFrame()
            line.setFrameShape(QFrame.Shape.HLine)
            line.setFrameShadow(QFrame.Shadow.Sunken)
            row_layout.addWidget(line)

            # 添加整个 row 到主 layout
            v_layout.addLayout(row_layout)

        main_layout.addWidget(scroll)




def run_qt_display(df):
    from PyQt6.QtWidgets import QApplication
    import sys
    app = QApplication(sys.argv)
    w = DataDisplayWidget(df)
    w.show()
    sys.exit(app.exec())
