from urllib.parse import urlsplit
from uuid import UUID

import httpx

from app.schemas.leads import LeadIntent

RESEND_SEND_URL = "https://api.resend.com/emails"
SUBJECTS = {
    LeadIntent.SAVE_REPORT: "Your TokenWise report",
    LeadIntent.METERLINE_CALL: "Your TokenWise report and call request",
    LeadIntent.PRICE_DROP_ALERT: "Your TokenWise report and price alert request",
}


class ResendEmailSender:
    """Server-side Resend client for emailing the saved public report URL."""

    def __init__(
        self,
        api_key: str,
        from_email: str,
        public_app_url: str,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        parsed_url = urlsplit(public_app_url)
        try:
            has_host = bool(parsed_url.hostname)
            port = parsed_url.port
            has_valid_port = port is None or 0 <= port <= 65_535
        except ValueError:
            has_host = False
            has_valid_port = False
        if (
            parsed_url.scheme not in {"https", "http"}
            or not has_host
            or not has_valid_port
            or parsed_url.username is not None
            or parsed_url.password is not None
            or parsed_url.query
            or parsed_url.fragment
        ):
            raise ValueError("PUBLIC_APP_URL must be an absolute HTTP(S) URL.")
        if not from_email.strip():
            raise ValueError("RESEND_FROM_EMAIL cannot be blank.")
        self._api_key = api_key
        self._from_email = from_email.strip()
        self._public_app_url = public_app_url.rstrip("/")
        self._transport = transport

    def report_url(self, report_id: UUID) -> str:
        return f"{self._public_app_url}/report/{report_id}"

    async def send_report_link(self, email: str, report_id: UUID, intent: LeadIntent) -> None:
        report_url = self.report_url(report_id)
        text = (
            "Your TokenWise request has been recorded. "
            f"Open your saved LLM cost report: {report_url}"
        )
        async with httpx.AsyncClient(timeout=10.0, transport=self._transport) as client:
            response = await client.post(
                RESEND_SEND_URL,
                headers={"Authorization": f"Bearer {self._api_key}"},
                json={
                    "from": self._from_email,
                    "to": [email],
                    "subject": SUBJECTS[intent],
                    "text": text,
                },
            )
            response.raise_for_status()
