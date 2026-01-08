"""
TOTP (Time-based One-Time Password) 2FA Handler for IBeam

使用方法：
1. 将此文件复制到 inputs 目录（Docker 容器中为 /srv/inputs/）
2. 在 env.list 中设置：
   IBEAM_TWO_FA_HANDLER=CUSTOM_HANDLER
   IBEAM_CUSTOM_TWO_FA_HANDLER=totp_handler.TotpTwoFaHandler
   IBEAM_TOTP_SECRET=your_totp_secret_here

3. 确保容器中安装了 pyotp 库（如果 Docker 镜像没有，需要修改 Dockerfile 或使用 volumes 挂载）
"""

import logging
import os
from pathlib import Path
from typing import Optional

from selenium import webdriver
import pyotp

from ibeam.src.two_fa_handlers.two_fa_handler import TwoFaHandler

_LOGGER = logging.getLogger('ibeam.' + Path(__file__).stem)


class TotpTwoFaHandler(TwoFaHandler):
    """
    TOTP 2FA 处理器
    
    从环境变量 IBEAM_TOTP_SECRET 读取 TOTP secret，
    然后使用 pyotp 生成当前时间的验证码。
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 从环境变量读取 TOTP secret
        self.totp_secret = os.environ.get('IBEAM_TOTP_SECRET')
        if not self.totp_secret:
            _LOGGER.error('IBEAM_TOTP_SECRET environment variable is not set')
            raise ValueError('IBEAM_TOTP_SECRET must be set to use TOTP handler')
        
        # 创建 TOTP 对象
        self.totp = pyotp.TOTP(self.totp_secret)
        _LOGGER.info('TOTP handler initialized')

    def get_two_fa_code(self, driver: webdriver.Chrome) -> Optional[str]:
        """
        生成当前的 TOTP 验证码
        
        Args:
            driver: Selenium WebDriver 实例（TOTP 不需要使用，但接口要求）
            
        Returns:
            6 位数字的验证码字符串
        """
        try:
            # 生成当前时间的 TOTP 验证码
            code = self.totp.now()
            _LOGGER.info(f'Generated TOTP code: {code}')
            return code
        except Exception as e:
            _LOGGER.error(f'Error generating TOTP code: {e}')
            return None

    def __str__(self):
        return f"TotpTwoFaHandler(secret_set={'*' * 10 if self.totp_secret else 'NOT SET'})"

