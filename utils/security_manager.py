#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
مدیریت امنیت و رمزنگاری کدهای لایسنس
"""

import base64
import zlib
import random
import string
import re
import os


class SecurityManager:
    def __init__(self, settings):
        self.settings = settings
        self.product_slug = settings['product_slug']
        
    def obfuscate_license_files(self, plugin_dir):
        """رمزنگاری فایل‌های لایسنس"""
        if not self.settings.get('obfuscate_code', True):
            return
            
        license_dir = os.path.join(plugin_dir, 'license')
        if not os.path.exists(license_dir):
            return
            
        # فایل‌هایی که باید رمزنگاری شوند
        files_to_obfuscate = [
            'class-license-manager.php',
            'class-license-api.php'
        ]
        
        for filename in files_to_obfuscate:
            file_path = os.path.join(license_dir, filename)
            if os.path.exists(file_path):
                self._obfuscate_file(file_path)
                
    def _obfuscate_file(self, file_path):
        """رمزنگاری یک فایل"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # رمزنگاری بخش‌های حساس
            content = self._obfuscate_sensitive_parts(content)
            
            # رمزنگاری رشته‌های مهم
            content = self._obfuscate_strings(content)
            
            # اضافه کردن anti-tamper
            content = self._add_anti_tamper(content)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
                
        except Exception as e:
            print(f"خطا در رمزنگاری {file_path}: {e}")
            
    def _obfuscate_sensitive_parts(self, content):
        """رمزنگاری بخش‌های حساس کد"""
        # رمزنگاری کلید API
        api_key_pattern = r'(\$this->api_key\s*=\s*[\'"])([^\'"]+)([\'"];)'
        
        def replace_api_key(match):
            prefix = match.group(1)
            api_key = match.group(2)
            suffix = match.group(3)
            
            # رمزنگاری کلید
            encoded_key = self._encode_string(api_key)
            
            return f"{prefix}base64_decode('{encoded_key}'){suffix}"
            
        content = re.sub(api_key_pattern, replace_api_key, content)
        
        # رمزنگاری URL سرور
        server_pattern = r'(\$this->api_url\s*=\s*[\'"])([^\'"]+)([\'"];)'
        
        def replace_server_url(match):
            prefix = match.group(1)
            url = match.group(2)
            suffix = match.group(3)
            
            encoded_url = self._encode_string(url)
            
            return f"{prefix}base64_decode('{encoded_url}'){suffix}"
            
        content = re.sub(server_pattern, replace_server_url, content)
        
        return content
        
    def _obfuscate_strings(self, content):
        """رمزنگاری رشته‌های مهم"""
        # رشته‌هایی که باید رمزنگاری شوند
        sensitive_strings = [
            'license', 'api_key', 'product_slug', 'activate', 'deactivate',
            'verify', 'valid', 'invalid', 'expired', 'domain'
        ]
        
        for string in sensitive_strings:
            # پیدا کردن رشته‌ها در کوتیشن
            pattern = rf'([\'"]){string}([\'"])'
            
            def replace_string(match):
                quote = match.group(1)
                encoded = self._encode_string(string)
                return f"base64_decode('{encoded}')"
                
            content = re.sub(pattern, replace_string, content, flags=re.IGNORECASE)
            
        return content
        
    def _add_anti_tamper(self, content):
        """اضافه کردن محافظت ضد دستکاری"""
        anti_tamper_code = f'''
// Anti-tamper protection
if (!function_exists('verify_integrity_{self._generate_random_string(8)}')) {{
    function verify_integrity_{self._generate_random_string(8)}() {{
        $expected = '{self._generate_file_hash()}';
        $current = md5(__FILE__);
        if ($expected !== 'dev_mode' && $expected !== $current) {{
            exit('File integrity check failed');
        }}
    }}
    verify_integrity_{self._generate_random_string(8)}();
}}
'''
        
        # اضافه کردن در ابتدای فایل
        php_tag_pos = content.find('<?php')
        if php_tag_pos != -1:
            insert_pos = content.find('\n', php_tag_pos) + 1
            content = content[:insert_pos] + anti_tamper_code + content[insert_pos:]
            
        return content
        
    def add_domain_binding(self, plugin_dir):
        """اضافه کردن محدودیت دامنه"""
        if not self.settings.get('domain_binding', True):
            return
            
        domain_check_code = f'''
// Domain binding protection
add_action('init', function() {{
    $allowed_domain = '{self._encode_string("technolomi.com")}'; // placeholder
    $current_domain = $_SERVER['HTTP_HOST'] ?? '';
    
    // Remove www and port
    $current_domain = preg_replace('/^www\\./', '', $current_domain);
    $current_domain = explode(':', $current_domain)[0];
    
    // برای development
    $dev_domains = ['localhost', '127.0.0.1', '.local', '.test', '.dev'];
    $is_dev = false;
    foreach ($dev_domains as $dev) {{
        if (strpos($current_domain, $dev) !== false) {{
            $is_dev = true;
            break;
        }}
    }}
    
    if (!$is_dev) {{
        // در production، دامنه باید در لایسنس ثبت شده باشد
        $license_info = Shared_License_Manager::get_license_info('{self.product_slug}');
        if ($license_info['status'] === 3) {{
            // بررسی دامنه از طریق API
        }}
    }}
}}, 1);
'''
        
        # اضافه کردن به فایل اصلی
        main_files = []
        for file in os.listdir(plugin_dir):
            if file.endswith('.php'):
                file_path = os.path.join(plugin_dir, file)
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read(1000)
                    if 'Plugin Name:' in content:
                        main_files.append(file_path)
                        break
                        
        for file_path in main_files:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            content = self._inject_after_license_includes(content, domain_check_code)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
                
    def obfuscate_license_parts(self, content):
        """رمزنگاری بخش‌هایی از کد که مربوط به لایسنس است"""
        if not self.settings.get('obfuscate_code', True):
            return content
            
        # رمزنگاری نام کلاس‌های لایسنس
        license_classes = [
            'Shared_License_Manager', 'License_Manager', 'License_API'
        ]
        
        for class_name in license_classes:
            # جایگزینی با نام رمزشده + decoder
            encoded_name = self._encode_string(class_name)
            replacement = f"base64_decode('{encoded_name}')"
            
            # فقط در مواقعی که به عنوان رشته استفاده می‌شود
            pattern = rf"(['\"]){class_name}(['\"])"
            content = re.sub(pattern, f"\\1{replacement}\\2", content)
            
        return content
        
    def create_license_checksum(self, license_dir):
        """ایجاد checksum برای فایل‌های لایسنس"""
        checksums = {}
        
        for root, dirs, files in os.walk(license_dir):
            for file in files:
                if file.endswith('.php'):
                    file_path = os.path.join(root, file)
                    with open(file_path, 'rb') as f:
                        content = f.read()
                        checksums[file] = self._calculate_hash(content)
                        
        # ایجاد فایل checksum
        checksum_file = os.path.join(license_dir, '.checksums')
        checksum_content = self._encode_string(str(checksums))
        
        with open(checksum_file, 'w') as f:
            f.write(checksum_content)
            
        return checksums
        
    def add_runtime_validation(self, content):
        """اضافه کردن اعتبارسنجی runtime"""
        validation_code = f'''
// Runtime validation
register_shutdown_function(function() {{
    if (!class_exists('Shared_License_Manager')) return;
    
    $info = Shared_License_Manager::get_license_info('{self.product_slug}');
    if ($info['status'] !== 3) {{
        // غیرفعال کردن output
        ob_clean();
    }}
}});
'''
        
        return self._inject_after_opening_tag(content, validation_code)
        
    def _encode_string(self, text):
        """رمزنگاری ساده رشته"""
        # ترکیب base64 و compression
        compressed = zlib.compress(text.encode('utf-8'))
        encoded = base64.b64encode(compressed).decode('ascii')
        return encoded
        
    def _decode_string(self, encoded_text):
        """رمزگشایی رشته"""
        try:
            decoded = base64.b64decode(encoded_text.encode('ascii'))
            decompressed = zlib.decompress(decoded)
            return decompressed.decode('utf-8')
        except:
            return encoded_text
            
    def _generate_random_string(self, length=12):
        """تولید رشته تصادفی"""
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))
        
    def _generate_file_hash(self):
        """تولید hash فایل (برای development 'dev_mode' برمی‌گرداند)"""
        return 'dev_mode'  # در production باید hash واقعی محاسبه شود
        
    def _calculate_hash(self, content):
        """محاسبه hash محتوا"""
        import hashlib
        return hashlib.md5(content).hexdigest()
        
    def _inject_after_opening_tag(self, content, code_to_inject):
        """تزریق کد بعد از تگ <?php"""
        pattern = r'(<\?php.*?\n)'
        match = re.search(pattern, content, re.DOTALL)
        
        if match:
            return content[:match.end()] + code_to_inject + content[match.end():]
        else:
            return code_to_inject + content
            
    def _inject_after_license_includes(self, content, code_to_inject):
        """تزریق کد بعد از include های لایسنس"""
        # پیدا کردن آخرین require_once مربوط به لایسنس
        pattern = r'(require_once.*?license.*?;)'
        matches = list(re.finditer(pattern, content, re.IGNORECASE))
        
        if matches:
            last_match = matches[-1]
            return content[:last_match.end()] + "\n\n" + code_to_inject + content[last_match.end():]
        else:
            return self._inject_after_opening_tag(content, code_to_inject)
            
    def add_performance_monitoring(self, content):
        """اضافه کردن مانیتورینگ عملکرد"""
        monitoring_code = f'''
// Performance monitoring for license checks
if (!function_exists('monitor_license_performance_{self._generate_random_string(6)}')) {{
    function monitor_license_performance_{self._generate_random_string(6)}() {{
        static $start_time = null;
        if ($start_time === null) {{
            $start_time = microtime(true);
        }}
        
        $current_time = microtime(true);
        $elapsed = $current_time - $start_time;
        
        // اگر چک لایسنس بیش از 5 ثانیه طول کشید
        if ($elapsed > 5) {{
            error_log("License check took too long: " . $elapsed . " seconds");
        }}
    }}
    
    add_action('wp_loaded', 'monitor_license_performance_{self._generate_random_string(6)}');
}}
'''
        
        return self._inject_after_opening_tag(content, monitoring_code)
        
    def add_debug_protection(self, content):
        """محافظت در برابر debug"""
        debug_protection = f'''
// Debug protection
if (defined('WP_DEBUG') && WP_DEBUG) {{
    // در حالت debug، جلوگیری از نمایش اطلاعات حساس
    add_filter('wp_debug_backtrace_args', function($args) {{
        if (isset($args['file']) && strpos($args['file'], 'license') !== false) {{
            $args['file'] = '[PROTECTED]';
        }}
        return $args;
    }});
}}
'''
        
        return self._inject_after_opening_tag(content, debug_protection)