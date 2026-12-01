from playwright.sync_api import expect


def test_contact_without_subject_shows_error(page):
    page.goto("/contact")
    page.locator("[data-test='first-name']").fill("An")
    page.locator("[data-test='last-name']").fill("Nguyen")
    page.locator("[data-test='email']").fill("an.nguyen@example.com")
    page.locator("[data-test='message']").fill("Need support with product availability and warranty details.")
    page.locator("[data-test='contact-submit']").click()
    expect(page.locator("[data-test='subject-error']")).to_be_visible()
