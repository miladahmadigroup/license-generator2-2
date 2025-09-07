#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
کلاس پایه برای پردازشگرها
"""

from abc import ABC, abstractmethod
import os
import hashlib
import base64


class BaseProcessor(ABC):
    def __init__(self, settings, log_callback, progress_callback):
        self.settings = settings
        self.log = log_callback
        self.update_progress = progress_callback
        
    @abstractmethod
    def process(self, input_file):
        """متد اصلی پردازش که باید در کلاس‌های فرزند پیاده‌سازی شود"""
        pass
        
    def generate_unique_id(self, base_string=""):
        """تولید شناسه منحصر به فرد"""
        data = f"{base_string}_{self.settings['product_slug']}_{self.settings['api_key'][:10]}"
        return hashlib.md5(data.encode('utf-8')).hexdigest()[:12]
        
    def encode_string(self, text):
        """رمزنگاری ساده رشته"""
        return base64.b64encode(text.encode('utf-8')).decode('ascii')
        
    def decode_string(self, encoded_text):
        """رمزگشایی رشته"""
        try:
            return base64.b64decode(encoded_text.encode('ascii')).decode('utf-8')
        except:
            return encoded_text
            
    def sanitize_filename(self, filename):
        """پاک کردن نام فایل از کاراکترهای غیرمجاز"""
        import re
        # حذف کاراکترهای غیرمجاز
        filename = re.sub(r'[<>:"/\\|?*]', '', filename)
        # جایگزینی فاصله با dash
        filename = re.sub(r'\s+', '-', filename)
        # حذف dash های متوالی
        filename = re.sub(r'-+', '-', filename)
        # حذف dash از ابتدا و انتها
        filename = filename.strip('-')
        return filename
        
    def validate_php_syntax(self, php_code):
        """بررسی صحت نحوی کد PHP"""
        # بررسی ساده برای تگ‌های باز نشده
        open_tags = php_code.count('<?php')
        close_tags = php_code.count('?>')
        
        # بررسی براکت‌ها
        open_braces = php_code.count('{')
        close_braces = php_code.count('}')
        
        if open_braces != close_braces:
            return False, "تعداد براکت‌های باز و بسته برابر نیست"
            
        # بررسی کلاس‌ها
        if 'class ' in php_code and php_code.count('class ') > php_code.count('}'):
            return False, "کلاس‌ها به درستی بسته نشده‌اند"
            
        return True, "کد معتبر است"
        
    def backup_file(self, file_path):
        """پشتیبان‌گیری از فایل"""
        backup_path = file_path + '.backup'
        
        try:
            import shutil
            shutil.copy2(file_path, backup_path)
            return backup_path
        except Exception as e:
            self.log(f"⚠️ خطا در پشتیبان‌گیری {file_path}: {e}")
            return None
            
    def restore_file(self, backup_path):
        """بازیابی فایل از پشتیبان"""
        if not os.path.exists(backup_path):
            return False
            
        original_path = backup_path.replace('.backup', '')
        
        try:
            import shutil
            shutil.copy2(backup_path, original_path)
            os.remove(backup_path)
            return True
        except Exception as e:
            self.log(f"⚠️ خطا در بازیابی {original_path}: {e}")
            return False
            
    def safe_write_file(self, file_path, content, encoding='utf-8'):
        """نوشتن امن فایل با مدیریت encoding"""
        try:
            # ابتدا تلاش با UTF-8
            with open(file_path, 'w', encoding=encoding, errors='replace') as f:
                f.write(content)
            return True
        except UnicodeEncodeError:
            try:
                # در صورت خطا، با UTF-8 + BOM
                with open(file_path, 'w', encoding='utf-8-sig', errors='replace') as f:
                    f.write(content)
                return True
            except:
                try:
                    # آخرین تلاش با latin-1
                    with open(file_path, 'w', encoding='latin-1', errors='replace') as f:
                        f.write(content)
                    return True
                except Exception as e:
                    self.log(f"❌ خطا در نوشتن فایل {file_path}: {e}")
                    return False
        except Exception as e:
            self.log(f"❌ خطا در نوشتن فایل {file_path}: {e}")
            return False
            
    def safe_read_file(self, file_path):
        """خواندن امن فایل با مدیریت encoding"""
        try:
            # ابتدا تلاش با UTF-8
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            try:
                # تلاش با UTF-8 + BOM
                with open(file_path, 'r', encoding='utf-8-sig') as f:
                    return f.read()
            except UnicodeDecodeError:
                try:
                    # تلاش با cp1252 (Windows)
                    with open(file_path, 'r', encoding='cp1252') as f:
                        return f.read()
                except UnicodeDecodeError:
                    try:
                        # آخرین تلاش با latin-1
                        with open(file_path, 'r', encoding='latin-1') as f:
                            return f.read()
                    except Exception as e:
                        self.log(f"❌ خطا در خواندن فایل {file_path}: {e}")
                        return None
        except Exception as e:
            self.log(f"❌ خطا در خواندن فایل {file_path}: {e}")
            return None
            
    def normalize_line_endings(self, content):
        """یکسان کردن پایان خطوط"""
        # تبدیل CRLF و CR به LF
        content = content.replace('\r\n', '\n')
        content = content.replace('\r', '\n')
        return content
        
    def clean_php_content(self, content):
        """تمیز کردن محتوای PHP"""
        # حذف فاصله‌های اضافی
        content = content.strip()
        
        # اطمینان از وجود تگ باز PHP
        if not content.startswith('<?php'):
            content = '<?php\n' + content
            
        # یکسان کردن پایان خطوط
        content = self.normalize_line_endings(content)
        
        return content
        
    def generate_secure_token(self, length=16):
        """تولید توکن امنیتی"""
        import secrets
        import string
        
        alphabet = string.ascii_letters + string.digits
        return ''.join(secrets.choice(alphabet) for _ in range(length))
        
    def calculate_file_hash(self, file_path):
        """محاسبه hash فایل"""
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
                return hashlib.sha256(content).hexdigest()
        except Exception as e:
            self.log(f"⚠️ خطا در محاسبه hash فایل {file_path}: {e}")
            return None
            
    def create_directory_safely(self, directory_path):
        """ایجاد امن دایرکتوری"""
        try:
            os.makedirs(directory_path, exist_ok=True)
            return True
        except Exception as e:
            self.log(f"❌ خطا در ایجاد دایرکتوری {directory_path}: {e}")
            return False
            
    def is_text_file(self, file_path):
        """بررسی اینکه آیا فایل متنی است"""
        try:
            with open(file_path, 'rb') as f:
                chunk = f.read(1024)
                
            # بررسی وجود کاراکترهای null
            if b'\x00' in chunk:
                return False
                
            # تلاش برای decode کردن
            try:
                chunk.decode('utf-8')
                return True
            except UnicodeDecodeError:
                try:
                    chunk.decode('latin-1')
                    return True
                except:
                    return False
                    
        except Exception:
            return False
            
    def get_file_extension(self, file_path):
        """دریافت پسوند فایل"""
        return os.path.splitext(file_path)[1].lower()
        
    def format_bytes(self, bytes_size):
        """فرمت کردن اندازه فایل"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.1f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.1f} TB"
        
    def log_file_info(self, file_path, action="Processing"):
        """لاگ اطلاعات فایل"""
        try:
            stat = os.stat(file_path)
            size = self.format_bytes(stat.st_size)
            filename = os.path.basename(file_path)
            
            self.log(f"📄 {action} {filename} ({size})")
            
        except Exception as e:
            self.log(f"⚠️ خطا در دریافت اطلاعات فایل {file_path}: {e}")
            
    def validate_settings(self):
        """اعتبارسنجی تنظیمات"""
        required_keys = ['product_name', 'product_slug', 'license_server', 'api_key']
        
        for key in required_keys:
            if not self.settings.get(key):
                raise ValueError(f"تنظیم {key} الزامی است")
                
        # بررسی فرمت URL
        license_server = self.settings.get('license_server', '')
        if not (license_server.startswith('http://') or license_server.startswith('https://')):
            raise ValueError("آدرس سرور لایسنس باید با http:// یا https:// شروع شود")
            
        return True