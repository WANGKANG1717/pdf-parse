import argparse
import os
import sys
print(sys.path)
sys.path.append('/data/zys/KFSBackEnd')
import json
from pdfutils.WkPdfToContentTree2 import PdfToContentTree
from pdfutils.WkConfig import *
from pdfutils.WkLog_new import log, INFO, ERROR, DEBUG

log.config.level = DEBUG

def run_in_one_file(file_path, file_name, out_path, debug=False):
    # out_path = os.path.dirname(file_path)
    # if not os.path.exists(out_path):
    #     os.makedirs(out_path)
    file_name = os.path.basename(file_path)
    file_name_without_ext = os.path.splitext(file_name)[0]
    app = PdfToContentTree(
        file_path=file_path,
        rule=regular_rules_for_商飞,
        out_path=out_path,
        debug=debug,
    )
    content_tree, pdf_valid = app.run()
    print(pdf_valid)
    with open(f"{out_path}/{file_name_without_ext}.json", "w", encoding="utf-8") as f:
        json.dump(content_tree, f, ensure_ascii=False)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument("--file_path")
    parser.add_argument("--file_name")
    parser.add_argument("--out_path")
    args = parser.parse_args()

    run_in_one_file(args.file_path, args.file_name, args.out_path, debug=True)