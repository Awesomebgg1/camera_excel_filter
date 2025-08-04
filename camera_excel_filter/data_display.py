# data_display.py
import os
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QHBoxLayout, QVBoxLayout,
    QScrollArea, QFrame, QPushButton, QMessageBox
)
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt
from filter_editor import FilterEditor
from utils import apply_filter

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


class MainApp(QWidget):
    def __init__(self, df):
        super().__init__()
        self.setWindowTitle("筛选结果显示（含图片）")
        self.original_df = df
        self.current_df = df
        self.main_layout = QVBoxLayout(self)

        top_bar = QHBoxLayout()
        self.filter_btn = QPushButton("设置筛选条件")
        self.filter_btn.clicked.connect(self.open_filter_editor)
        top_bar.addWidget(self.filter_btn)
        self.main_layout.addLayout(top_bar)

        self.data_container = QVBoxLayout()
        self.main_layout.addLayout(self.data_container)

        self.render_data(df)

        self.editor = None  # 保持对 FilterEditor 的引用

    def render_data(self, df):
        while self.data_container.count():
            item = self.data_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        viewer = DataDisplayWidget(df)
        self.data_container.addWidget(viewer)

    def open_filter_editor(self):
        try:
            self.editor = FilterEditor(on_apply=self.apply_filter_and_refresh)
            self.editor.show()
            print("筛选条件编辑器已弹出")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"打开筛选条件编辑器失败:\n{e}")

    def apply_filter_and_refresh(self, filter_json):
        try:
            mask = apply_filter(self.original_df, filter_json)
            filtered_df = self.original_df[mask]
            self.current_df = filtered_df
            self.render_data(filtered_df)
        except Exception as e:
            QMessageBox.critical(self, "筛选错误", str(e))



def run_qt_display(df):
    import sys
    app = QApplication(sys.argv)
    main_window = MainApp(df)
    main_window.resize(1100, 800)
    main_window.show()
    sys.exit(app.exec())
