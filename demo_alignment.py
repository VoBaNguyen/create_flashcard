#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo script so sánh các kiểu căn chỉnh theo chiều dọc
"""

import sys
import subprocess
import os

def create_alignment_demo():
    """Tạo 3 file PDF với các kiểu căn chỉnh khác nhau"""
    
    alignments = [
        ("top", "Căn trên"),
        ("center", "Căn giữa"), 
        ("bottom", "Căn dưới")
    ]
    
    print("🎯 DEMO VERTICAL ALIGNMENT")
    print("=" * 50)
    
    for align, desc in alignments:
        print(f"📄 Tạo PDF với căn chỉnh: {desc} ({align})")
        
        config = {
            'input': 'input/plan.xlsx',
            'columns': 'Công việc,Ngày bắt đầu,Deadline,Phụ trách,Trạng thái',
            'output': f'output/Wedding_Cards_Align_{align.title()}.pdf',
            'font-size': '10',
            'line-gap': '4',
            'margin-mm': '8',
            'max-lines': '8',  # Giảm xuống để thấy rõ sự khác biệt
            'vertical-align': align
        }
        
        # Tạo command
        cmd = [sys.executable, 'gen_flashcard.py']
        for key, value in config.items():
            cmd.extend([f'--{key}', value])
        
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
            
            if result.returncode == 0:
                print(f"  ✅ Thành công: {config['output']}")
            else:
                print(f"  ❌ Lỗi: {result.stderr}")
                
        except Exception as e:
            print(f"  ❌ Exception: {e}")
    
    print()
    print("📁 Files được tạo:")
    print("  - Wedding_Cards_Align_Top.pdf (nội dung sát đầu thẻ)")
    print("  - Wedding_Cards_Align_Center.pdf (nội dung ở giữa thẻ)")
    print("  - Wedding_Cards_Align_Bottom.pdf (nội dung sát đáy thẻ)")
    print()
    print("🔍 So sánh các file để thấy sự khác biệt!")

def main():
    create_alignment_demo()

if __name__ == "__main__":
    main()
