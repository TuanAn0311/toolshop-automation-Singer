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
