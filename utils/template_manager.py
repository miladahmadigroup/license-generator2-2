def _get_admin_js_template(self):
        """قالب JavaScript اصلی"""
        return '''/**
 * جاوااسکریپت مدیریت لایسنس تکنولومی - بخش اصلی
 */

jQuery(document).ready(function($) {
    'use strict';
    
    // متغیرها
    var ajaxInProgress = false;
    var strings = {{PLUGIN_SLUG}}_ajax.strings || {};
    
    /**
     * فعالسازی لایسنس
     */
    $('#activate-license-form').on('submit', function(e) {
        e.preventDefault();
        
        if (ajaxInProgress) {
            return false;
        }
        
        var $form = $(this);
        var $button = $form.find('button[type="submit"]');
        var $input = $('#license-key');
        var licenseKey = $input.val().trim();
        
        // اعتبارسنجی
        if (!licenseKey) {
            TechnolomiLicense.showNotification(strings.enter_license_key || 'لطفاً کلید لایسنس را وارد کنید', 'error');
            $input.focus();
            return false;
        }
        
        if (!TechnolomiLicense.isValidKey(licenseKey)) {
            TechnolomiLicense.showNotification('فرمت کلید لایسنس صحیح نیست', 'error');
            $input.focus();
            return false;
        }
        
        // شروع درخواست
        ajaxInProgress = true;
        TechnolomiLicense.setButtonLoading($button, strings.activating || 'در حال فعالسازی...');
        
        $.ajax({
            url: {{PLUGIN_SLUG}}_ajax.ajax_url,
            type: 'POST',
            data: {
                action: '{{PLUGIN_SLUG}}_activate_license',
                license_key: licenseKey,
                nonce: {{PLUGIN_SLUG}}_ajax.nonce
            },
            timeout: 30000,
            success: function(response) {
                if (response.success) {
                    TechnolomiLicense.showNotification('لایسنس با موفقیت فعال شد!', 'success');
                    setTimeout(function() {
                        location.reload();
                    }, 1500);
                } else {
                    var errorMessage = response.data || 'خطای نامشخص';
                    TechnolomiLicense.showNotification('خطا: ' + errorMessage, 'error');
                }
            },
            error: function(xhr, status, error) {
                var errorMessage = TechnolomiLicense.getErrorMessage(xhr, status);
                TechnolomiLicense.showNotification(errorMessage, 'error');
            },
            complete: function() {
                ajaxInProgress = false;
                TechnolomiLicense.resetButton($button, '<span class="dashicons dashicons-admin-network"></span> فعالسازی لایسنس');
            }
        });
    });
    
    /**
     * غیرفعالسازی لایسنس
     */
    $('#deactivate-license').on('click', function(e) {
        e.preventDefault();
        
        if (ajaxInProgress) {
            return false;
        }
        
        var confirmMessage = strings.confirm_deactivate || 'آیا مطمئن هستید که می‌خواهید لایسنس را غیرفعال کنید؟';
        
        if (!confirm(confirmMessage)) {
            return false;
        }
        
        var $button = $(this);
        
        ajaxInProgress = true;
        TechnolomiLicense.setButtonLoading($button, strings.deactivating || 'در حال غیرفعالسازی...');
        
        $.ajax({
            url: {{PLUGIN_SLUG}}_ajax.ajax_url,
            type: 'POST',
            data: {
                action: '{{PLUGIN_SLUG}}_deactivate_license',
                nonce: {{PLUGIN_SLUG}}_ajax.nonce
            },
            timeout: 30000,
            success: function(response) {
                if (response.success) {
                    TechnolomiLicense.showNotification('لایسنس غیرفعال شد', 'success');
                    setTimeout(function() {
                        location.reload();
                    }, 1500);
                } else {
                    var errorMessage = response.data || 'خطا در غیرفعالسازی';
                    TechnolomiLicense.showNotification('خطا: ' + errorMessage, 'error');
                }
            },
            error: function(xhr, status, error) {
                var errorMessage = TechnolomiLicense.getErrorMessage(xhr, status);
                TechnolomiLicense.showNotification(errorMessage, 'error');
            },
            complete: function() {
                ajaxInProgress = false;
                TechnolomiLicense.resetButton($button, '<span class="dashicons dashicons-dismiss"></span> غیرفعال کردن لایسنس');
            }
        });
    });
    
    /**
     * بررسی لایسنس
     */
    $('#check-license').on('click', function(e) {
        e.preventDefault();
        
        if (ajaxInProgress) {
            return false;
        }
        
        var $button = $(this);
        var isUpdate = $button.text().indexOf('مجدد') !== -1;
        
        ajaxInProgress = true;
        TechnolomiLicense.setButtonLoading($button, strings.checking || 'در حال بررسی...');
        
        $.ajax({
            url: {{PLUGIN_SLUG}}_ajax.ajax_url,
            type: 'POST',
            data: {
                action: '{{PLUGIN_SLUG}}_check_license',
                nonce: {{PLUGIN_SLUG}}_ajax.nonce
            },
            timeout: 30000,
            success: function(response) {
                if (response.success) {
                    TechnolomiLicense.showNotification('لایسنس معتبر است', 'success');
                    if (isUpdate) {
                        setTimeout(function() {
                            location.reload();
                        }, 1500);
                    }
                } else {
                    var errorMessage = response.data || 'لایسنس نامعتبر است';
                    TechnolomiLicense.showNotification(errorMessage, 'error');
                }
            },
            error: function(xhr, status, error) {
                var errorMessage = TechnolomiLicense.getErrorMessage(xhr, status);
                TechnolomiLicense.showNotification(errorMessage, 'error');
            },
            complete: function() {
                ajaxInProgress = false;
                
                if (isUpdate) {
                    TechnolomiLicense.resetButton($button, '<span class="dashicons dashicons-update"></span> بررسی مجدد');
                } else {
                    TechnolomiLicense.resetButton($button, '<span class="dashicons dashicons-search"></span> بررسی لایسنس');
                }
            }
        });
    });
    
    /**
     * فرمت کردن کلید لایسنس
     */
    $('#license-key').on('input', function() {
        var $input = $(this);
        var value = $input.val().toUpperCase().replace(/[^A-Z0-9]/g, '');
        
        // فرمت XXXX-XXXX-XXXX-XXXX
        if (value.length > 0) {
            value = value.match(/.{1,4}/g).join('-');
            if (value.length > 19) {
                value = value.substring(0, 19);
            }
        }
        
        $input.val(value);
        
        // تغییر رنگ border
        if (TechnolomiLicense.isValidKey(value)) {
            $input.removeClass('invalid').addClass('valid');
        } else {
            $input.removeClass('valid').addClass('invalid');
        }
    });
    
    /**
     * مدیریت کلید Enter
     */
    $(document).on('keypress', '#license-key', function(e) {
        if (e.which === 13) {
            e.preventDefault();
            $('#activate-license-form').submit();
        }
    });
    
    /**
     * کپی کلید لایسنس
     */
    $('.copy-license-key').on('click', function(e) {
        e.preventDefault();
        
        var $button = $(this);
        var licenseKey = $button.data('key') || $('#license-key').val();
        
        if (!licenseKey) {
            TechnolomiLicense.showNotification('هیچ کلید لایسنسی برای کپی وجود ندارد', 'error');
            return;
        }
        
        if (TechnolomiLicense.copyToClipboard(licenseKey)) {
            TechnolomiLicense.showNotification('کلید لایسنس کپی شد', 'success');
            
            var originalText = $button.html();
            $button.html('<span class="dashicons dashicons-yes"></span> کپی شد');
            
            setTimeout(function() {
                $button.html(originalText);
            }, 2000);
        } else {
            TechnolomiLicense.showNotification('خطا در کپی کردن', 'error');
        }
    });
    
    // راه‌اندازی اولیه
    TechnolomiLicense.init();
    
    // Debug mode
    if (typeof console !== 'undefined' && {{PLUGIN_SLUG}}_ajax.debug) {
        console.log('Technolomi License Manager loaded for: {{PRODUCT_NAME}}');
    }
});'''

    def _get_admin_functions_js_template(self):
        """قالب JavaScript توابع کمکی"""
        return '''/**
 * توابع کمکی مدیریت لایسنس تکنولومی
 */

(function() {
    'use strict';
    
    // ایجاد namespace
    window.TechnolomiLicense = window.TechnolomiLicense || {};
    
    var $ = jQuery;
    
    /**
     * نمایش اعلان
     */
    TechnolomiLicense.showNotification = function(message, type) {
        type = type || 'info';
        
        // حذف اعلان‌های قبلی
        $('.technolomi-notification').remove();
        
        var $notification = $('<div class="notice notice-' + type + ' technolomi-notification is-dismissible">')
            .html('<p>' + TechnolomiLicense.escapeHtml(message) + '</p>')
            .hide();
        
        // دکمه بستن
        $notification.append('<button type="button" class="notice-dismiss"><span class="screen-reader-text">بستن اعلان</span></button>');
        
        // نمایش
        $('.technolomi-license-wrap').prepend($notification);
        $notification.slideDown();
        
        // بستن خودکار
        setTimeout(function() {
            $notification.fadeOut(function() {
                $(this).remove();
            });
        }, 5000);
        
        // بستن دستی
        $notification.on('click', '.notice-dismiss', function() {
            $notification.fadeOut(function() {
                $(this).remove();
            });
        });
    };
    
    /**
     * تنظیم حالت loading برای دکمه
     */
    TechnolomiLicense.setButtonLoading = function($button, text) {
        $button.data('original-html', $button.html());
        $button.html(text)
            .addClass('loading')
            .prop('disabled', true);
    };
    
    /**
     * بازگردانی حالت عادی دکمه
     */
    TechnolomiLicense.resetButton = function($button, originalText) {
        var text = originalText || $button.data('original-html');
        $button.html(text)
            .removeClass('loading')
            .prop('disabled', false)
            .removeData('original-html');
    };
    
    /**
     * اعتبارسنجی فرمت کلید لایسنس
     */
    TechnolomiLicense.isValidKey = function(key) {
        var pattern = /^[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}-[A-Z0-9]{4}$/;
        return pattern.test(key);
    };
    
    /**
     * کپی به clipboard
     */
    TechnolomiLicense.copyToClipboard = function(text) {
        try {
            // روش جدید
            if (navigator.clipboard && window.isSecureContext) {
                navigator.clipboard.writeText(text);
                return true;
            }
            
            // روش قدیمی
            var textArea = document.createElement('textarea');
            textArea.value = text;
            textArea.style.position = 'absolute';
            textArea.style.left = '-999999px';
            
            document.body.appendChild(textArea);
            textArea.focus();
            textArea.select();
            
            var successful = document.execCommand('copy');
            document.body.removeChild(textArea);
            
            return successful;
        } catch (err) {
            console.error('خطا در کپی کردن:', err);
            return false;
        }
    };
    
    /**
     * escape HTML
     */
    TechnolomiLicense.escapeHtml = function(text) {
        var map = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#039;'
        };
        
        return text.replace(/[&<>"']/g, function(m) {
            return map[m];
        });
    };
    
    /**
     * دریافت پیام خطا
     */
    TechnolomiLicense.getErrorMessage = function(xhr, status) {
        if (status === 'timeout') {
            return 'زمان درخواست تمام شد. لطفاً مجدداً تلاش کنید.';
        } else if (xhr.status === 0) {
            return 'عدم دسترسی به اینترنت یا سرور';
        } else if (xhr.status >= 500) {
            return 'خطای داخلی سرور';
        } else {
            return 'خطا در ارتباط با سرور';
        }
    };
    
    /**
     * راه‌اندازی اولیه
     */
    TechnolomiLicense.init = function() {
        // اضافه کردن CSS
        TechnolomiLicense.addInlineCSS();
        
        // فوکوس روی input در صورت خطا
        if ($('.notice-error').length && $('#license-key').length) {
            setTimeout(function() {
                $('#license-key').focus();
            }, 500);
        }
    };
    
    /**
     * اضافه کردن CSS inline
     */
    TechnolomiLicense.addInlineCSS = function() {
        if ($('#technolomi-inline-css').length) {
            return;
        }
        
        var css = 
            '.technolomi-license-wrap input.error {' +
                'border-color: #d63638 !important;' +
                'box-shadow: 0 0 0 1px #d63638 !important;' +
            '}' +
            '.input-error {' +
                'color: #d63638;' +
                'font-size: 12px;' +
                'margin-top: 5px;' +
                'display: block;' +
            '}' +
            '.technolomi-license-wrap input.valid {' +
                'border-color: #00a32a !important;' +
                'box-shadow: 0 0 0 1px #00a32a !important;' +
            '}' +
            '.button.loading {' +
                'position: relative;' +
                'color: transparent !important;' +
                'pointer-events: none;' +
            '}' +
            '.button.loading::after {' +
                'content: "";' +
                'position: absolute;' +
                'top: 50%;' +
                'left: 50%;' +
                'width: 16px;' +
                'height: 16px;' +
                'margin: -8px 0 0 -8px;' +
                'border: 2px solid #fff;' +
                'border-radius: 50%;' +
                'border-top-color: transparent;' +
                'animation: spin 1s linear infinite;' +
            '}' +
            '@keyframes spin {' +
                'to { transform: rotate(360deg); }' +
            '}';
            
        $('<style id="technolomi-inline-css">')
            .text(css)
            .appendTo('head');
    };
    
})();'''

    def _get_admin_ui_js_template(self):
        """قالب JavaScript رابط کاربری"""
        return '''/**
 * مدیریت رابط کاربری لایسنس تکنولومی
 */

jQuery(document).ready(function($) {
    'use strict';
    
    /**
     * انیمیشن کارت‌ها
     */
    $('.license-card').hover(function() {
        $(this).addClass('hovered');
    }, function() {
        $(this).removeClass('hovered');
    });
    
    /**
     * اسکرول هموار
     */
    $('a[href^="#"]').on('click', function(e) {
        var target = $(this.getAttribute('href'));
        if (target.length) {
            e.preventDefault();
            $('html, body').animate({
                scrollTop: target.offset().top - 50
            }, 500);
        }
    });
    
    /**
     * مدیریت کلیدهای میانبر
     */
    $(document).on('keydown', function(e) {
        // Escape برای بستن اعلان‌ها
        if (e.keyCode === 27) {
            $('.technolomi-notification .notice-dismiss').click();
        }
        
        // Ctrl/Cmd + S برای ذخیره
        if ((e.ctrlKey || e.metaKey) && e.keyCode === 83) {
            if ($('#activate-license-form').length) {
                e.preventDefault();
                $('#activate-license-form').submit();
            }
        }
    });
    
    /**
     * نمایش/مخفی کردن کلید کامل
     */
    $('.show-full-key').on('click', function(e) {
        e.preventDefault();
        
        var $button = $(this);
        var $maskedKey = $button.siblings('.license-key');
        var $fullKey = $button.siblings('.full-key');
        
        if ($fullKey.is(':visible')) {
            $fullKey.hide();
            $maskedKey.show();
            $button.text('نمایش کامل');
        } else {
            $maskedKey.hide();
            $fullKey.show();
            $button.text('مخفی کردن');
        }
    });
    
    /**
     * تست اتصال
     */
    $('.test-connection').on('click', function(e) {
        e.preventDefault();
        
        var $button = $(this);
        var originalText = $button.html();
        
        $button.html('<span class="dashicons dashicons-admin-site"></span> در حال تست...')
               .prop('disabled', true);
        
        $.ajax({
            url: {{PLUGIN_SLUG}}_ajax.ajax_url,
            type: 'POST',
            data: {
                action: '{{PLUGIN_SLUG}}_test_connection',
                nonce: {{PLUGIN_SLUG}}_ajax.nonce
            },    def add_license_system(self, plugin_dir, plugin_info):
        """اضافه کردن سیستم لایسنس"""
        self.log("🔐 اضافه کردن سیستم لایسنس...", "info")
        
        # ایجاد پوشه license
        license_dir = os.path.join(plugin_dir, 'license')
        if not self.create_directory_safely(license_dir):
            raise Exception("نتوانست پوشه license را ایجاد کند")
        
        # ایجاد فایل‌های لایسنس
        license_files = [
            'class-shared-license-manager.php',
            'class-license-manager.php',
            'class-license-api.php',
            'class-license-admin.php'
        ]
        
        for file_name in license_files:
            try:
                template_content = self.template_manager.get_template(file_name)
                file_content = self.template_manager.process_template(
                    template_content, 
                    plugin_info, 
                    self.settings
                )
                
                file_path = os.path.join(license_dir, file_name)
                if not self.safe_write_file(file_path, file_content):
                    raise Exception(f"نتوانست فایل {file_name} را ایجاد کند")
                    
                self.log(f"✅ فایل {file_name} ایجاد شد", "success")#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
مدیریت قالب‌های کد لایسنس
"""

import os
import re
from pathlib import Path


class TemplateManager:
    def __init__(self, product_type='plugin'):
        self.product_type = product_type  # 'plugin' or 'theme'
        self.templates_dir = Path(__file__).parent.parent / 'templates'
        
    def get_template(self, template_name):
        """دریافت محتوای قالب"""
        template_path = self.templates_dir / template_name
        
        # اگر فایل وجود ندارد، از template های داخلی استفاده کن
        if not template_path.exists() or os.path.getsize(template_path) == 0:
            return self._get_builtin_template(template_name)
            
        try:
            # تلاش برای خواندن با UTF-8
            with open(template_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content
        except UnicodeDecodeError:
            try:
                # تلاش با latin-1 در صورت خطا
                with open(template_path, 'r', encoding='latin-1') as f:
                    content = f.read()
                return content
            except:
                # در صورت خطا، از template داخلی استفاده کن
                return self._get_builtin_template(template_name)
        except Exception:
            return self._get_builtin_template(template_name)
            
    def _get_builtin_template(self, template_name):
        """دریافت template های داخلی"""
        templates = {
            'class-shared-license-manager.php': self._get_shared_license_manager_template(),
            'class-license-manager.php': self._get_license_manager_template(),
            'class-license-api.php': self._get_license_api_template(),
            'class-license-admin.php': self._get_license_admin_template(),
            'admin.css': self._get_admin_css_template(),
            'admin.js': self._get_admin_js_template()
        }
        
        return templates.get(template_name, f'// Template {template_name} not found')
        
    def process_template(self, template_content, plugin_info, settings):
        """پردازش قالب و جایگزینی متغیرها"""
        # متغیرهای قابل جایگزینی
        variables = {
            '{{PLUGIN_NAME}}': plugin_info.get('name', settings['product_name']),
            '{{PLUGIN_SLUG}}': plugin_info.get('slug', settings['product_slug']),
            '{{PLUGIN_VERSION}}': plugin_info.get('version', '1.0.0'),
            '{{PLUGIN_DESCRIPTION}}': plugin_info.get('description', ''),
            '{{PLUGIN_AUTHOR}}': plugin_info.get('author', ''),
            '{{TEXT_DOMAIN}}': plugin_info.get('text_domain', settings['product_slug']),
            '{{NAMESPACE}}': plugin_info.get('namespace', self._generate_namespace(settings['product_slug'])),
            '{{PRODUCT_NAME}}': settings['product_name'],
            '{{PRODUCT_SLUG}}': settings['product_slug'],
            '{{LICENSE_SERVER}}': settings['license_server'],
            '{{API_KEY}}': settings['api_key'],
            '{{CONSTANT_PREFIX}}': settings['product_slug'].upper().replace('-', '_'),
            '{{CLASS_PREFIX}}': self._generate_class_prefix(settings['product_slug']),
            '{{MENU_TITLE}}': 'لایسنس تکنولومی',
            '{{MENU_SLUG}}': 'technolomi-licenses',
            '{{MENU_ICON}}': 'dashicons-admin-network',
            '{{COMPANY_NAME}}': 'تکنولومی',
            '{{SUPPORT_URL}}': 'https://technolomi.com/support',
            '{{CHECK_INTERVAL}}': str(settings.get('check_interval', 12)),
            '{{CONNECTION_FAIL_ACTION}}': settings.get('connection_fail_action', 'continue'),
            '{{TIMEOUT}}': str(settings.get('timeout', 30)),
            '{{CURRENT_YEAR}}': str(2024),
            '{{CURRENT_DATE}}': self._get_current_date(),
        }
        
        # اضافه کردن تنظیمات امنیتی
        if settings.get('periodic_check', True):
            variables['{{PERIODIC_CHECK_ENABLED}}'] = 'true'
        else:
            variables['{{PERIODIC_CHECK_ENABLED}}'] = 'false'
            
        # جایگزینی متغیرها
        processed_content = template_content
        for placeholder, value in variables.items():
            processed_content = processed_content.replace(placeholder, str(value))
            
        # پردازش بلوک‌های شرطی
        processed_content = self._process_conditional_blocks(processed_content, settings)
        
        return processed_content
        
    def _generate_namespace(self, slug):
        """تولید namespace از slug"""
        parts = slug.split('-')
        return ''.join(word.capitalize() for word in parts)
        
    def _generate_class_prefix(self, slug):
        """تولید پیشوند کلاس"""
        return slug.upper().replace('-', '_')
        
    def _get_current_date(self):
        """دریافت تاریخ فعلی"""
        from datetime import datetime
        return datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
    def _process_conditional_blocks(self, content, settings):
        """پردازش بلوک‌های شرطی در قالب"""
        # بلوک برای چک دوره‌ای
        if settings.get('periodic_check', True):
            content = re.sub(r'{{#IF_PERIODIC_CHECK}}(.*?){{/IF_PERIODIC_CHECK}}', r'\1', content, flags=re.DOTALL)
        else:
            content = re.sub(r'{{#IF_PERIODIC_CHECK}}(.*?){{/IF_PERIODIC_CHECK}}', '', content, flags=re.DOTALL)
            
        # بلوک برای رمزنگاری
        if settings.get('obfuscate_code', True):
            content = re.sub(r'{{#IF_OBFUSCATE}}(.*?){{/IF_OBFUSCATE}}', r'\1', content, flags=re.DOTALL)
        else:
            content = re.sub(r'{{#IF_OBFUSCATE}}(.*?){{/IF_OBFUSCATE}}', '', content, flags=re.DOTALL)
            
        # بلوک برای چک‌های متعدد
        if settings.get('multiple_checks', True):
            content = re.sub(r'{{#IF_MULTIPLE_CHECKS}}(.*?){{/IF_MULTIPLE_CHECKS}}', r'\1', content, flags=re.DOTALL)
        else:
            content = re.sub(r'{{#IF_MULTIPLE_CHECKS}}(.*?){{/IF_MULTIPLE_CHECKS}}', '', content, flags=re.DOTALL)
            
        # بلوک برای اتصال دامنه
        if settings.get('domain_binding', True):
            content = re.sub(r'{{#IF_DOMAIN_BINDING}}(.*?){{/IF_DOMAIN_BINDING}}', r'\1', content, flags=re.DOTALL)
        else:
            content = re.sub(r'{{#IF_DOMAIN_BINDING}}(.*?){{/IF_DOMAIN_BINDING}}', '', content, flags=re.DOTALL)
            
        # بلوک برای نحوه رفتار در قطع اتصال
        if settings.get('connection_fail_action', 'continue') == 'continue':
            content = re.sub(r'{{#IF_CONNECTION_FAIL_CONTINUE}}(.*?){{/IF_CONNECTION_FAIL_CONTINUE}}', r'\1', content, flags=re.DOTALL)
            content = re.sub(r'{{#IF_CONNECTION_FAIL_STOP}}(.*?){{/IF_CONNECTION_FAIL_STOP}}', '', content, flags=re.DOTALL)
        else:
            content = re.sub(r'{{#IF_CONNECTION_FAIL_CONTINUE}}(.*?){{/IF_CONNECTION_FAIL_CONTINUE}}', '', content, flags=re.DOTALL)
            content = re.sub(r'{{#IF_CONNECTION_FAIL_STOP}}(.*?){{/IF_CONNECTION_FAIL_STOP}}', r'\1', content, flags=re.DOTALL)
            
        # حذف بلوک‌های باقی‌مانده
        content = re.sub(r'{{#.*?}}.*?{{/.*?}}', '', content, flags=re.DOTALL)
        
        return content
        
    def _get_shared_license_manager_template(self):
        """قالب مدیر مشترک لایسنس"""
        return '''<?php
