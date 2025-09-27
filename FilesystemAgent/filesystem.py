import os
from typing import List, Optional
from pathlib import Path

class FileSystem:
    """提供基本檔案系統操作功能的類別"""
    
    @staticmethod
    def read_file(file_path: str) -> Optional[str]:
        """讀取檔案內容
        
        Args:
            file_path: 檔案路徑
            
        Returns:
            檔案內容字串，若讀取失敗則返回 None
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except (IOError, OSError, UnicodeDecodeError) as e:
            print(f"讀取檔案錯誤: {e}")
            return None

    @staticmethod
    def list_files(dir_path: str, recursive: bool = False) -> Optional[List[str]]:
        """列出目錄下的檔案
        
        Args:
            dir_path: 目錄路徑
            recursive: 是否遞迴列出子目錄
            
        Returns:
            檔案路徑列表，若失敗則返回 None
        """
        try:
            path = Path(dir_path)
            if not path.exists():
                return None
                
            if recursive:
                files = [str(p) for p in path.rglob('*') if p.is_file()]
            else:
                files = [str(p) for p in path.glob('*') if p.is_file()]
                
            return files if files else None
        except (IOError, OSError) as e:
            print(f"列出檔案錯誤: {e}")
            return None

    @staticmethod
    def write_file(file_path: str, content: str) -> bool:
        """寫入內容到檔案
        
        Args:
            file_path: 檔案路徑
            content: 要寫入的內容
            
        Returns:
            是否成功寫入
        """
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        except (IOError, OSError) as e:
            print(f"寫入檔案錯誤: {e}")
            return False

    @staticmethod
    def move_file(src: str, dest: str) -> bool:
        """移動或重新命名檔案
        
        Args:
            src: 來源檔案路徑
            dest: 目標檔案路徑
            
        Returns:
            是否成功移動
        """
        try:
            Path(src).rename(dest)
            return True
        except (IOError, OSError) as e:
            print(f"移動檔案錯誤: {e}")
            return False

    @staticmethod
    def delete_file(file_path: str) -> bool:
        """刪除檔案
        
        Args:
            file_path: 檔案路徑
            
        Returns:
            是否成功刪除
        """
        try:
            Path(file_path).unlink()
            return True
        except (IOError, OSError) as e:
            print(f"刪除檔案錯誤: {e}")
            return False