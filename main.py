import os
import argparse
from duplicate_cleaner import DuplicateCleaner

def main():
    parser = argparse.ArgumentParser(
        description='AI Duplicate Photo Cleaner - 使用AI技术检测并清理重复照片'
    )
    parser.add_argument('directory', help='照片目录路径')
    parser.add_argument('--threshold', '-t', type=float, default=0.9,
                        help='相似度阈值 (0-1, 默认 0.9)')
    parser.add_argument('--dry-run', action='store_true',
                        help='试运行模式，不实际删除文件')
    parser.add_argument('--output', '-o', help='输出报告文件路径')
    
    args = parser.parse_args()
    
    if not os.path.isdir(args.directory):
        print(f"错误: 目录不存在: {args.directory}")
        return
    
    print(f"🔍 扫描目录: {args.directory}")
    print(f"📊 相似度阈值: {args.threshold * 100}%")
    print(f"⚙️ 模式: {'试运行' if args.dry_run else '实际删除'}")
    print("-" * 50)
    
    # 初始化清理器
    cleaner = DuplicateCleaner(
        similarity_threshold=args.threshold,
        dry_run=args.dry_run
    )
    
    # 执行扫描
    results = cleaner.scan_directory(args.directory)
    
    # 输出结果
    print(f"\n📋 发现 {len(results)} 组重复/相似照片:\n")
    
    total_files = 0
    for i, group in enumerate(results, 1):
        print(f"组 {i}:")
        for filepath in group:
            print(f"  - {filepath}")
        print()
        total_files += len(group)
    
    print(f"总计: {total_files} 张照片")
    
    # 保存报告
    if args.output:
        cleaner.save_report(args.output)
        print(f"📄 报告已保存至: {args.output}")

if __name__ == '__main__':
    main()
