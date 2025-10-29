#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script tổng hợp tạo Wedding Cards với font tiếng Việt hoàn hảo
"""

import sys
import subprocess
import os
from datetime import datetime

def main():
    print("🎯 WEDDING TASK CARDS - PHIÊN BẢN HOÀN THIỆN")
    print("=" * 60)
    print(f"📅 Thời gian: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Cấu hình tối ưu
    config = {
        'input': 'input/plan.xlsx',
        'columns': 'Công việc,Ngày bắt đầu,Deadline,Phụ trách,Trạng thái',
        'output': 'output/Wedding_Task_Cards_FINAL.pdf',
        'font-size': '10',
        'line-gap': '4',
        'margin-mm': '8',
        'max-lines': '12',
        'vertical-align': 'center'
    }
    
    print("⚙️  CẤU HÌNH:")
    print(f"  📄 Input: {config['input']}")
    print(f"  📋 Columns: {config['columns']}")
    print(f"  💾 Output: {config['output']}")
    print(f"  🔤 Font size: {config['font-size']}pt")
    print(f"  📏 Line gap: {config['line-gap']}pt")
    print(f"  📐 Margin: {config['margin-mm']}mm")
    print(f"  📝 Max lines per card: {config['max-lines']}")
    print(f"  ⬍ Vertical align: {config['vertical-align']}")
    print()
    
    # Tạo command
    cmd = [sys.executable, 'gen_flashcard.py']
    for key, value in config.items():
        cmd.extend([f'--{key}', value])
    
    print("🚀 Đang tạo PDF...")
    
    try:
        # Chạy script chính
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
        
        if result.returncode == 0:
            print("✅ THÀNH CÔNG!")
            print()
            if result.stdout:
                print("📋 Chi tiết:")
                print(result.stdout)
            
            # Kiểm tra file size
            if os.path.exists(config['output']):
                file_size = os.path.getsize(config['output'])
                print(f"📊 Kích thước file: {file_size:,} bytes ({file_size/1024:.1f} KB)")
            
            print()
            print("🎉 HOÀN THÀNH!")
            print(f"📁 File PDF: {config['output']}")
            print()
            print("💡 THÔNG TIN:")
            print("  ✓ Sử dụng font Arial hỗ trợ đầy đủ tiếng Việt")
            print("  ✓ Layout A8 cards (8 thẻ/trang A4)")
            print("  ✓ Tự động ngắt dòng cho text dài") 
            print("  ✓ Hiển thị đầy đủ nội dung từ Excel")
            print()
            print("🖨️  Có thể in trực tiếp hoặc cắt thành các thẻ riêng biệt")
            
        else:
            print("❌ CÓ LỖI XẢY RA:")
            if result.stderr:
                print(result.stderr)
                
    except Exception as e:
        print(f"❌ LỖI KHI CHẠY SCRIPT: {e}")

if __name__ == "__main__":
    main()
