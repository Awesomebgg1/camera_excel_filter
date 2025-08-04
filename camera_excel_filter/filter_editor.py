# filter_editor.py
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QFormLayout, QLineEdit, QPushButton, QMessageBox

class FilterEditor(QWidget):
    def __init__(self, on_apply):
        super().__init__()
        self.setWindowTitle("筛选条件编辑器")
        self.conditions = []
        self.on_apply = on_apply

        layout = QVBoxLayout()
        form = QFormLayout()

        self.field_input = QLineEdit()
        self.op_input = QLineEdit()
        self.value_input = QLineEdit()

        form.addRow("字段名", self.field_input)
        form.addRow("操作符(>, <, ==, range)", self.op_input)
        form.addRow("值 (数字 或 数字范围如1,10)", self.value_input)

        layout.addLayout(form)

        self.add_btn = QPushButton("添加条件")
        self.add_btn.clicked.connect(self.add_condition)
        layout.addWidget(self.add_btn)

        self.apply_btn = QPushButton("应用筛选")
        self.apply_btn.clicked.connect(self.apply_filter)
        layout.addWidget(self.apply_btn)

        self.setLayout(layout)

    def add_condition(self):
        try:
            field = self.field_input.text().strip()
            op = self.op_input.text().strip()
            raw_value = self.value_input.text().strip()
            if not field or not op or not raw_value:
                raise ValueError("字段、操作符和值不能为空")

            if op == "range":
                value = [float(v) for v in raw_value.split(',')]
            else:
                value = float(raw_value)

            self.conditions.append({
                "field": field,
                "op": op,
                "value": value
            })

            QMessageBox.information(self, "成功", f"添加条件: {field} {op} {value}")
        except Exception as e:
            QMessageBox.critical(self, "错误", str(e))

    def apply_filter(self):
        filter_json = {
            "filter": {
                "logic": "and",
                "conditions": self.conditions
            }
        }
        self.on_apply(filter_json)
        self.close()