/**
 * کلاس مشترک مدیریت لایسنس
 * برای استفاده توسط چندین افزونه/قالب
 */

if (!defined('ABSPATH')) {
    exit;
}

if (!class_exists('Shared_License_Manager')) {
    
    class Shared_License_Manager {
        
        const TABLE_NAME = 'technolomi_licenses';
        
        /**
         * ایجاد جدول مشترک لایسنس‌ها
         */
        public static function create_shared_license_table() {
            global $wpdb;
            
            $table_name = $wpdb->prefix . self::TABLE_NAME;
            
            $charset_collate = $wpdb->get_charset_collate();
            
            $sql = "CREATE TABLE $table_name (
                id bigint(20) UNSIGNED NOT NULL AUTO_INCREMENT,
                product_name varchar(255) NOT NULL,
                product_slug varchar(100) NOT NULL,
                license_key varchar(255) DEFAULT NULL,
                status tinyint(1) DEFAULT 0,
                activated_at datetime DEFAULT NULL,
                expires_at datetime DEFAULT NULL,
                deactivated_by varchar(100) DEFAULT NULL,
                license_data longtext DEFAULT NULL,
                created_at datetime DEFAULT CURRENT_TIMESTAMP,
                updated_at datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                UNIQUE KEY product_slug (product_slug),
                KEY status (status)
            ) $charset_collate;";
            
            require_once(ABSPATH . 'wp-admin/includes/upgrade.php');
            dbDelta($sql);
        }
        
        /**
         * ذخیره اطلاعات لایسنس
         */
        public static function save_license_data($product_slug, $product_name, $license_key, $status, $data = array()) {
            global $wpdb;
            
            $table_name = $wpdb->prefix . self::TABLE_NAME;
            
            $license_data = array(
                'product_name' => $product_name,
                'product_slug' => $product_slug,
                'license_key' => $license_key,
                'status' => $status,
                'license_data' => json_encode($data),
                'updated_at' => current_time('mysql')
            );
            
            // تنظیم تاریخ فعالسازی
            if ($status == 3 && $license_key) {
                $license_data['activated_at'] = current_time('mysql');
            }
            
            // بررسی وجود رکورد
            $existing = $wpdb->get_row($wpdb->prepare(
                "SELECT id FROM $table_name WHERE product_slug = %s",
                $product_slug
            ));
            
            if ($existing) {
                $wpdb->update(
                    $table_name,
                    $license_data,
                    array('product_slug' => $product_slug),
                    array('%s', '%s', '%s', '%d', '%s', '%s'),
                    array('%s')
                );
            } else {
                $license_data['created_at'] = current_time('mysql');
                $wpdb->insert(
                    $table_name,
                    $license_data,
                    array('%s', '%s', '%s', '%d', '%s', '%s', '%s')
                );
            }
        }
        
        /**
         * دریافت اطلاعات لایسنس
         */
        public static function get_license_info($product_slug) {
            global $wpdb;
            
            $table_name = $wpdb->prefix . self::TABLE_NAME;
            
            $result = $wpdb->get_row($wpdb->prepare(
                "SELECT * FROM $table_name WHERE product_slug = %s",
                $product_slug
            ), ARRAY_A);
            
            if (!$result) {
                return array(
                    'key' => '',
                    'status' => 0,
                    'data' => array(),
                    'activated_at' => null,
                    'expires_at' => null,
                    'deactivated_by' => null
                );
            }
            
            return array(
                'key' => $result['license_key'] ?? '',
                'status' => (int)($result['status'] ?? 0),
                'data' => json_decode($result['license_data'] ?? '{}', true),
                'activated_at' => $result['activated_at'],
                'expires_at' => $result['expires_at'],
                'deactivated_by' => $result['deactivated_by']
            );
        }
        
        /**
         * بررسی امکان استفاده از محصول
         */
        public static function can_use_plugin($product_slug) {
            $license_info = self::get_license_info($product_slug);
            return ($license_info['status'] == 3);
        }
        
        /**
         * دریافت نام وضعیت
         */
        public static function get_status_name($status) {
            $statuses = array(
                0 => 'ایجاد نشده',
                1 => 'در انتظار فعالسازی',
                2 => 'نامعتبر',
                3 => 'معتبر',
                4 => 'منقضی شده',
                5 => 'غیرفعال شده'
            );
            
            return $statuses[$status] ?? 'نامشخص';
        }
        
        /**
         * دریافت تمام لایسنس‌ها
         */
        public static function get_all_licenses() {
            global $wpdb;
            
            $table_name = $wpdb->prefix . self::TABLE_NAME;
            
            $results = $wpdb->get_results(
                "SELECT * FROM $table_name ORDER BY updated_at DESC",
                ARRAY_A
            );
            
            return $results ?: array();
        }
        
        /**
         * حذف لایسنس
         */
        public static function delete_license($product_slug) {
            global $wpdb;
            
            $table_name = $wpdb->prefix . self::TABLE_NAME;
            
            return $wpdb->delete(
                $table_name,
                array('product_slug' => $product_slug),
                array('%s')
            );
        }
    }
}
'''

    def _get_license_manager_template(self):
        """قالب مدیر لایسنس"""
        return '''<?php
