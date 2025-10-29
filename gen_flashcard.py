#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import sys
import os

# Set UTF-8 encoding for stdout/stderr on Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
import math
import os
import pandas as pd
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def find_vietnamese_font():
    """Tìm font hệ thống hỗ trợ tiếng Việt tốt nhất"""
    font_candidates = [
        # (font_file, font_name_in_reportlab)
        (r"C:\Windows\Fonts\arial.ttf", "Arial-Vietnamese"),
        (r"C:\Windows\Fonts\calibri.ttf", "Calibri-Vietnamese"), 
        (r"C:\Windows\Fonts\times.ttf", "Times-Vietnamese"),
        (r"C:\Windows\Fonts\tahoma.ttf", "Tahoma-Vietnamese"),
    ]
    
    for font_path, font_name in font_candidates:
        if os.path.isfile(font_path):
            try:
                pdfmetrics.registerFont(TTFont(font_name, font_path))
                # Test với ký tự tiếng Việt
                test_text = "Công việc: àáảãạ"
                width = pdfmetrics.stringWidth(test_text, font_name, 10)
                if width > 0:  # Font hoạt động
                    print(f"✓ Đã đăng ký font tiếng Việt: {font_name} từ {font_path}")
                    return font_name
            except Exception as e:
                print(f"✗ Không thể đăng ký {font_name}: {e}")
                continue
    
    return None

def register_font(font_name: str, font_path: str | None):
    """
    Đăng ký font Unicode. Ưu tiên: font_path -> font hệ thống -> built-in fonts
    Trả về tên font đã đăng ký để dùng khi vẽ.
    """
    # 1. Font được chỉ định từ đường dẫn
    if font_path:
        if not os.path.isfile(font_path):
            raise FileNotFoundError(f"Không tìm thấy font tại: {font_path}")
        pdfmetrics.registerFont(TTFont(font_name, font_path))
        print(f"✓ Đã đăng ký font từ file: {font_path}")
        return font_name
    
    # 2. Tìm font hệ thống hỗ trợ tiếng Việt
    vietnamese_font = find_vietnamese_font()
    if vietnamese_font:
        return vietnamese_font
    
    # 3. Thử các font built-in, ưu tiên Times-Roman
    builtin_fonts = ["Times-Roman", "Times-Bold", "Helvetica"]
    
    for font in builtin_fonts:
        try:
            # Test font với ký tự tiếng Việt
            test_text = "Công việc: àáảãạ"
            width = pdfmetrics.stringWidth(test_text, font, 10)
            print(f"✓ Sử dụng font built-in: {font}")
            return font
        except Exception as e:
            print(f"✗ Font {font} có vấn đề: {e}")
            continue
    
    # 4. Fallback cuối cùng
    print("⚠️  Sử dụng Helvetica (có thể hiển thị dấu tiếng Việt không chính xác)")
    return "Helvetica"

def wrap_text(text, font_name, font_size, max_width):
    """
    Ngắt dòng theo độ rộng card (không dùng từ điển tách tiếng Việt phức tạp),
    ưu tiên tách theo khoảng trắng. Nếu không có khoảng trắng, sẽ cắt cứng.
    """
    if text is None:
        return [""]
    s = str(text).replace("\r", "").strip()
    if not s:
        return [""]

    words = s.split()
    lines = []
    current = ""

    def width(t):  # tính độ rộng chuỗi theo font
        return pdfmetrics.stringWidth(t, font_name, font_size)

    for w in words:
        if current == "":
            if width(w) <= max_width:
                current = w
            else:
                # từ dài vượt quá, cắt cứng theo từng ký tự
                tmp = ""
                for ch in w:
                    if width(tmp + ch) <= max_width:
                        tmp += ch
                    else:
                        if tmp:
                            lines.append(tmp)
                        tmp = ch
                current = tmp
        else:
            if width(current + " " + w) <= max_width:
                current += " " + w
            else:
                lines.append(current)
                # xử lý từ dài tiếp theo
                if width(w) <= max_width:
                    current = w
                else:
                    tmp = ""
                    for ch in w:
                        if width(tmp + ch) <= max_width:
                            tmp += ch
                        else:
                            if tmp:
                                lines.append(tmp)
                            tmp = ch
                    current = tmp

    if current:
        lines.append(current)
    return lines

