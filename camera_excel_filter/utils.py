# utils.py
import os
import sys
import json
import logging
import operator
import pandas as pd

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
