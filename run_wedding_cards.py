#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Wrapper script để chạy gen_flashcard.py một cách tiện lợi
"""

import sys
import subprocess

def main():
    print("🎯 Tạo Wedding Task Cards từ file Excel")
    print("=" * 50)
    
    # Cấu hình mặc định
    config = {
        'input': 'input/plan.xlsx',
        'columns': 'Công việc,Ngày bắt đầu,Deadline,Phụ trách,Trạng thái',
        'output': 'output/Wedding_Task_Cards_Vietnamese_Font.pdf',
        'font-size': '9',
        'line-gap': '3',
        'margin-mm': '8',
        'max-lines': '12'
    }
    
    # Tạo command
    cmd = [sys.executable, 'gen_flashcard.py']
    for key, value in config.items():
        cmd.extend([f'--{key}', value])
    
    print(f"📋 Đang tạo PDF từ: {config['input']}")
    print(f"📄 Kết quả sẽ lưu tại: {config['output']}")
    print(f"🔤 Font size: {config['font-size']}pt")
    print()
    
    try:
        # Chạy script chính
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
        
        if result.returncode == 0:
            print("✅ Thành công!")
            if result.stdout:
                print(result.stdout)
        else:
            print("❌ Có lỗi xảy ra:")
            if result.stderr:
                print(result.stderr)
                
    except Exception as e:
        print(f"❌ Lỗi khi chạy script: {e}")

if __name__ == "__main__":
    main()