def calculate_content_height(row_dict, columns, font_name, font_size, line_gap, max_text_width, max_lines_per_card=None):
    """Tính toán chiều cao thực tế của nội dung để căn giữa theo chiều dọc"""
    line_height = font_size + line_gap
    total_lines = 0
    
    for col in columns:
        if max_lines_per_card and total_lines >= max_lines_per_card:
            break
            
        value = row_dict.get(col, "")
        if pd.isna(value):
            value = ""
        
        label = f"{col}: "
        label_width = pdfmetrics.stringWidth(label, font_name, font_size)
        
        # Tính số dòng cho field này
        if value == "":
            field_lines = 1  # Chỉ có label
        else:
            first_line_width = max_text_width - label_width
            wrapped_lines = wrap_text(str(value), font_name, font_size, first_line_width)
            field_lines = len(wrapped_lines)
        
        # Kiểm tra giới hạn max_lines
        if max_lines_per_card:
            remaining_lines = max_lines_per_card - total_lines
            field_lines = min(field_lines, remaining_lines)
        
        total_lines += field_lines
        
        if max_lines_per_card and total_lines >= max_lines_per_card:
            break
    
    return total_lines * line_height

def draw_card(
    c, x, y, card_w, card_h, row_dict, columns, font_name, font_size,
    line_gap=2, padding=5*mm, border_color=colors.lightgrey, border=1,
    max_lines_per_card=None, vertical_align="center"
):
    """
    Vẽ 1 thẻ A8: khung + nội dung theo các cột được chọn.
    vertical_align: "top", "center", "bottom"
    """
    # Khung
    c.setStrokeColor(border_color)
    c.rect(x, y, card_w, card_h, stroke=border, fill=0)

    # Vùng text và các thông số
    text_x = x + padding
    line_height = font_size + line_gap
    max_text_width = card_w - 2 * padding
    available_height = card_h - 2 * padding
    
    # Thiết lập font
    c.setFont(font_name, font_size)
    
    # Tính toán chiều cao nội dung thực tế
    content_height = calculate_content_height(
        row_dict, columns, font_name, font_size, line_gap, 
        max_text_width, max_lines_per_card
    )
    
    # Xác định vị trí bắt đầu dựa trên vertical alignment
    if vertical_align == "center":
        # Căn giữa: đặt nội dung ở giữa thẻ
        start_y = y + (card_h + content_height) / 2 - line_height
    elif vertical_align == "bottom":
        # Căn dưới: nội dung sát đáy thẻ
        start_y = y + padding + content_height - line_height
    else:  # "top" (mặc định)
        # Căn trên: nội dung sát đầu thẻ
        start_y = y + card_h - padding
    
    text_y = start_y
    
    # Vẽ nội dung
    total_lines_written = 0
    for col in columns:
        value = row_dict.get(col, "")
        # Chuẩn hóa NaN
        if pd.isna(value):
            value = ""
        
        label = f"{col}: "
        label_width = pdfmetrics.stringWidth(label, font_name, font_size)

        # Kiểm tra không gian còn lại
        if text_y - line_height < y + padding:
            break

        # Xử lý wrapping
        wrapped_lines = []
        if value == "":
            wrapped_lines = [""]
        else:
            first_line_width = max_text_width - label_width
            first_lines = wrap_text(str(value), font_name, font_size, first_line_width)
            if first_lines:
                wrapped_lines = first_lines
            else:
                wrapped_lines = [""]

        # Render dòng đầu (label + phần đầu value)
        if text_y - line_height >= y + padding:
            c.drawString(text_x, text_y - line_height, label)
            c.drawString(text_x + label_width, text_y - line_height, wrapped_lines[0])
            text_y -= line_height
            total_lines_written += 1

        # Render các dòng tiếp theo
        for cont in wrapped_lines[1:]:
            if max_lines_per_card and total_lines_written >= max_lines_per_card:
                break
            if text_y - line_height < y + padding:
                break
            c.drawString(text_x + label_width, text_y - line_height, cont)
            text_y -= line_height
            total_lines_written += 1

        if max_lines_per_card and total_lines_written >= max_lines_per_card:
            break

