# main.py
import os
import shutil
import logging
import xlwings as xw
import pandas as pd

from utils import setup_logging, resource_path, load_config, apply_filter
from data_display import run_qt_display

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
        df = pd.read_excel(excel_path)
        config = load_config(config_path)
        filter_mask = apply_filter(df, config)
        kept_indices = df.index[filter_mask].tolist()
        logging.info(f"筛选完成，保留 {len(kept_indices)} 条记录")

        shutil.copyfile(excel_path, output_path)

        app_xw = xw.App(visible=False)
        wb = app_xw.books.open(output_path)
        sht = wb.sheets[0]

        all_indices = df.index.tolist()
        delete_indices = [i for i in all_indices if i not in kept_indices]
        print(f"删除行索引: {delete_indices}")

        for i in sorted(delete_indices, reverse=True):
            sht.api.Rows(i + 2).Delete()

        wb.save()
        wb.close()
        app_xw.quit()

        logging.info(f"已保存至 {output_path}")

        df_kept = df.loc[kept_indices].reset_index(drop=True)

        run_qt_display(df_kept)

    except Exception as e:
        logging.exception("处理过程中发生错误")
    finally:
        input("按回车退出...")

if __name__ == "__main__":
    print("程序开始执行")
    logging.info("程序开始执行")
    main()
