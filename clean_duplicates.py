"""
清理 result 文件夹中的重复文件
保留不带时间戳的完整数据文件，删除带时间戳的临时文件
"""

import os
import glob

def clean_duplicate_files():
    """清理重复的 JSON 文件"""
    result_dir = "result"

    if not os.path.exists(result_dir):
        print(f"❌ {result_dir} 文件夹不存在")
        return

    # 查找所有带时间戳的文件（格式：api_xxx_2年_20251225_xxxxxx.json）
    pattern = os.path.join(result_dir, "api_*_*_????????_??????.json")
    files_to_delete = glob.glob(pattern)

    if not files_to_delete:
        print("✅ 没有找到需要删除的重复文件")
        return

    print(f"找到 {len(files_to_delete)} 个重复文件：\n")

    for file in files_to_delete:
        filename = os.path.basename(file)
        file_size = os.path.getsize(file) / 1024  # KB
        print(f"  - {filename} ({file_size:.1f} KB)")

    # 确认删除
    confirm = input(f"\n是否删除这 {len(files_to_delete)} 个文件？(y/n): ")

    if confirm.lower() == 'y':
        deleted_count = 0
        for file in files_to_delete:
            try:
                os.remove(file)
                deleted_count += 1
            except Exception as e:
                print(f"❌ 删除失败: {file} - {e}")

        print(f"\n✅ 成功删除 {deleted_count} 个重复文件")
    else:
        print("\n❌ 取消删除操作")

if __name__ == "__main__":
    clean_duplicate_files()