/**
 * کلاس مدیریت لایسنس - {{PLUGIN_NAME}}
 * تولید شده توسط نرم‌افزار خودکارساز لایسنس تکنولومی
 * تاریخ: {{CURRENT_DATE}}
 */

if (!defined('ABSPATH')) {
    exit;
}

class {{CLASS_PREFIX}}_License_Manager {
    
    private static $instance = null;
    private $api;
    
    /**
     * Singleton
     */
    public static function get_instance() {
        if (self::$instance === null) {
            self::$instance = new self();
        }
        return self::$instance;
    }
    
    /**
     * Constructor
     */
    private function __construct() {
        $this->api = new {{CLASS_PREFIX}}_License_API();
        $this->init_hooks();
    }
    
    /**
     * راه‌اندازی hooks
     */
    private function init_hooks() {
        {{#IF_PERIODIC_CHECK}}
        // چک لایسنس در هر بارگذاری صفحه ادمین
        add_action('admin_init', array($this, 'check_license_status'));
        {{/IF_PERIODIC_CHECK}}
        
        // نمایش پیام‌های لایسنس
        add_action('admin_notices', array($this, 'show_license_notices'));
        
        // AJAX handlers
        add_action('wp_ajax_{{PLUGIN_SLUG}}_activate_license', array($this, 'ajax_activate_license'));
        add_action('wp_ajax_{{PLUGIN_SLUG}}_deactivate_license', array($this, 'ajax_deactivate_license'));
        add_action('wp_ajax_{{PLUGIN_SLUG}}_check_license', array($this, 'ajax_check_license'));
    }
    
    {{#IF_PERIODIC_CHECK}}
    /**
     * بررسی وضعیت لایسنس
     */
    public function check_license_status() {
        $license_info = Shared_License_Manager::get_license_info('{{PRODUCT_SLUG}}');
        
        // هر {{CHECK_INTERVAL}} ساعت یکبار چک کن
        $last_check = get_transient('{{PLUGIN_SLUG}}_last_check');
        
        if (!$last_check && $license_info['status'] == 3) {
            $this->verify_license();
            set_transient('{{PLUGIN_SLUG}}_last_check', time(), {{CHECK_INTERVAL}} * HOUR_IN_SECONDS);
        }
    }
    {{/IF_PERIODIC_CHECK}}
    
    /**
     * بررسی لایسنس از سرور
     */
    public static function verify_license() {
        $license_info = Shared_License_Manager::get_license_info('{{PRODUCT_SLUG}}');
        
        if (empty($license_info['key'])) {
            Shared_License_Manager::save_license_data(
                '{{PRODUCT_SLUG}}',
                '{{PRODUCT_NAME}}',
                '',
                0, // لایسنس ایجاد نشده
                array()
            );
            return false;
        }
        
        $api = new {{CLASS_PREFIX}}_License_API();
        $result = $api->verify_license($license_info['key']);
        
        if ($result['valid']) {
            Shared_License_Manager::save_license_data(
                '{{PRODUCT_SLUG}}',
                '{{PRODUCT_NAME}}',
                $license_info['key'],
                3, // معتبر
                $result['data']
            );
            return true;
        } else {
            {{#IF_CONNECTION_FAIL_CONTINUE}}
            // در صورت قطع اتصال، ادامه عملکرد
            if (strpos($result['message'], 'اتصال') !== false) {
                return true;
            }
            {{/IF_CONNECTION_FAIL_CONTINUE}}
            
            Shared_License_Manager::save_license_data(
                '{{PRODUCT_SLUG}}',
                '{{PRODUCT_NAME}}',
                $license_info['key'],
                2, // نامعتبر
                array()
            );
            return false;
        }
    }
    
    /**
     * AJAX: فعالسازی لایسنس
     */
    public function ajax_activate_license() {
        check_ajax_referer('{{PLUGIN_SLUG}}_license_nonce', 'nonce');
        
        if (!current_user_can('manage_options')) {
            wp_send_json_error('دسترسی غیرمجاز');
        }
        
        $license_key = sanitize_text_field($_POST['license_key']);
        
        if (empty($license_key)) {
            wp_send_json_error('لطفاً کلید لایسنس را وارد کنید');
        }
        
        // فعالسازی
        $result = $this->api->activate_license($license_key);
        
        if ($result['success']) {
            Shared_License_Manager::save_license_data(
                '{{PRODUCT_SLUG}}',
                '{{PRODUCT_NAME}}',
                $license_key,
                3, // معتبر
                $result['data']
            );
            
            wp_send_json_success(array(
                'message' => 'لایسنس با موفقیت فعال شد',
                'data' => $result['data']
            ));
        } else {
            Shared_License_Manager::save_license_data(
                '{{PRODUCT_SLUG}}',
                '{{PRODUCT_NAME}}',
                $license_key,
                2, // نامعتبر
                array()
            );
            wp_send_json_error($result['message']);
        }
    }
    
    /**
     * دریافت اطلاعات لایسنس برای نمایش
     */
    public static function get_license_info() {
        $info = Shared_License_Manager::get_license_info('{{PRODUCT_SLUG}}');
        
        // اطمینان از وجود status
        if (!isset($info['status']) || $info['status'] === null) {
            $info['status'] = 0; // پیش‌فرض
        }
        
        return array(
            'key' => $info['key'] ?? '',
            'status' => (int)$info['status'],
            'data' => $info['data'] ?? array(),
            'activated_at' => $info['activated_at'] ?? null,
            'expires_at' => $info['expires_at'] ?? null,
            'deactivated_by' => $info['deactivated_by'] ?? null
        );
    }
    
    /**
     * بررسی امکان استفاده از افزونه
     */
    public static function can_use_plugin() {
        $info = self::get_license_info();
        return ($info['status'] == 3); // فقط در وضعیت معتبر
    }
    
    /**
     * نمایش اعلان‌های لایسنس
     */
    public function show_license_notices() {
        if (!current_user_can('manage_options')) {
            return;
        }
        
        $license_info = self::get_license_info();
        
        if ($license_info['status'] !== 3) {
            $status_name = Shared_License_Manager::get_status_name($license_info['status']);
            $class = $license_info['status'] == 0 ? 'notice-warning' : 'notice-error';
            
            echo '<div class="notice ' . $class . ' notice-license is-dismissible">';
            echo '<p><strong>{{PRODUCT_NAME}}:</strong> لایسنس معتبر مورد نیاز است. وضعیت فعلی: ' . $status_name . '</p>';
            echo '<p><a href="' . admin_url('admin.php?page={{MENU_SLUG}}-{{PRODUCT_SLUG}}') . '" class="button button-primary">مدیریت لایسنس</a></p>';
            echo '</div>';
        }
    }
}
'''

    def _get_license_api_template(self):
        """قالب API لایسنس"""
        return '''<?php
/**
 * کلاس ارتباط با API سرور لایسنس - {{PLUGIN_NAME}}
 * تولید شده توسط نرم‌افزار خودکارساز لایسنس تکنولومی
 */

if (!defined('ABSPATH')) {
    exit;
}

class {{CLASS_PREFIX}}_License_API {
    
    private $api_url;
    private $api_key;
    private $product_name;
    private $product_slug;
    
    public function __construct() {
        $this->api_url = '{{LICENSE_SERVER}}/wp-json/license-manager/v1/';
        $this->api_key = '{{API_KEY}}';
        $this->product_name = '{{PRODUCT_NAME}}';
        $this->product_slug = '{{PRODUCT_SLUG}}';
    }
    
    /**
     * فعالسازی لایسنس
     */
    public function activate_license($license_key) {
        $url = $this->api_url . 'activate';
        
        $data = array(
            'i0' => $this->product_name,
            'i1' => $this->product_slug,
            'i2' => $license_key,
            'i3' => $this->get_domain(),
            'i4' => $this->api_key
        );
        
        $response = $this->make_request($url, $data);
        
        if (is_wp_error($response)) {
            return array(
                'success' => false,
                'message' => 'خطا در ارتباط با سرور: ' . $response->get_error_message()
            );
        }
        
        $body = json_decode(wp_remote_retrieve_body($response), true);
        
        if (isset($body['i5']) && $body['i5'] == 2) {
            return array(
                'success' => true,
                'message' => $body['message'] ?? 'لایسنس فعال شد',
                'data' => $body
            );
        } else {
            return array(
                'success' => false,
                'message' => $body['message'] ?? 'فعالسازی ناموفق بود'
            );
        }
    }
    
    /**
     * بررسی اعتبار لایسنس
     */
    public function verify_license($license_key) {
        $url = $this->api_url . 'verify';
        
        $data = array(
            'i0' => $this->product_name,
            'i1' => $this->product_slug,
            'i2' => $license_key,
            'i3' => $this->get_domain(),
            'i4' => $this->api_key
        );
        
        $response = $this->make_request($url, $data);
        
        if (is_wp_error($response)) {
            {{#IF_CONNECTION_FAIL_CONTINUE}}
            // در صورت قطع اتصال، لایسنس را معتبر در نظر بگیر
            return array(
                'valid' => true,
                'message' => 'خطا در ارتباط با سرور - ادامه عملکرد',
                'data' => array()
            );
            {{/IF_CONNECTION_FAIL_CONTINUE}}
            {{#IF_CONNECTION_FAIL_STOP}}
            return array(
                'valid' => false,
                'message' => 'خطا در ارتباط با سرور',
                'data' => array()
            );
            {{/IF_CONNECTION_FAIL_STOP}}
        }
        
        $body = json_decode(wp_remote_retrieve_body($response), true);
        
        if (isset($body['i5']) && $body['i5'] == 2) {
            return array(
                'valid' => true,
                'message' => 'لایسنس معتبر است',
                'data' => $body
            );
        } else {
            return array(
                'valid' => false,
                'message' => $body['message'] ?? 'لایسنس نامعتبر است',
                'data' => array()
            );
        }
    }
    
    /**
     * ارسال درخواست به API
     */
    private function make_request($url, $data) {
        $args = array(
            'method' => 'POST',
            'timeout' => {{TIMEOUT}},
            'redirection' => 5,
            'httpversion' => '1.1',
            'blocking' => true,
            'headers' => array(
                'Content-Type' => 'application/json',
                'Accept' => 'application/json',
                'User-Agent' => '{{PLUGIN_SLUG}}/' . '{{PLUGIN_VERSION}}' . ' (WordPress/' . get_bloginfo('version') . ')'
            ),
            'body' => json_encode($data),
            'cookies' => array(),
            'sslverify' => false
        );
        
        return wp_remote_post($url, $args);
    }
    
    {{#IF_DOMAIN_BINDING}}
    /**
     * دریافت دامنه فعلی
     */
    private function get_domain() {
        $domain = $_SERVER['HTTP_HOST'] ?? '';
        
        // حذف www
        $domain = str_replace('www.', '', $domain);
        
        // حذف پورت
        $domain = explode(':', $domain)[0];
        
        return $domain;
    }
    {{/IF_DOMAIN_BINDING}}
    {{#IF_DOMAIN_BINDING}}{{else}}
    /**
     * دریافت دامنه فعلی (غیرفعال)
     */
    private function get_domain() {
        return 'localhost';
    }
    {{/IF_DOMAIN_BINDING}}
}
'''

    def _get_license_admin_template(self):
        """قالب رابط کاربری مدیریت"""
        return '''<?php
/**
 * کلاس مدیریت رابط کاربری لایسنس - {{PLUGIN_NAME}}
 */

if (!defined('ABSPATH')) {
    exit;
}

class {{CLASS_PREFIX}}_License_Admin {
    
    private static $instance = null;
    
    public static function get_instance() {
        if (self::$instance === null) {
            self::$instance = new self();
        }
        return self::$instance;
    }
    
    private function __construct() {
        add_action('admin_menu', array($this, 'add_admin_menu'));
        add_action('admin_enqueue_scripts', array($this, 'enqueue_scripts'));
    }
    
    /**
     * اضافه کردن منو به داشبورد
     */
    public function add_admin_menu() {
        // بررسی وجود منوی مشترک
        global $menu, $submenu;
        
        $shared_menu_exists = false;
        foreach ($menu as $item) {
            if (isset($item[2]) && $item[2] === '{{MENU_SLUG}}') {
                $shared_menu_exists = true;
                break;
            }
        }
        
        if (!$shared_menu_exists) {
            add_menu_page(
                '{{MENU_TITLE}}',
                '{{MENU_TITLE}}',
                'manage_options',
                '{{MENU_SLUG}}',
                array($this, 'render_main_page'),
                '{{MENU_ICON}}',
                80
            );
        }
        
        // اضافه کردن زیرمنو برای این محصول
        add_submenu_page(
            '{{MENU_SLUG}}',
            '{{PRODUCT_NAME}}',
            '{{PRODUCT_NAME}}',
            'manage_options',
            '{{MENU_SLUG}}-{{PRODUCT_SLUG}}',
            array($this, 'render_product_page')
        );
    }
    
    /**
     * بارگذاری فایل‌های CSS و JS
     */
    public function enqueue_scripts($hook) {
        if (strpos($hook, '{{MENU_SLUG}}') === false) {
            return;
        }
        
        $plugin_url = plugin_dir_url(__FILE__);
        
        wp_enqueue_style(
            '{{PLUGIN_SLUG}}-admin-css',
            $plugin_url . 'assets/admin.css',
            array(),
            '{{PLUGIN_VERSION}}'
        );
        
        wp_enqueue_script(
            '{{PLUGIN_SLUG}}-admin-js',
            $plugin_url . 'assets/admin.js',
            array('jquery'),
            '{{PLUGIN_VERSION}}',
            true
        );
        
        wp_localize_script(
            '{{PLUGIN_SLUG}}-admin-js',
            '{{PLUGIN_SLUG}}_ajax',
            array(
                'ajax_url' => admin_url('admin-ajax.php'),
                'nonce' => wp_create_nonce('{{PLUGIN_SLUG}}_license_nonce')
            )
        );
    }
    
    /**
     * نمایش صفحه اصلی
     */
    public function render_main_page() {
        $licenses = Shared_License_Manager::get_all_licenses();
        ?>
        <div class="wrap technolomi-license-wrap">
            <h1>مدیریت لایسنس‌های تکنولومی</h1>
            
            <div class="technolomi-licenses-grid">
                <?php if (empty($licenses)): ?>
                    <div class="no-licenses">
                        <p>هیچ محصول لایسنس‌داری نصب نشده است.</p>
                    </div>
                <?php else: ?>
                    <?php foreach ($licenses as $license): ?>
                        <div class="license-card status-<?php echo $license['status']; ?>">
                            <h3><?php echo esc_html($license['product_name']); ?></h3>
                            <p class="status">وضعیت: <?php echo Shared_License_Manager::get_status_name($license['status']); ?></p>
                            <a href="<?php echo admin_url('admin.php?page={{MENU_SLUG}}-' . $license['product_slug']); ?>" class="button">مدیریت</a>
                        </div>
                    <?php endforeach; ?>
                <?php endif; ?>
            </div>
        </div>
        <?php
    }
    
    /**
     * نمایش صفحه محصول
     */
    public function render_product_page() {
        $license_info = {{CLASS_PREFIX}}_License_Manager::get_license_info();
        ?>
        <div class="wrap technolomi-license-wrap">
            <h1>لایسنس {{PRODUCT_NAME}}</h1>
            
            <div class="license-status-card">
                <h2>وضعیت لایسنس</h2>
                <div class="status-indicator status-<?php echo $license_info['status']; ?>">
                    <?php echo Shared_License_Manager::get_status_name($license_info['status']); ?>
                </div>
                
                <?php if ($license_info['status'] == 3): ?>
                    <div class="license-details">
                        <p><strong>کلید لایسنس:</strong> <code><?php echo esc_html($license_info['key']); ?></code></p>
                        <?php if ($license_info['activated_at']): ?>
                            <p><strong>تاریخ فعالسازی:</strong> <?php echo date_i18n('Y/m/d H:i', strtotime($license_info['activated_at'])); ?></p>
                        <?php endif; ?>
                        <?php if (isset($license_info['data']['expires_at']) && $license_info['data']['expires_at']): ?>
                            <p><strong>تاریخ انقضا:</strong> <?php echo date_i18n('Y/m/d', strtotime($license_info['data']['expires_at'])); ?></p>
                        <?php endif; ?>
                    </div>
                <?php endif; ?>
            </div>
            
            <div class="license-actions">
                <?php if ($license_info['status'] != 3): ?>
                    <form id="activate-license-form">
                        <table class="form-table">
                            <tr>
                                <th scope="row">کلید لایسنس</th>
                                <td>
                                    <input type="text" id="license-key" class="regular-text" 
                                           value="<?php echo esc_attr($license_info['key']); ?>" 
                                           placeholder="کلید لایسنس خود را وارد کنید">
                                    <p class="description">کلید لایسنس را از حساب کاربری خود در سایت تکنولومی دریافت کنید.</p>
                                </td>
                            </tr>
                        </table>
                        
                        <p class="submit">
                            <button type="submit" class="button button-primary">فعالسازی لایسنس</button>
                            <button type="button" id="check-license" class="button">بررسی لایسنس</button>
                        </p>
                    </form>
                <?php else: ?>
                    <p class="submit">
                        <button type="button" id="deactivate-license" class="button button-secondary">غیرفعال کردن لایسنس</button>
                        <button type="button" id="check-license" class="button">بررسی مجدد</button>
                    </p>
                <?php endif; ?>
            </div>
            
            <div class="license-support">
                <h3>پشتیبانی</h3>
                <p>در صورت مشکل با لایسنس، با پشتیبانی تکنولومی تماس بگیرید:</p>
                <p>
                    <a href="{{SUPPORT_URL}}" target="_blank" class="button">پشتیبانی</a>
                    <a href="{{SUPPORT_URL}}/docs" target="_blank" class="button">مستندات</a>
                </p>
            </div>
        </div>
        <?php
    }
}
'''

    def _get_admin_css_template(self):
        """قالب CSS مدیریت"""
        return '''.technolomi-license-wrap {
    max-width: 1200px;
}

.technolomi-licenses-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 20px;
    margin-top: 20px;
}

.license-card {
    background: #fff;
    border: 1px solid #c3c4c7;
    border-radius: 4px;
    padding: 20px;
    box-shadow: 0 1px 1px rgba(0,0,0,.04);
    transition: border-color 0.15s ease-in-out;
}

.license-card:hover {
    border-color: #8c8f94;
}

.license-card h3 {
    margin: 0 0 10px 0;
    font-size: 16px;
    color: #1d2327;
}

.license-card .status {
    margin: 0 0 15px 0;
    font-weight: 600;
}

.license-card.status-0 {
    border-left: 4px solid #ddd;
}

.license-card.status-1 {
    border-left: 4px solid #f0ad4e;
}

.license-card.status-2 {
    border-left: 4px solid #d9534f;
}

.license-card.status-3 {
    border-left: 4px solid #5cb85c;
}

.license-card.status-4 {
    border-left: 4px solid #d9534f;
}

.license-card.status-5 {
    border-left: 4px solid #6c757d;
}

.license-status-card {
    background: #fff;
    border: 1px solid #c3c4c7;
    border-radius: 4px;
    padding: 20px;
    margin-bottom: 20px;
}

.status-indicator {
    display: inline-block;
    padding: 8px 12px;
    border-radius: 3px;
    font-weight: 600;
    text-transform: uppercase;
    font-size: 12px;
    letter-spacing: 0.5px;
}

.status-indicator.status-0 {
    background-color: #f8f9fa;
    color: #6c757d;
    border: 1px solid #dee2e6;
}

.status-indicator.status-1 {
    background-color: #fff3cd;
    color: #856404;
    border: 1px solid #ffeaa7;
}

.status-indicator.status-2 {
    background-color: #f8d7da;
    color: #721c24;
    border: 1px solid #f5c6cb;
}

.status-indicator.status-3 {
    background-color: #d4edda;
    color: #155724;
    border: 1px solid #c3e6cb;
}

.status-indicator.status-4 {
    background-color: #f8d7da;
    color: #721c24;
    border: 1px solid #f5c6cb;
}

.status-indicator.status-5 {
    background-color: #e2e3e5;
    color: #383d41;
    border: 1px solid #d6d8db;
}

.license-details {
    margin-top: 15px;
    padding: 15px;
    background-color: #f8f9fa;
    border-radius: 3px;
}

.license-details p {
    margin: 0 0 8px 0;
}

.license-details code {
    background-color: #e9ecef;
    padding: 2px 6px;
    border-radius: 3px;
    font-family: Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
    font-size: 13px;
}

.license-actions {
    background: #fff;
    border: 1px solid #c3c4c7;
    border-radius: 4px;
    padding: 20px;
    margin-bottom: 20px;
}

.license-support {
    background: #fff;
    border: 1px solid #c3c4c7;
    border-radius: 4px;
    padding: 20px;
}

.no-licenses {
    grid-column: 1 / -1;
    text-align: center;
    padding: 40px;
    color: #6c757d;
}

.notice-license {
    border-left-width: 4px;
    border-left-style: solid;
}

.notice-license.notice-warning {
    border-left-color: #ffb900;
}

.notice-license.notice-error {
    border-left-color: #dc3232;
}

.notice-license.notice-success {
    border-left-color: #46b450;
}
'''

    def _get_admin_js_template(self):
        """قالب JavaScript مدیریت"""
        return '''jQuery(document).ready(function($) {
    
    // فعالسازی لایسنس
    $('#activate-license-form').on('submit', function(e) {
        e.preventDefault();
        
        var licenseKey = $('#license-key').val().trim();
        
        if (!licenseKey) {
            alert('لطفاً کلید لایسنس را وارد کنید');
            return;
        }
        
        var $button = $(this).find('button[type="submit"]');
        var originalText = $button.text();
        
        $button.text('در حال فعالسازی...').prop('disabled', true);
        
        $.ajax({
            url: {{PLUGIN_SLUG}}_ajax.ajax_url,
            type: 'POST',
            data: {
                action: '{{PLUGIN_SLUG}}_activate_license',
                license_key: licenseKey,
                nonce: {{PLUGIN_SLUG}}_ajax.nonce
            },
            success: function(response) {
                if (response.success) {
                    alert('لایسنس با موفقیت فعال شد!');
                    location.reload();
                } else {
                    alert('خطا: ' + response.data);
                }
            },
            error: function() {
                alert('خطا در ارتباط با سرور');
            },
            complete: function() {
                $button.text(originalText).prop('disabled', false);
            }
        });
    });
    
    // غیرفعال کردن لایسنس
    $('#deactivate-license').on('click', function() {
        if (!confirm('آیا مطمئن هستید که می‌خواهید لایسنس را غیرفعال کنید؟')) {
            return;
        }
        
        var $button = $(this);
        var originalText = $button.text();
        
        $button.text('در حال غیرفعالسازی...').prop('disabled', true);
        
        $.ajax({
            url: {{PLUGIN_SLUG}}_ajax.ajax_url,
            type: 'POST',
            data: {
                action: '{{PLUGIN_SLUG}}_deactivate_license',
                nonce: {{PLUGIN_SLUG}}_ajax.nonce
            },
            success: function(response) {
                if (response.success) {
                    alert('لایسنس غیرفعال شد');
                    location.reload();
                } else {
                    alert('خطا: ' + response.data);
                }
            },
            error: function() {
                alert('خطا در ارتباط با سرور');
            },
            complete: function() {
                $button.text(originalText).prop('disabled', false);
            }
        });
    });
    
    // بررسی لایسنس
    $('#check-license').on('click', function() {
        var $button = $(this);
        var originalText = $button.text();
        
        $button.text('در حال بررسی...').prop('disabled', true);
        
        $.ajax({
            url: {{PLUGIN_SLUG}}_ajax.ajax_url,
            type: 'POST',
            data: {
                action: '{{PLUGIN_SLUG}}_check_license',
                nonce: {{PLUGIN_SLUG}}_ajax.nonce
            },
            success: function(response) {
                if (response.success) {
                    alert('لایسنس معتبر است');
                    location.reload();
                } else {
                    alert('لایسنس نامعتبر است: ' + response.data);
                }
            },
            error: function() {
                alert('خطا در ارتباط با سرور');
            },
            complete: function() {
                $button.text(originalText).prop('disabled', false);
            }
        });
    });
});
'''