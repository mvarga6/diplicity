from unittest.mock import patch

from django.test import override_settings


class TestSendEmail:
    @override_settings(
        SMTP_HOST="smtp.postmarkapp.com",
        DEFAULT_FROM_EMAIL="Diplicity <noreply@example.com>",
    )
    @patch("email_service.utils.resend")
    def test_smtp_sends_html_from_configured_sender(self, mock_resend, mailoutbox):
        from email_service.utils import send_email

        send_email(to="player@example.com", subject="Verify", html="<p>Link</p>")

        mock_resend.Emails.send.assert_not_called()
        assert len(mailoutbox) == 1
        message = mailoutbox[0]
        assert message.from_email == "Diplicity <noreply@example.com>"
        assert message.to == ["player@example.com"]
        assert message.subject == "Verify"
        assert message.content_subtype == "html"
        assert message.body == "<p>Link</p>"

    @override_settings(
        RESEND_API_KEY="test-api-key-123",
        DEFAULT_FROM_EMAIL="Diplicity <noreply@example.com>",
    )
    @patch("email_service.utils.resend")
    def test_sends_email_with_correct_params(self, mock_resend):
        from email_service.utils import send_email

        send_email(
            to="player@example.com",
            subject="Welcome to Diplicity",
            html="<h1>Welcome!</h1>",
        )

        mock_resend.Emails.send.assert_called_once_with(
            {
                "from": "Diplicity <noreply@example.com>",
                "to": ["player@example.com"],
                "subject": "Welcome to Diplicity",
                "html": "<h1>Welcome!</h1>",
            }
        )

    @override_settings(RESEND_API_KEY="test-api-key-123")
    @patch("email_service.utils.resend")
    def test_sets_api_key_from_settings(self, mock_resend):
        from email_service.utils import send_email

        send_email(to="a@b.com", subject="Test", html="<p>Hi</p>")

        assert mock_resend.api_key == "test-api-key-123"

    @override_settings(RESEND_API_KEY="test-api-key-123")
    @patch("email_service.utils.resend")
    def test_handles_resend_api_error(self, mock_resend):
        from email_service.utils import send_email

        mock_resend.Emails.send.side_effect = Exception("Resend API error")

        send_email(to="a@b.com", subject="Test", html="<p>Hi</p>")

    @override_settings(RESEND_API_KEY="")
    @patch("email_service.utils.resend")
    def test_skips_sending_without_an_api_key(self, mock_resend):
        from email_service.utils import send_email

        send_email(to="a@b.com", subject="Test", html="<p>Hi</p>")

        mock_resend.Emails.send.assert_not_called()
