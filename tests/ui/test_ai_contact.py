"""AI-assisted Contact form validation test, reviewed and tightened."""
import pytest
from playwright.sync_api import expect

from pages.contact_page import ContactPage


@pytest.mark.ui
@pytest.mark.regression
def test_contact_without_subject_shows_error(page):
    """Goal: verify required Subject validation on Contact form.
    Precondition: Contact page is open; all fields except Subject are filled.
    Expected: subject error displays 'Subject is required'."""
    contact = (
        ContactPage(page)
        .open()
        .fill_form(
            first="An",
            last="Nguyen",
            email="an.nguyen@example.com",
            subject="",
            message="Need support with product availability and warranty details.",
        )
        .submit()
    )
    expect(contact.subject_error).to_have_text("Subject is required")


@pytest.mark.ui
@pytest.mark.regression
def test_contact_nonempty_attachment_shows_only_file_error(page, tmp_path):
    """Goal: reject a text attachment containing data.
    Precondition: all required Contact fields are valid and the .txt file is nonempty.
    Expected: the only form error reads 'File should be empty.'."""
    attachment = tmp_path / "warranty.txt"
    attachment.write_text("Warranty question", encoding="utf-8")
    contact = ContactPage(page).open()
    contact.fill_form(
        first="Manh", last="Cuong", email="qa@example.com", subject="warranty",
        message="Please confirm the warranty period for the combination pliers.",
    ).attach(attachment).submit()
    expect(contact.attachment_error).to_be_visible()
    expect(contact.errors).to_have_text(["File should be empty."])