def main():
    parser = argparse.ArgumentParser(
        description="Generate A8 pinboard cards (8 per A4 page) from Excel rows."
    )
    parser.add_argument("--input", "-i", required=True, help="Đường dẫn file Excel (.xlsx)")
    parser.add_argument("--sheet", "-s", default=None, help="Tên sheet (mặc định: sheet đầu tiên)")
    parser.add_argument("--output", "-o", default="cards_a8.pdf", help="Tên file PDF đầu ra")
    parser.add_argument("--columns", "-c", required=True,
                        help="Danh sách cột, phân tách bởi dấu phẩy. Ví dụ: 'Công việc,Ngày bắt đầu,Deadline,Phụ trách,Trạng thái'")
    parser.add_argument("--font-path", default=None,
                        help="Đường dẫn tới font .ttf Unicode (ví dụ: NotoSans-Regular.ttf). Nếu bỏ trống sẽ dùng Helvetica (có thể lỗi dấu).")
    parser.add_argument("--font-size", type=float, default=8.0, help="Cỡ chữ (mặc định 8)")
    parser.add_argument("--margin-mm", type=float, default=10.0, help="Lề trang (mm), mặc định 10")
    parser.add_argument("--line-gap", type=float, default=2.0, help="Khoảng cách giữa các dòng, mặc định 2pt")
    parser.add_argument("--max-lines", type=int, default=None,
                        help="Giới hạn số dòng mỗi thẻ (nếu cần). Mặc định: tự do trong khung.")
    parser.add_argument("--vertical-align", choices=["top", "center", "bottom"], default="center",
                        help="Căn chỉnh nội dung theo chiều dọc: top (trên), center (giữa), bottom (dưới). Mặc định: center")
    args = parser.parse_args()

    # Đọc Excel
    try:
        if args.sheet is None:
            # Đọc sheet đầu tiên
            df = pd.read_excel(args.input, sheet_name=0)
        else:
            df = pd.read_excel(args.input, sheet_name=args.sheet)
    except Exception as e:
        raise ValueError(f"Không thể đọc file Excel '{args.input}': {e}")
    
    # Kiểm tra DataFrame có dữ liệu không
    if df.empty:
        raise ValueError(f"File Excel '{args.input}' không có dữ liệu hoặc sheet '{args.sheet or 'mặc định'}' trống.")
    
    if len(df.columns) == 0:
        raise ValueError(f"File Excel '{args.input}' không có cột nào. Vui lòng kiểm tra lại file.")
    
    cols = [c.strip() for c in args.columns.split(",") if c.strip()]
    missing_cols = [col for col in cols if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Các cột sau không tồn tại trong file Excel: {missing_cols}. Các cột có sẵn: {list(df.columns)}")

    # Chuẩn bị PDF
    c = canvas.Canvas(args.output, pagesize=A4)
    page_w, page_h = A4

    margin = args.margin_mm * mm
    # Lưới 2 cột x 4 hàng = 8 thẻ/trang
    cols_count, rows_count = 2, 4
    card_w = (page_w - 2 * margin) / cols_count
    card_h = (page_h - 2 * margin) / rows_count

    # Font
    font_name = register_font("CustomUnicode", args.font_path)

    # Duyệt từng hàng → vẽ thẻ
    per_page = cols_count * rows_count
    total_rows = len(df)
    pages = math.ceil(total_rows / per_page)

    for p in range(pages):
        subset = df.iloc[p * per_page:(p + 1) * per_page]
        for idx, (_, row) in enumerate(subset.iterrows()):
            # Sử dụng iterrows() thay vì itertuples() để tránh vấn đề namedtuple với tên cột tiếng Việt
            rdict = row.to_dict()
            col_idx = idx % cols_count
            row_idx = idx // cols_count

            x = margin + col_idx * card_w
            # Vẽ từ trên xuống dưới
            y = page_h - margin - (row_idx + 1) * card_h

            draw_card(
                c=c,
                x=x,
                y=y,
                card_w=card_w,
                card_h=card_h,
                row_dict=rdict,
                columns=cols,
                font_name=font_name,
                font_size=args.font_size,
                line_gap=args.line_gap,
                padding=5*mm,
                border_color=colors.lightgrey,
                border=1,
                max_lines_per_card=args.max_lines,
                vertical_align=args.vertical_align
            )

        c.showPage()

    c.save()
    print(f"✅ Đã tạo PDF: {args.output}")

if __name__ == "__main__":
    main()
