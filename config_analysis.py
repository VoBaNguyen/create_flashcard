#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
So sánh các config khác nhau và ảnh hưởng của chúng
"""

configs = {
    "Hiện tại (Dễ đọc)": {
        'font-size': '10',
        'line-gap': '4', 
        'margin-mm': '15',
        'max-lines': '12',
        'pros': ['Font lớn dễ đọc', 'Khoảng cách thoáng', 'An toàn in ấn'],
        'cons': ['Thẻ nhỏ', 'Có thể cắt text', 'Ít không gian']
    },
    
    "Cân bằng (Khuyến nghị)": {
        'font-size': '9',
        'line-gap': '3',
        'margin-mm': '10', 
        'max-lines': '14',
        'pros': ['Cân bằng tốt', 'Nhiều không gian hơn', 'Vẫn dễ đọc'],
        'cons': ['Font hơi nhỏ']
    },
    
    "Tối đa nội dung": {
        'font-size': '8',
        'line-gap': '2',
        'margin-mm': '8',
        'max-lines': '16', 
        'pros': ['Nhiều nội dung nhất', 'Thẻ lớn', 'Ít cắt text'],
        'cons': ['Font nhỏ', 'Khoảng cách chật', 'Khó đọc hơn']
    }
}

print("📊 SO SÁNH CÁC CONFIG KHÁC NHAU")
print("=" * 50)

for name, config in configs.items():
    print(f"\n🎯 {name}:")
    print(f"  Font: {config['font-size']}pt, Gap: {config['line-gap']}pt, Margin: {config['margin-mm']}mm")
    print(f"  Max lines: {config['max-lines']}")
    print(f"  ✅ Ưu điểm: {', '.join(config['pros'])}")
    print(f"  ⚠️  Nhược điểm: {', '.join(config['cons'])}")

print(f"\n💡 KHUYẾN NGHỊ:")
print(f"  • Dùng config 'Cân bằng' cho hầu hết trường hợp")
print(f"  • Dùng config 'Hiện tại' nếu ưu tiên dễ đọc")
print(f"  • Dùng config 'Tối đa nội dung' nếu có nhiều text dài")
