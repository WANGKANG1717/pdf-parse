import fitz


def remove_watermark(pdf_path, output_path):
    doc = fitz.open(pdf_path)
    for page in doc:
        images = page.get_images()
        print(images)
        # for image in images:
        if len(images) > 0:  # 页面中有图片
            xref = images[0][0]  # 图片的xref
            page.delete_image(xref)

    doc.save(output_path)
    doc.close()


remove_watermark(r"./pdf\商飞\机翼结构通用设计要求-水印.pdf", r"./out.pdf")
