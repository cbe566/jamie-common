"""
Cloudflare D1 客戶端
===================
透過 Workers API 寫入/讀取 D1 數據
不需要 wrangler，純 HTTP REST 呼叫
"""

import json
import os
import requests
from datetime import datetime


class D1Client:
    """Cloudflare D1 客戶端（透過 Worker API）"""

    def __init__(self, worker_url: str = None, api_key: str = None):
        self.worker_url = worker_url or os.environ.get(
            "WORKER_API_URL",
            "https://stock-screening-api.stock-quant.workers.dev"
        )
        self.api_key = api_key or os.environ.get("WORKER_API_KEY", "")

    def _headers(self):
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def upload_screening(self, data: dict) -> bool:
        """上傳股票篩選結果"""
        resp = requests.post(
            f"{self.worker_url}/api/upload",
            json=data,
            headers=self._headers(),
            timeout=30,
        )
        if resp.status_code == 200:
            result = resp.json()
            print(f"✅ D1 上傳成功：{result.get('inserted', 0)} 筆")
            return True
        else:
            print(f"❌ D1 上傳失敗：{resp.status_code} {resp.text[:200]}")
            return False

    def upload_macro_data(self, data: dict) -> bool:
        """上傳宏觀市場數據"""
        resp = requests.post(
            f"{self.worker_url}/api/macro/upload",
            json=data,
            headers=self._headers(),
            timeout=30,
        )
        if resp.status_code == 200:
            print("✅ 宏觀數據上傳成功")
            return True
        else:
            print(f"⚠️ 宏觀數據上傳失敗：{resp.status_code}")
            return False

    def get_latest(self, endpoint: str = "/api/latest") -> dict:
        """查詢最新數據"""
        resp = requests.get(
            f"{self.worker_url}{endpoint}",
            timeout=15,
        )
        return resp.json() if resp.status_code == 200 else {}

    def log_email(self, project: str, recipients_count: int, status: str, error: str = None):
        """記錄 Email 發送狀態"""
        try:
            requests.post(
                f"{self.worker_url}/api/email-log",
                json={
                    "date": datetime.now().strftime("%Y-%m-%d"),
                    "project": project,
                    "recipients_count": recipients_count,
                    "status": status,
                    "error_message": error,
                },
                headers=self._headers(),
                timeout=10,
            )
        except Exception:
            pass  # email log 失敗不影響主流程
